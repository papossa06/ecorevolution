"""Mide el modelo entrenado con las fotos de prueba y lo compara con el que usa hoy la página.

El umbral de confianza se elige con "validar"; "probar" solo se usa para medir, una vez.
Uso: python evaluar.py            (opciones: --datos, --modelo, --salida, --hilos)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from comun import CANECA_DE, CANECAS, CLASES, DATOS, LADO, PREPARADO, SALIDA, cargar_base

ACTUAL = DATOS / "modelo_actual"
META = 0.90        # acierto que pedimos entre las fotos que el modelo sí responde
PISO = 0.50        # por debajo, el propio modelo cree más probable equivocarse que acertar
MIN_FOTOS = 50     # con menos respuestas, el acierto medido es casi azar
REPETICIONES = 2000


# ---------- Medidas ----------

def confusion(real, dicho, n):
    """Tabla de conteos: fila = lo que era, columna = lo que dijo el modelo."""
    m = np.zeros((n, n), dtype=int)
    np.add.at(m, (real, dicho), 1)
    return m


def por_clase(m, nombres):
    """Precisión, recall y F1 de cada clase. None = no hay fotos para calcularlo."""
    filas = {}
    for i, nombre in enumerate(nombres):
        bien, reales, dichas = int(m[i, i]), int(m[i].sum()), int(m[:, i].sum())
        filas[nombre] = {
            "fotos": reales,
            "precision": bien / dichas if dichas else None,   # de lo que llamó así, cuánto era
            "recall": bien / reales if reales else None,      # de lo que era, cuánto encontró
            "f1": 2 * bien / (reales + dichas) if reales else None,
        }
    return filas


def promedio(filas, medida):
    """Promedio simple entre clases: todas pesan igual, tengan muchas o pocas fotos."""
    return float(np.mean([f[medida] for f in filas.values() if f[medida] is not None]))


def intervalo(valores, grupos):
    """Rango del 95 % para el promedio, por bootstrap: repite la cuenta sorteando grupos.

    Se sortean grupos y no fotos porque las fotos parecidas aciertan o fallan juntas.
    """
    _, g = np.unique(grupos, return_inverse=True)
    suma, cuantas = np.bincount(g, weights=valores), np.bincount(g)
    rng = np.random.default_rng(42)
    medias = []
    for _ in range(REPETICIONES):
        s = rng.integers(len(suma), size=len(suma))
        medias.append(suma[s].sum() / cuantas[s].sum())
    return [float(v) for v in np.percentile(medias, [2.5, 97.5])]


def caneca_dicha(p):
    """Caneca de la clase ganadora: es la que muestra la página."""
    return CANECA_DE[p.argmax(axis=1)]


def tapar_objeto(x):
    """Pone gris el centro de la foto (el 70 % del ancho y del alto) y deja solo el fondo."""
    x = x.copy()
    borde = round(LADO * 0.15)
    x[:, borde:-borde, borde:-borde] = 128
    return x


def con_umbral(p, y, umbral):
    """Cobertura = parte de las fotos que responde; acierto = solo entre esas."""
    responde = p.max(axis=1) >= umbral
    n = int(responde.sum())
    clase = p.argmax(axis=1) == y
    caneca = caneca_dicha(p) == CANECA_DE[y]
    return {
        "respondidas": n,
        "cobertura": n / len(y),
        "acierto": float(clase[responde].mean()) if n else None,
        "acierto_caneca": float(caneca[responde].mean()) if n else None,
    }


def elegir_umbral(p, y):
    """Regla: el menor umbral desde PISO con acierto >= META y al menos MIN_FOTOS respondidas.

    Respaldo: si ninguno llega, el de mayor acierto que todavía responda la mitad de las fotos;
    y si ni PISO responde la mitad, PISO.
    """
    opciones = [(u / 100, con_umbral(p, y, u / 100)) for u in range(round(PISO * 100), 100)]
    for u, r in opciones:
        if r["respondidas"] >= MIN_FOTOS and r["acierto"] >= META:
            return u, True, r
    respaldo = [o for o in opciones if o[1]["cobertura"] >= 0.5] or opciones[:1]
    u, r = max(respaldo, key=lambda o: o[1]["acierto"] or 0)
    return u, False, r


# ---------- Modelo actual de la página ----------

def cargar_actual(carpeta=ACTUAL):
    """Reconstruye en Keras el modelo de Teachable Machine. Devuelve (modelo, etiquetas)."""
    import keras

    info = json.loads((carpeta / "model.json").read_text(encoding="utf-8"))
    etiquetas = json.loads((carpeta / "metadata.json").read_text(encoding="utf-8"))["labels"]

    # Todos los pesos vienen seguidos en un solo archivo, en el orden del manifest
    datos = np.fromfile(carpeta / "weights.bin", dtype="<f4")
    pesos, pos = {}, 0
    for w in (w for g in info["weightsManifest"] for w in g["weights"]):
        if w["dtype"] != "float32" or "quantization" in w:
            raise ValueError(f"Formato de peso no esperado: {w}")
        n = int(np.prod(w["shape"]))
        pesos[w["name"]] = datos[pos:pos + n].reshape(w["shape"])
        pos += n
    if pos != len(datos):
        raise ValueError(f"weights.bin tiene {len(datos)} números y el manifest pide {pos}")

    # Las últimas capas se leen de model.json en vez de suponerlas
    capas = []

    def recorrer(nodo):
        if isinstance(nodo, dict):
            if "class_name" in nodo and "config" in nodo:
                capas.append((nodo["class_name"], nodo["config"]))
            nodo = nodo.values()
        elif not isinstance(nodo, list):
            return
        for hijo in nodo:
            recorrer(hijo)

    recorrer(info["modelTopology"])
    if any(tipo == "Rescaling" for tipo, _ in capas):
        raise ValueError("model.json ya normaliza por dentro: sobraría nuestro Rescaling")
    densas = [c for tipo, c in capas if tipo == "Dense"]
    if [(d["units"], d["activation"], d["use_bias"]) for d in densas] != [
            (100, "relu", True), (len(etiquetas), "softmax", False)]:
        raise ValueError("Las capas finales no son las esperadas")

    entrada = keras.Input((LADO, LADO, 3))
    # Este paso no está en model.json: lo hace la librería de Teachable Machine en la página
    x = keras.layers.Rescaling(1 / 127.5, offset=-1)(entrada)
    base = keras.applications.MobileNetV2(
        input_shape=(LADO, LADO, 3), alpha=0.35, include_top=False, weights=None)
    usados = cargar_base(base, pesos)
    x = keras.layers.GlobalAveragePooling2D()(base(x, training=False))
    finales = []
    for d in densas:
        capa = keras.layers.Dense(d["units"], activation=d["activation"], use_bias=d["use_bias"])
        x = capa(x)
        finales.append((capa, d["name"]))
    for capa, nombre in finales:
        capa.set_weights([pesos[f"{nombre}/{v.name}"] for v in capa.weights])
        usados += len(capa.weights)
    if usados != len(pesos):
        raise ValueError(f"Se usaron {usados} de {len(pesos)} pesos")
    return keras.Model(entrada, x), etiquetas


def ordenar_canecas(p, etiquetas):
    """Pasa las columnas del modelo actual (Negro, Blanco, Verde) al orden de CANECAS."""
    nombre = {"Blanco": "Blanca", "Negro": "Negra", "Verde": "Verde"}
    return p[:, [[nombre[e] for e in etiquetas].index(c) for c in CANECAS]]


# ---------- Archivos ----------

def leer(carpeta, nombre):
    with np.load(carpeta / f"{nombre}.npz") as d:
        return d["x"], d["y"]


def leer_grupos(carpeta, y):
    """Grupo de cada foto de prueba (parte 2), en el mismo orden del .npz; None si no cuadra."""
    ruta = carpeta / "separacion.csv"
    if not ruta.exists():
        return None
    with open(ruta, encoding="utf-8", newline="") as f:
        filas = [r for r in csv.DictReader(f) if r["parte"] == "2"]
    if [int(r["clase"]) for r in filas] != y.tolist():
        return None
    return np.array([int(r["grupo"]) for r in filas])


def dibujar(m, nombres, ruta):
    """Matriz de confusión: cuanto más oscura la casilla, mayor parte de esa fila."""
    def letra(t):
        for nombre in ("arial.ttf", "DejaVuSans.ttf"):
            try:
                return ImageFont.truetype(nombre, t)
            except OSError:
                pass
        return ImageFont.load_default(t)

    lado, izq, arriba = 120, 210, 150
    n = len(nombres)
    img = Image.new("RGB", (izq + n * lado + 30, arriba + n * lado + 60), "white")
    d = ImageDraw.Draw(img)
    d.text((20, 18), "Matriz de confusión (fotos de prueba)", "black", letra(26))
    d.text((izq + n * lado / 2, 80), "Lo que dijo el modelo", "#444444", letra(18), anchor="mm")
    d.text((20, arriba - 24), "Lo que era", "#444444", letra(18), anchor="lm")
    for i in range(n):
        d.multiline_text((izq + (i + 0.5) * lado, arriba - 28), nombres[i].replace(" ", "\n", 1),
                         "black", letra(16), anchor="mm", align="center", spacing=2)
        d.text((izq - 12, arriba + (i + 0.5) * lado), nombres[i], "black", letra(18), anchor="rm")
        total = m[i].sum()
        for j in range(n):
            f = m[i, j] / total if total else 0
            fondo = tuple(int(255 + (c - 255) * f) for c in (11, 83, 69))
            x, y = izq + j * lado, arriba + i * lado
            d.rectangle((x, y, x + lado, y + lado), fondo, "#cccccc")
            tinta = "white" if f > 0.5 else "black"
            d.text((x + lado / 2, y + lado / 2 - 12), str(m[i, j]), tinta, letra(28), anchor="mm")
            d.text((x + lado / 2, y + lado / 2 + 20), f"{f:.0%}" if total else "sin fotos",
                   tinta, letra(16), anchor="mm")
    d.text((20, arriba + n * lado + 30), "Número de fotos y porcentaje de su fila. "
           "La diagonal son los aciertos.", "#444444", letra(16), anchor="lm")
    img.save(ruta)


def pct(v):
    return "  -  " if v is None else f"{v:.1%}"


def rango(r):
    return "no calculado" if r is None else f"{r[0]:.1%} a {r[1]:.1%}"


# ---------- Programa ----------

def evaluar(datos, ruta_modelo, salida):
    import keras

    modelo = keras.models.load_model(ruta_modelo)
    avisos = []

    def predecir(red, x):
        return red.predict(x, batch_size=32, verbose=0)

    # 1. Umbral: solo con validación
    xv, yv = leer(datos, "validar")
    umbral, cumple, en_validar = elegir_umbral(predecir(modelo, xv), yv)
    if not cumple:
        avisos.append(f"Ningún umbral llegó al {META:.0%} en validación: se usó el respaldo.")
    pocas = [c for c, n in zip(CLASES, np.bincount(yv, minlength=len(CLASES))) if n < 20]
    if pocas:
        avisos.append(f"Validación con menos de 20 fotos de: {', '.join(pocas)}. "
                      "El umbral no es confiable para esas clases.")

    # ¿Hace trampa con el fondo? Con el objeto tapado debería acertar casi al azar.
    # Se usa el recall promedio para que las clases con más fotos no engañen.
    def recall_promedio(imagenes):
        dicho = predecir(modelo, imagenes).argmax(axis=1)
        return promedio(por_clase(confusion(yv, dicho, len(CLASES)), CLASES), "recall")

    fondo = {"azar": 1 / len(CLASES), "foto_completa": recall_promedio(xv),
             "objeto_tapado": recall_promedio(tapar_objeto(xv))}

    # 2. Prueba
    x, y = leer(datos, "probar")
    p = predecir(modelo, x)
    acierta = p.argmax(axis=1) == y
    m = confusion(y, p.argmax(axis=1), len(CLASES))
    clases = por_clase(m, CLASES)
    y_caneca = CANECA_DE[y]
    nuevo = caneca_dicha(p)

    grupos = leer_grupos(datos, y)
    mayor = None
    if grupos is None:
        avisos.append("Sin grupos válidos en separacion.csv: solo hay intervalos por foto.")
    else:
        mayor = np.bincount(np.unique(grupos, return_inverse=True)[1]).max() / len(y)
        if mayor > 0.1:
            avisos.append(f"Un solo grupo tiene el {mayor:.0%} de las fotos de prueba: "
                          "el intervalo por grupo es muy inestable y el de por foto, optimista.")

    def rangos(valores):
        return {"por_foto": intervalo(valores, np.arange(len(y))),
                "por_grupo": None if grupos is None else intervalo(valores, grupos)}

    # Línea base: responder siempre la clase (o caneca) más común del entrenamiento
    with np.load(datos / "entrenar.npz") as d:
        y_ent = d["y"]
    comun = int(np.bincount(y_ent).argmax())
    caneca_comun = int(np.bincount(CANECA_DE[y_ent]).argmax())

    metricas = {
        "umbral": umbral,
        "umbral_regla": f"menor umbral desde {PISO} con acierto >= {META} y >= {MIN_FOTOS} respuestas en validar",
        "umbral_cumple_regla": cumple,
        "validar_con_umbral": en_validar,
        "recall_promedio_validar": fondo,
        "fotos_prueba": len(y),
        "acierto": float(acierta.mean()),
        "acierto_intervalo_95": rangos(acierta),
        "f1_macro": promedio(clases, "f1"),
        "por_clase": clases,
        "confusion": {"orden": CLASES, "filas_real_columnas_predicho": m.tolist()},
        "acierto_caneca": float((nuevo == y_caneca).mean()),
        "acierto_caneca_intervalo_95": rangos(nuevo == y_caneca),
        "prueba_con_umbral": con_umbral(p, y, umbral),
        "linea_base": {
            "clase": CLASES[comun], "acierto": float((y == comun).mean()),
            "caneca": CANECAS[caneca_comun],
            "acierto_caneca": float((y_caneca == caneca_comun).mean()),
        },
        "grupos_prueba": None if grupos is None else len(np.unique(grupos)),
        "parte_del_grupo_mayor": None if mayor is None else float(mayor),
        "avisos": avisos,
    }

    # 3. Comparación por caneca, con las mismas fotos
    red, etiquetas = cargar_actual()
    actual = ordenar_canecas(predecir(red, x), etiquetas).argmax(axis=1)
    bien_n, bien_a = nuevo == y_caneca, actual == y_caneca

    def resumen(dicho):
        t = confusion(y_caneca, dicho, len(CANECAS))
        filas = por_clase(t, CANECAS)
        return {"acierto": float((dicho == y_caneca).mean()),
                "recall_promedio": promedio(filas, "recall"),
                "por_caneca": filas, "confusion": t.tolist()}

    comparacion = {
        "aviso": "Esta comparación FAVORECE al modelo nuevo: las fotos de prueba son de RealWaste, "
                 "el mismo conjunto con que se entrenó. No demuestra que sea mejor con la cámara "
                 "del celular.",
        "orden_canecas": CANECAS,
        "fotos": len(y),
        "nuevo": resumen(nuevo),
        "actual": resumen(actual),
        "diferencia_acierto": float(bien_n.mean() - bien_a.mean()),
        "diferencia_intervalo_95": rangos(bien_n.astype(float) - bien_a),
        "aciertan_los_dos": int((bien_n & bien_a).sum()),
        "solo_nuevo": int((bien_n & ~bien_a).sum()),
        "solo_actual": int((~bien_n & bien_a).sum()),
        "ninguno": int((~bien_n & ~bien_a).sum()),
    }

    salida.mkdir(parents=True, exist_ok=True)
    for nombre, contenido in (("metricas", metricas), ("comparacion", comparacion)):
        (salida / f"{nombre}.json").write_text(
            json.dumps(contenido, ensure_ascii=False, indent=2), encoding="utf-8")
    dibujar(m, CLASES, salida / "confusion.png")
    imprimir(metricas, comparacion, salida)
    return metricas, comparacion


def imprimir(m, c, salida):
    print(f"\n=== MODELO NUEVO ({m['fotos_prueba']} fotos de prueba) ===")
    r = m["acierto_intervalo_95"]
    print(f"Acierto por clase:   {pct(m['acierto'])}   (siempre \"{m['linea_base']['clase']}\": "
          f"{pct(m['linea_base']['acierto'])})")
    print(f"  rango 95 % por foto: {rango(r['por_foto'])} | por grupo: {rango(r['por_grupo'])}")
    print(f"F1 macro:            {pct(m['f1_macro'])}")
    print(f"Acierto por caneca:  {pct(m['acierto_caneca'])}   (siempre "
          f"\"{m['linea_base']['caneca']}\": {pct(m['linea_base']['acierto_caneca'])})")
    print(f"\n{'Clase':<17}{'Fotos':>6}{'Precisión':>11}{'Recall':>9}{'F1':>8}")
    for nombre, f in m["por_clase"].items():
        print(f"{nombre:<17}{f['fotos']:>6}{pct(f['precision']):>11}"
              f"{pct(f['recall']):>9}{pct(f['f1']):>8}")
    v, t = m["validar_con_umbral"], m["prueba_con_umbral"]
    print(f"\nUmbral elegido con validación: {m['umbral']:.2f}")
    print(f"  validación: acierta {pct(v['acierto'])} y responde {pct(v['cobertura'])}")
    print(f"  prueba:     acierta {pct(t['acierto'])} (caneca {pct(t['acierto_caneca'])}) "
          f"y responde {pct(t['cobertura'])}")

    b = m["recall_promedio_validar"]
    print(f"\n¿Usa el fondo? Recall promedio en validación: foto completa {pct(b['foto_completa'])}, "
          f"objeto tapado {pct(b['objeto_tapado'])}, azar {pct(b['azar'])}")

    print("\n=== NUEVO CONTRA ACTUAL (por caneca, mismas fotos) ===")
    for nombre in ("nuevo", "actual"):
        f = c[nombre]
        print(f"{nombre:<7} acierto {pct(f['acierto'])} | recall promedio {pct(f['recall_promedio'])} | "
              + ", ".join(f"{k} {pct(v['recall'])}" for k, v in f["por_caneca"].items()))
    r = c["diferencia_intervalo_95"]
    print(f"Diferencia: {100 * c['diferencia_acierto']:+.1f} puntos "
          f"(95 % por foto: {rango(r['por_foto'])}; por grupo: {rango(r['por_grupo'])})")
    print(f"Solo acierta el nuevo: {c['solo_nuevo']} | solo el actual: {c['solo_actual']}")
    print("OJO:", c["aviso"])
    for a in m["avisos"]:
        print("AVISO:", a)
    print("\nGuardado en", salida)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # tildes correctas también al guardar la salida
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--datos", type=Path, default=PREPARADO)
    a.add_argument("--modelo", type=Path, default=SALIDA / "modelo.keras")
    a.add_argument("--salida", type=Path, default=SALIDA)
    a.add_argument("--hilos", type=int, default=2, help="núcleos de CPU que puede usar")
    a = a.parse_args()

    import tensorflow as tf

    tf.config.threading.set_intra_op_parallelism_threads(a.hilos)
    tf.config.threading.set_inter_op_parallelism_threads(a.hilos)
    evaluar(a.datos, a.modelo, a.salida)
