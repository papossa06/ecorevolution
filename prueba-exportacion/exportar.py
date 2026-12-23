"""Prueba mínima: ¿un modelo de Keras se puede pasar a ONNX y da lo mismo?

NO entrena nada: los pesos son aleatorios, el resultado no significa nada.
Uso (dentro de un entorno con requirements.txt):  python exportar.py
"""
import json
import os
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import keras
import numpy as np
import onnx
import onnxruntime as ort
from PIL import Image

AQUI = Path(__file__).parent
LADO = 224
CLASES = 7
LIMITE = 0.001  # diferencia máxima permitida entre Keras y ONNX

keras.utils.set_random_seed(42)

# 1. El modelo. Recibe píxeles de 0 a 255 y él mismo los pasa a [-1, 1].
entrada = keras.Input((LADO, LADO, 3), batch_size=1, name="imagen")
x = keras.layers.Rescaling(1 / 127.5, offset=-1)(entrada)
base = keras.applications.MobileNetV2(
    input_shape=(LADO, LADO, 3), alpha=0.35, include_top=False, weights=None
)
x = base(x, training=False)
x = keras.layers.GlobalAveragePooling2D()(x)
salida = keras.layers.Dense(CLASES, activation="softmax", name="clases")(x)
modelo = keras.Model(entrada, salida)

# Con pesos aleatorios la señal se apaga por el camino y las 7 salidas dan 1/7:
# la comparación pasaría aunque la exportación estuviera mal. Para evitarlo se
# ajustan las capas de normalización con ruido (esto no es entrenar).
for capa in base.layers:
    if isinstance(capa, keras.layers.BatchNormalization):
        capa.momentum = 0.0
base(np.random.uniform(-1, 1, (8, LADO, LADO, 3)).astype("float32"), training=True)

# 2. Imagen de prueba generada: degradados y un círculo.
fila, col = np.mgrid[0:LADO, 0:LADO]
circulo = (fila - 112) ** 2 + (col - 112) ** 2 < 60**2
pixeles = np.stack([col, fila, np.where(circulo, 230, 40)], axis=-1).astype("uint8")
Image.fromarray(pixeles).save(AQUI / "imagen_prueba.png")
# Los mismos píxeles sin comprimir, para saber si un fallo es de la imagen o del modelo.
(AQUI / "pixeles_prueba.bin").write_bytes(pixeles.tobytes())
lote = pixeles[None].astype("float32")

# 3. Exportar a ONNX. Keras exige haber usado el modelo al menos una vez.
modelo(lote, training=False)
ruta = AQUI / "modelo.onnx"
modelo.export(str(ruta), format="onnx", verbose=False)

# 4. Comparar Keras con ONNX usando la misma imagen, y otra negra de control.
sesion = ort.InferenceSession(str(ruta), providers=["CPUExecutionProvider"])
nombre = sesion.get_inputs()[0].name


def comparar(datos):
    k = np.asarray(modelo(datos, training=False))[0]
    o = sesion.run(None, {nombre: datos})[0][0]
    return k, float(np.abs(k - o).max())


esperado, diferencia = comparar(lote)
control, diferencia_control = comparar(np.zeros_like(lote))
sensibilidad = float(np.abs(esperado - control).max())

grafo = onnx.load(ruta)
onnx.checker.check_model(grafo)
opset = {o.domain or "ai.onnx": o.version for o in grafo.opset_import}
print("Salida de Keras:       ", np.round(esperado, 4))
print("Salida imagen negra:   ", np.round(control, 4))
print(f"Diferencia Keras/ONNX:  {diferencia:.2e} (control {diferencia_control:.2e})")
print(f"Cambio entre imágenes:  {sensibilidad:.3f}")
print(f"Modelo: {ruta.stat().st_size / 1e6:.2f} MB, opset {opset}, "
      f"{modelo.count_params()} parámetros")
print("Entrada:", nombre, sesion.get_inputs()[0].shape,
      "| Operaciones:", sorted({n.op_type for n in grafo.graph.node}))

(AQUI / "esperado.json").write_text(json.dumps({
    "entrada": nombre,
    "forma": [1, LADO, LADO, 3],
    "limite": LIMITE,
    "salida": [float(v) for v in esperado],
}, indent=2) + "\n", encoding="utf-8")

assert max(diferencia, diferencia_control) < LIMITE, "ONNX no da lo mismo que Keras"
assert sensibilidad > 0.05, "La salida casi no cambia con la imagen: la prueba no sirve"
print("OK")
