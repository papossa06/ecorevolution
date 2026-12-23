"""Datos y funciones que comparten los demás scripts."""
import os
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np

AQUI = Path(__file__).parent
DATOS = AQUI.parent / "datos"
ZIP = DATOS / "realwaste" / "realwaste.zip"
PREPARADO = DATOS / "preparado"
SALIDA = DATOS / "salida"
LADO = 224

CLASES = ["Plástico", "Papel y cartón", "Vidrio", "Metal", "Orgánico", "No aprovechable"]
CANECAS = ["Blanca", "Negra", "Verde"]
# Caneca de cada clase, en el mismo orden (Resolución 2184 de 2019)
CANECA_DE = np.array([0, 0, 0, 0, 2, 1])


def crear_modelo(clases=len(CLASES)):
    """MobileNetV2 pequeño que recibe píxeles de 0 a 255. Devuelve (modelo, base)."""
    import keras

    entrada = keras.Input((LADO, LADO, 3), name="imagen")
    x = keras.layers.Rescaling(1 / 127.5, offset=-1)(entrada)
    base = keras.applications.MobileNetV2(
        input_shape=(LADO, LADO, 3), alpha=0.35, include_top=False, weights=None
    )
    # training=False: las capas de normalización usan siempre lo ya aprendido
    x = base(x, training=False)
    x = keras.layers.GlobalAveragePooling2D()(x)
    x = keras.layers.Dropout(0.3)(x)
    salida = keras.layers.Dense(clases, activation="softmax", name="clases")(x)
    return keras.Model(entrada, salida), base


def cargar_base(base, pesos):
    """Copia pesos preentrenados (diccionario capa/variable) a la base, por nombre."""
    usados = 0
    for capa in base.layers:
        if not capa.weights:
            continue
        nuevos = []
        for v in capa.weights:
            nombre = f"{capa.name}/{v.name}"
            if nombre not in pesos:  # las capas depthwise cambian de nombre entre versiones
                nombre = f"{capa.name}/depthwise_kernel"
            if pesos[nombre].shape != tuple(v.shape):
                raise ValueError(f"{nombre}: {pesos[nombre].shape} no es {tuple(v.shape)}")
            nuevos.append(pesos[nombre])
        capa.set_weights(nuevos)
        usados += len(nuevos)
    return usados
