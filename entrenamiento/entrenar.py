"""Entrena por transferencia: primero solo la última capa y luego afina la red preentrenada.

Prueba 3 formas de afinar y se queda con la mejor en VALIDACIÓN.
Aquí nunca se abre probar.npz: esa parte se mide una sola vez, al final, en otro script.
"""
import time

import numpy as np

from comun import AQUI, CLASES, PREPARADO, SALIDA, cargar_base, crear_modelo

import keras
import tensorflow as tf

tf.config.threading.set_intra_op_parallelism_threads(6)  # deja hilos libres para usar el PC
tf.config.threading.set_inter_op_parallelism_threads(2)
keras.utils.set_random_seed(42)

LOTE = 32
EPOCAS_FASE1 = 5
EPOCAS_FASE2 = 9
# (nombre, primera capa que se afina, tasa de aprendizaje inicial)
CONFIGURACIONES = [
    ("mitad final, tasa 3e-4", "block_6_expand", 3e-4),
    ("toda la red, tasa 2e-4", None, 2e-4),
    ("toda la red, tasa 6e-4", None, 6e-4),
]


def leer(nombre):
    with np.load(PREPARADO / f"{nombre}.npz") as d:
        return d["x"], d["y"]


x, y = leer("entrenar")
xv, yv = leer("validar")

# Variaciones para que no memorice: posición, tamaño y luz (los píxeles van de 0 a 255)
variar = keras.Sequential([
    keras.layers.RandomFlip("horizontal"),
    keras.layers.RandomRotation(0.12, fill_mode="reflect"),
    keras.layers.RandomZoom((-0.35, 0.15), fill_mode="reflect"),
    keras.layers.RandomTranslation(0.12, 0.12, fill_mode="reflect"),
    keras.layers.RandomBrightness(0.25, value_range=(0, 255)),
    keras.layers.RandomContrast(0.3, value_range=(0, 255)),
])


def color(img):
    """Cambia la saturación y el tono de la luz, distinto en cada foto (bombillo, sombra, sol)."""
    n = tf.shape(img)[0]
    gris = tf.reduce_mean(img, axis=-1, keepdims=True)
    img = gris + (img - gris) * tf.random.uniform((n, 1, 1, 1), 0.6, 1.4)
    img = img * tf.random.uniform((n, 1, 1, 3), 0.85, 1.15)
    return tf.clip_by_value(img, 0.0, 255.0)


opciones = tf.data.Options()
opciones.threading.private_threadpool_size = 2
entrenar = (
    tf.data.Dataset.from_tensor_slices((x, y)).shuffle(len(x), seed=42).batch(LOTE)
    .map(lambda a, b: (color(variar(tf.cast(a, tf.float32), training=True)), b), 2)
    .prefetch(2).with_options(opciones)
)
validar = tf.data.Dataset.from_tensor_slices((xv, yv)).batch(64).map(
    lambda a, b: (tf.cast(a, tf.float32), b)).prefetch(1)

# Las clases con menos fotos pesan más
cuantas = np.bincount(y, minlength=len(CLASES))
pesos_clase = {i: float(len(y) / (len(CLASES) * n)) for i, n in enumerate(cuantas)}


def por_clase(modelo):
    """Acierto en validación de cada clase."""
    p = modelo.predict(validar, verbose=0).argmax(axis=1)
    return np.array([(p[yv == c] == c).mean() for c in range(len(CLASES))])


def fase(modelo, nombre, tasa, epocas):
    pasos = int(np.ceil(len(x) / LOTE)) * epocas
    modelo.compile(
        keras.optimizers.Adam(keras.optimizers.schedules.CosineDecay(tasa, pasos, alpha=0.02)),
        "sparse_categorical_crossentropy", metrics=["accuracy"],
    )
    t = time.time()
    # Al terminar se queda con los pesos de la época de menor pérdida en validación
    h = modelo.fit(
        entrenar, validation_data=validar, epochs=epocas, class_weight=pesos_clase, verbose=2,
        callbacks=[keras.callbacks.EarlyStopping("val_loss", patience=4, restore_best_weights=True)],
    )
    mejor = int(np.argmin(h.history["val_loss"]))
    print(f"{nombre}: {time.time() - t:.0f} s, mejor época {mejor + 1}, "
          f"validación {h.history['val_accuracy'][mejor]:.3f}", flush=True)


inicio = time.time()
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "LISTO.txt").unlink(missing_ok=True)

modelo, base = crear_modelo()
with np.load(AQUI / "base_mobilenet.npz") as d:
    print("pesos preentrenados cargados:", cargar_base(base, {k: d[k] for k in d.files}))
base.trainable = False
fase(modelo, "Fase 1 (última capa)", 2e-3, EPOCAS_FASE1)
partida = modelo.get_weights()

mejor = None
for nombre, desde, tasa in CONFIGURACIONES:
    print(f"\n=== {nombre}", flush=True)
    base.trainable = True
    if desde:
        for capa in base.layers[:[c.name for c in base.layers].index(desde)]:
            capa.trainable = False
    modelo.set_weights(partida)
    fase(modelo, nombre, tasa, EPOCAS_FASE2)
    aciertos = por_clase(modelo)
    print("por clase:", {c: round(float(a), 3) for c, a in zip(CLASES, aciertos)},
          f"| promedio de clases {aciertos.mean():.3f}", flush=True)
    # Se elige por el promedio de las clases, para que las pequeñas cuenten igual
    if mejor is None or aciertos.mean() > mejor[0]:
        mejor = (aciertos.mean(), nombre, modelo.get_weights())

modelo.set_weights(mejor[2])
modelo.save(SALIDA / "modelo.keras")

# Se abre de nuevo el archivo para comprobar que quedó bien guardado
guardado = keras.models.load_model(SALIDA / "modelo.keras")
aciertos = por_clase(guardado)
assert abs(aciertos.mean() - mejor[0]) < 1e-6
total = float((guardado.predict(validar, verbose=0).argmax(axis=1) == yv).mean())
texto = (f"Configuración: {mejor[1]}\nAcierto de validación: {total:.3f} "
         f"(promedio de clases {mejor[0]:.3f})\nEs validación, usada para elegir: NO es la precisión final.\n")
(SALIDA / "LISTO.txt").write_text(texto, encoding="utf-8")
print(f"\n{texto}Tiempo total: {(time.time() - inicio) / 60:.1f} min")
