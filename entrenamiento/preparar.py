"""Lee RealWaste del ZIP, agrupa las fotos del mismo objeto y separa entrenar, validar y probar.

RealWaste tiene varias fotos de cada objeto (a veces girado). Si una quedara en
"entrenar" y otra en "probar", la precisión saldría inflada, así que cada grupo va completo a una parte.
"""
import csv
import io
import re
import zipfile

import numpy as np
from PIL import Image

from comun import AQUI, CLASES, LADO, PREPARADO, ZIP, cargar_base, crear_modelo

import keras
import tensorflow as tf

tf.config.threading.set_intra_op_parallelism_threads(8)  # deja hilos libres para usar el PC
tf.config.threading.set_inter_op_parallelism_threads(2)

# Carpeta de RealWaste -> clase nuestra. "Textile Trash" se deja por fuera.
CARPETAS = {
    "Plastic": 0, "Paper": 1, "Cardboard": 1, "Glass": 2, "Metal": 3,
    "Food Organics": 4, "Vegetation": 4, "Miscellaneous Trash": 5,
}
# Reglas (salto máximo entre números de archivo, parecido mínimo) para unir dos fotos.
# Las fotos seguidas suelen ser del mismo objeto, por eso se les exige menos parecido.
# Los valores se eligieron mirando pares de fotos cerca de cada límite.
REGLAS = [(None, 0.77), (5, 0.55), (2, 0.45)]
PARTES = ["entrenar", "validar", "probar"]
PORCION = np.array([0.70, 0.15, 0.15])


def leer_fotos():
    fotos, clases, nombres = [], [], []
    with zipfile.ZipFile(ZIP) as z:
        for ruta in sorted(z.namelist()):
            m = re.search(r"([^/]+)/[^/]+\.jpe?g$", ruta, re.I)
            if not m or m[1] not in CARPETAS:
                continue
            img = Image.open(io.BytesIO(z.read(ruta))).convert("RGB")
            lado = min(img.size)  # recorte cuadrado al centro, igual que hace la cámara
            x, y = (img.width - lado) // 2, (img.height - lado) // 2
            img = img.crop((x, y, x + lado, y + lado)).resize((LADO, LADO), Image.Resampling.BILINEAR)
            fotos.append(np.asarray(img))
            clases.append(CARPETAS[m[1]])
            nombres.append(ruta)
    return fotos, np.array(clases), nombres


def parecido_entre(fotos):
    """Parecido (coseno, máximo 1) de cada par según la red preentrenada, probando 4 giros."""
    modelo, base = crear_modelo()
    with np.load(AQUI / "base_mobilenet.npz") as d:
        cargar_base(base, {k: d[k] for k in d.files})
    # La salida del promedio global (antes de Dropout y Dense) describe la foto
    rasgos = keras.Model(modelo.input, modelo.layers[-3].output)
    f = []
    for giro in range(4):
        f.append(np.concatenate([
            rasgos.predict_on_batch(np.rot90(np.stack(fotos[i:i + 64]), giro, (1, 2)).astype("float32"))
            for i in range(0, len(fotos), 64)
        ]))
    f = np.stack(f)
    # Quita lo común a todas las fotos (el fondo claro) para comparar solo los objetos
    f = (f - f.mean((0, 1))) / (f.std((0, 1)) + 1e-2)
    f /= np.linalg.norm(f, axis=2, keepdims=True)
    s = np.max([f[0] @ f[g].T for g in range(4)], axis=0)
    return np.maximum(s, s.T)


def agrupar(unidas):
    """Junta en un mismo grupo las fotos conectadas entre sí."""
    grupo = np.arange(len(unidas))

    def raiz(i):
        while grupo[i] != i:
            grupo[i] = grupo[grupo[i]]
            i = grupo[i]
        return i

    for i, j in zip(*np.where(np.triu(unidas, 1))):
        grupo[raiz(j)] = raiz(i)
    return np.array([raiz(i) for i in range(len(unidas))])


def repartir(grupo, clases):
    """Pone cada grupo (primero los grandes) en la parte a la que más le falta."""
    rng = np.random.default_rng(42)
    ids, tamanos = np.unique(grupo, return_counts=True)
    orden = rng.permutation(len(ids))
    orden = orden[np.argsort(-tamanos[orden], kind="stable")]
    meta = PORCION[:, None] * np.bincount(clases, minlength=len(CLASES))
    lleva = np.zeros_like(meta)
    parte = np.full(len(grupo), -1)
    for g in ids[orden]:
        suyas = grupo == g
        cuenta = np.bincount(clases[suyas], minlength=len(CLASES))
        falta = ((meta - lleva) / meta) @ cuenta
        p = int(np.argmax(falta))
        parte[suyas] = p
        lleva[p] += cuenta
    return parte


fotos, clases, nombres = leer_fotos()
print(len(fotos), "fotos:", {c: int((clases == i).sum()) for i, c in enumerate(CLASES)})

parecido = parecido_entre(fotos)
carpeta = np.array([n.split("/")[-2] for n in nombres])
numero = np.array([int(re.search(r"_(\d+)\.", n)[1]) for n in nombres])
misma = carpeta[:, None] == carpeta[None]
salto = np.abs(numero[:, None] - numero[None])
unidas = np.zeros(parecido.shape, bool)
for maximo, minimo in REGLAS:
    cerca = True if maximo is None else misma & (salto <= maximo)
    unidas |= cerca & (parecido >= minimo)
grupo = agrupar(unidas)
tamanos = np.unique(grupo, return_counts=True)[1]
print("grupos:", len(tamanos), "| de más de una foto:", int((tamanos > 1).sum()),
      "| los mayores:", sorted(tamanos.tolist())[-6:])

parte = repartir(grupo, clases)
assert (parte >= 0).all()
assert not (unidas & (parte[:, None] != parte[None])).any(), "un grupo quedó repartido"

PREPARADO.mkdir(parents=True, exist_ok=True)
for p, nombre in enumerate(PARTES):
    cuales = np.flatnonzero(parte == p)
    np.savez(PREPARADO / f"{nombre}.npz", x=np.stack([fotos[i] for i in cuales]), y=clases[cuales])
    print(nombre, len(cuales), "fotos, por clase:", np.bincount(clases[cuales], minlength=len(CLASES)).tolist(),
          "| grupos por clase:", [len(set(grupo[cuales][clases[cuales] == c])) for c in range(len(CLASES))])
with open(PREPARADO / "separacion.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["foto", "clase", "grupo", "parte"], *zip(nombres, clases, grupo, parte)])
