"""Pasa el modelo entrenado a ONNX para usarlo en prueba-residuos/ y comprueba que da lo mismo.

Uso:  python exportar.py [otro_modelo.keras]
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

from comun import AQUI, CANECA_DE, CANECAS, CLASES, PREPARADO, SALIDA

import keras
import onnxruntime as ort

DESTINO = AQUI.parent / "prueba-residuos"
LIMITE = 0.001          # diferencia máxima permitida entre Keras y ONNX
FOTOS = 24
UMBRAL_PROVISIONAL = 0.6

origen = Path(sys.argv[1]) if len(sys.argv) > 1 else SALIDA / "modelo.keras"
modelo = keras.models.load_model(origen, compile=False)
if modelo.output_shape[-1] != len(CLASES):
    sys.exit(f"El modelo tiene {modelo.output_shape[-1]} clases y comun.py tiene {len(CLASES)}")

# Fotos de validación repartidas entre todas las clases (las de prueba no se tocan)
with np.load(PREPARADO / "validar.npz") as d:
    orden = np.argsort(d["y"], kind="stable")
    elegidas = orden[np.linspace(0, len(orden) - 1, FOTOS).astype(int)]
    fotos = d["x"][elegidas].astype("float32")

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as carpeta:
    temporal = Path(carpeta) / "modelo.onnx"
    keras_dice = np.concatenate([np.asarray(modelo(f[None], training=False)) for f in fotos])
    modelo.export(str(temporal), format="onnx", verbose=False)
    contenido = temporal.read_bytes()

sesion = ort.InferenceSession(contenido, providers=["CPUExecutionProvider"])
entrada = sesion.get_inputs()[0].name
onnx_dice = np.concatenate([sesion.run(None, {entrada: f[None]})[0] for f in fotos])

diferencia = float(np.abs(keras_dice - onnx_dice).max())
cambio = float(np.ptp(keras_dice, axis=0).max())
print(f"Diferencia máxima Keras/ONNX en {FOTOS} fotos: {diferencia:.2e} (límite {LIMITE})")
print(f"Cuánto cambia la salida entre fotos: {cambio:.3f}")
# "not <" para que un NaN también falle
if not diferencia < LIMITE:
    sys.exit("FALLÓ: ONNX no da lo mismo que Keras. No se guardó nada.")
if not cambio > 0.05:
    sys.exit("FALLÓ: la salida casi no cambia con la foto, la comparación no sirve. No se guardó nada.")

metricas = SALIDA / "metricas.json"
provisional = not metricas.exists()
umbral = UMBRAL_PROVISIONAL
if not provisional:
    if metricas.stat().st_mtime < origen.stat().st_mtime:
        sys.exit("FALLÓ: metricas.json es de un modelo anterior. Ejecuta primero evaluar.py.")
    umbral = float(json.loads(metricas.read_text(encoding="utf-8"))["umbral"])
    if not 0 <= umbral < 1:
        sys.exit(f"FALLÓ: el umbral {umbral} de metricas.json no está entre 0 y 1. No se guardó nada.")

DESTINO.mkdir(exist_ok=True)
(DESTINO / "modelo.onnx").write_bytes(contenido)
(DESTINO / "clases.json").write_text(json.dumps({
    "clases": CLASES,
    "canecas": [CANECAS[i] for i in CANECA_DE],
    "umbral": umbral,
    "umbral_provisional": provisional,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"OK: {len(contenido) / 1e6:.2f} MB, umbral {umbral}{' (PROVISIONAL)' if provisional else ''}, en {DESTINO}")
