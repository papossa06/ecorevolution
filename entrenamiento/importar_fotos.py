"""Prepara las fotos propias: las revisa, las recorta y las separa por OBJETO en ajustar y probar.

Estructura: datos/propias/<clase>/<objeto>/<fotos>, p. ej. datos/propias/plastico/botella-coca/
Un mismo objeto nunca queda en los dos lados: así se mide con objetos que el modelo no ha visto.
Las fotos originales no se modifican. Guía para tomarlas: docs/guia-fotos.md
"""
import argparse
import csv
import hashlib
import io
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from comun import CLASES, DATOS, LADO, PREPARADO

NOMBRES = [*CLASES, "Nada"]  # Nada = 6
CARPETAS = ["plastico", "papel-y-carton", "vidrio", "metal", "organico", "no-aprovechable", "nada"]
OTROS_NOMBRES = {"papel": 1, "carton": 1, "organicos": 4, "metales": 3, "plasticos": 0}
EXTENSIONES = {".jpg", ".jpeg", ".png"}
IGNORAR = {".aae", ".db", ".ini", ".ds_store"}  # archivos que agregan el iPhone, Windows o Mac
MINIMO_FOTOS = 5  # por objeto
PARA_AJUSTAR = 0.6
SEMILLA = 42


def simple(nombre):
    """'Botella Café' -> 'botella-cafe': sin tildes, mayúsculas ni espacios."""
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    # Si no queda nada (p. ej. un nombre solo con emojis), se usa tal cual
    return re.sub(r"[^a-z0-9]+", "-", sin_tildes.lower()).strip("-") or nombre


def es_heic(datos):
    """Reconoce una foto HEIC por su contenido, aunque se llame .jpg."""
    return datos[4:8] == b"ftyp" and datos[8:12] in {b"heic", b"heix", b"hevc", b"heim", b"heis", b"mif1", b"msf1"}


def preparar(datos):
    """Endereza la foto y la recorta igual que preparar.py: cuadrado del centro a 224x224."""
    with Image.open(io.BytesIO(datos)) as original:
        img = ImageOps.exif_transpose(original).convert("RGB")
    lado = min(img.size)
    x, y = (img.width - lado) // 2, (img.height - lado) // 2
    img = img.crop((x, y, x + lado, y + lado)).resize((LADO, LADO), Image.Resampling.BILINEAR)
    return np.asarray(img)


def leer(entrada):
    """Devuelve ({clase: {objeto: [(ruta, píxeles)]}}, avisos)."""
    clases = {c: {} for c in range(len(NOMBRES))}
    avisos, heic, vistas = [], [], {}
    for carpeta in sorted(entrada.iterdir()):
        if not carpeta.is_dir():
            if carpeta.suffix.lower() in EXTENSIONES | {".heic", ".heif"}:
                avisos.append(f"{carpeta.name}: está suelta. Ponla en la carpeta de su clase y su objeto.")
            continue
        nombre = simple(carpeta.name)
        clase = CARPETAS.index(nombre) if nombre in CARPETAS else OTROS_NOMBRES.get(nombre)
        if clase is None:
            avisos.append(f'Carpeta "{carpeta.name}": no la conozco y no la usé. Las válidas son: {", ".join(CARPETAS)}.')
            continue
        for objeto in sorted(carpeta.iterdir()):
            if not objeto.is_dir():
                if objeto.suffix.lower() in EXTENSIONES | {".heic", ".heif"}:
                    avisos.append(f"{carpeta.name}/{objeto.name}: está suelta. Ponla en una carpeta con el nombre "
                                  "de su objeto.")
                continue
            clave = f"{CARPETAS[clase]}/{simple(objeto.name)}"
            fotos = clases[clase].setdefault(clave, [])
            for ruta in sorted(p for p in objeto.rglob("*") if p.is_file()):
                corta = ruta.relative_to(entrada).as_posix()
                extension = ruta.suffix.lower()
                if extension in IGNORAR or ruta.name.lower() in IGNORAR:
                    continue
                if extension in {".heic", ".heif"}:
                    heic.append(corta)
                    continue
                if extension not in EXTENSIONES:
                    avisos.append(f"{corta}: no es una foto JPG o PNG, no la usé.")
                    continue
                datos = ruta.read_bytes()
                if es_heic(datos):
                    heic.append(corta)
                    continue
                huella = hashlib.sha256(datos).digest()
                if huella in vistas:
                    avisos.append(f"{corta}: es la misma foto que {vistas[huella]}, usé solo una. "
                                  "Revisa que esté en el objeto correcto.")
                    continue
                try:
                    pixeles = preparar(datos)
                except Exception:  # Pillow lanza errores muy distintos según el daño
                    avisos.append(f"{corta}: el archivo está dañado o incompleto. Vuelve a copiarlo del celular.")
                    continue
                vistas[huella] = corta
                fotos.append((corta, pixeles))
    if heic:
        avisos.append(f"{len(heic)} foto(s) en formato HEIC, que este programa no lee: {', '.join(heic[:5])}"
                      f"{'...' if len(heic) > 5 else ''}\n    Solución: en el iPhone, Ajustes > Cámara > Formatos > "
                      "Más compatible, y repite esas fotos.\n    Cambiarle el nombre a .jpg no sirve.")
    return clases, avisos


def separar(objetos, clase):
    """Elige al azar (siempre igual) qué objetos van a ajustar; el resto va a probar."""
    n = len(objetos)
    if n < 2:
        return set(objetos)
    orden = np.random.default_rng([SEMILLA, clase]).permutation(sorted(objetos)).tolist()
    return set(orden[:min(max(round(PARA_AJUSTAR * n), 1), n - 1)])


def main():
    for salida in (sys.stdout, sys.stderr):
        salida.reconfigure(errors="replace")  # nombres con símbolos raros en la consola de Windows
    ap = argparse.ArgumentParser(description="Prepara las fotos propias para ajustar y probar el modelo.")
    ap.add_argument("--entrada", type=Path, default=DATOS / "propias", help="carpeta con las fotos")
    ap.add_argument("--salida", type=Path, default=PREPARADO, help="carpeta donde se guarda el resultado")
    args = ap.parse_args()

    if not args.entrada.is_dir():
        sys.exit(f"No encuentro la carpeta {args.entrada}\nCréala y pon adentro: {', '.join(CARPETAS)}.\n"
                 "Los pasos están en docs/guia-fotos.md")
    print(f"Leyendo las fotos de {args.entrada} ...")
    clases, avisos = leer(args.entrada)

    filas = {"ajustar": [], "probar": []}  # (ruta, píxeles, clase, objeto)
    tabla = []
    for c, objetos in clases.items():
        uno = "una escena" if NOMBRES[c] == "Nada" else "un objeto"
        for clave, fotos in objetos.items():
            if len(fotos) < MINIMO_FOTOS:
                avisos.append(f"{clave}: tiene {len(fotos)} foto(s) útiles; lo ideal es {MINIMO_FOTOS} o más.")
        objetos = {clave: fotos for clave, fotos in objetos.items() if fotos}
        if not objetos:
            avisos.append(f"{NOMBRES[c]}: no hay fotos (carpeta {CARPETAS[c]}).")
        elif len(objetos) == 1:
            avisos.append(f"{NOMBRES[c]}: solo hay {uno}. Sirve para ajustar, pero no para medir. Agrega más.")
        de_ajustar = separar(objetos, c)
        cuenta = {"ajustar": [0, 0], "probar": [0, 0]}
        for clave, fotos in objetos.items():
            parte = "ajustar" if clave in de_ajustar else "probar"
            cuenta[parte][0] += 1
            cuenta[parte][1] += len(fotos)
            filas[parte] += [(ruta, pixeles, c, clave) for ruta, pixeles in fotos]
        tabla.append((NOMBRES[c], *cuenta["ajustar"], *cuenta["probar"]))

    total = len(filas["ajustar"]) + len(filas["probar"])
    if total:
        repetidos = {f[3] for f in filas["ajustar"]} & {f[3] for f in filas["probar"]}
        assert not repetidos, f"objetos en los dos lados: {repetidos}"
        args.salida.mkdir(parents=True, exist_ok=True)
        for parte, lista in filas.items():
            x = np.stack([f[1] for f in lista]) if lista else np.zeros((0, LADO, LADO, 3), np.uint8)
            np.savez(args.salida / f"propias_{parte}.npz", x=x,
                     y=np.array([f[2] for f in lista], dtype=np.int64),
                     objeto=np.array([f[3] for f in lista], dtype=str))
        # utf-8-sig: Excel muestra bien las tildes
        with open(args.salida / "propias.csv", "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows([["foto", "clase", "objeto", "parte"],
                                     *((ruta, NOMBRES[c], clave, parte)
                                       for parte, lista in filas.items() for ruta, _, c, clave in lista)])

    print("\nRESUMEN" + " " * 13 + "ajustar              probar")
    for nombre, *n in tabla:
        print(f"{nombre:<18}{n[0]:>3} obj. {n[1]:>4} fotos {n[2]:>5} obj. {n[3]:>4} fotos")
    if avisos:
        print(f"\nPARA REVISAR ({len(avisos)})")
        for a in avisos:
            print("  -", a)
    if not total:
        sys.exit("\nNo encontré ninguna foto que sirva, así que no guardé nada.")
    print(f"\nListo: {total} fotos guardadas en {args.salida}")
    print("Tus fotos originales no se tocaron.")


if __name__ == "__main__":
    main()
