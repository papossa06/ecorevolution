# Entrenamiento del modelo propio

Entrena un modelo que reconoce el **tipo de residuo** en una foto y, con eso, su caneca.

## Clases y canecas

| Clase | Carpetas de RealWaste | Caneca |
|---|---|---|
| Plástico | Plastic | Blanca |
| Papel y cartón | Paper, Cardboard | Blanca |
| Vidrio | Glass | Blanca |
| Metal | Metal | Blanca |
| Orgánico | Food Organics, Vegetation | Verde |
| No aprovechable | Miscellaneous Trash | Negra |

Los colores son los de la Resolución 2184 de 2019 de Colombia. La relación entre carpetas y clases es una decisión de este proyecto. "Textile Trash" no se usa.

## Preparar el entorno

Probado con Python 3.12.3 en Windows, sin tarjeta gráfica. Desde la carpeta del proyecto:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r entrenamiento\requirements.txt
```

No subas `.venv` a GitHub.

## Conseguir los datos

1. Descarga RealWaste de [UCI](https://archive.ics.uci.edu/dataset/908/realwaste).
2. Guarda el ZIP, sin descomprimir, como `datos/realwaste/realwaste.zip`.
3. Para comparar con el modelo anterior, `evaluar.py` necesita `model.json`, `metadata.json` y `weights.bin` de Teachable Machine en `datos/modelo_actual/`.

La carpeta `datos/` está en `.gitignore`: las fotos no se publican.

## Orden de ejecución

```powershell
.venv\Scripts\python entrenamiento\preparar.py
.venv\Scripts\python entrenamiento\entrenar.py
.venv\Scripts\python entrenamiento\evaluar.py
.venv\Scripts\python entrenamiento\exportar.py
```

| Script | Qué hace | Qué guarda |
|---|---|---|
| `preparar.py` | Recorta las fotos a 224x224, agrupa las del mismo objeto y las reparte: cerca de 70 % entrenar, 15 % validar y 15 % probar | `datos/preparado/` |
| `entrenar.py` | Entrena la última capa, prueba 3 formas de afinar la red y se queda con la mejor en "validar" | `modelo.keras` y `LISTO.txt` en `datos/salida/` |
| `evaluar.py` | Elige el umbral de confianza con "validar", mide con "probar" y compara con el modelo anterior | `metricas.json`, `comparacion.json` y `confusion.png` en `datos/salida/` |
| `exportar.py` | Pasa el modelo a ONNX y comprueba que da lo mismo que Keras | `prueba-residuos/` |
| `importar_fotos.py` (opcional) | Revisa y separa por objeto las fotos propias ([guía](../docs/guia-fotos.md)) | `propias_*.npz` y `propias.csv` en `datos/preparado/` |

`comun.py` no se ejecuta: tiene las clases, las rutas y el modelo que comparten los demás.

## De dónde sale el modelo

Es una red MobileNetV2 (alpha 0.35). No empieza de cero: `base_mobilenet.npz` tiene los pesos de la base MobileNetV2 que venía dentro del modelo de Teachable Machine de este proyecto. Se comprobó que los 260 bloques de pesos son idénticos a los de ese modelo. Sobre esa base se entrena una capa nueva para las 6 clases.

## Cómo se evita la fuga de datos

RealWaste trae varias fotos de algunos objetos. Si una queda en "entrenar" y otra en "probar", el resultado sale inflado. Por eso:

- Se juntan las fotos muy parecidas (si sus números de archivo son cercanos, basta con menos parecido) y cada grupo va completo a una sola parte.
- El modelo y el umbral se eligen con "validar". "Probar" es solo para la medida final: si se usa para hacer ajustes, deja de servir.

El agrupamiento es automático, así que puede dejar pasar algún objeto repetido.

## Limitaciones

- **El fondo da pistas.** Todas las fotos vienen del mismo lugar y el fondo cambia según la clase. Una prueba sencilla que miraba solo los bordes de la foto acertó mucho más que el azar. Al taparle el objeto, nuestro modelo cae casi al azar (ver Resultados), buena señal, pero solo las fotos en otros fondos lo confirman.
- **"Probar" también es RealWaste.** Mide fotos del mismo lugar, no la cámara de un celular en otro sitio. Para eso hacen falta fotos propias.
- **No hay clase "Nada".** Sin ningún objeto, el modelo igual reparte su respuesta entre las 6 clases.
- **La clase no dice si está limpio.** En RealWaste hay envases sucios marcados como plástico, y aquí cuentan como caneca blanca.
- **Hay etiquetas discutibles.** Por ejemplo, el icopor está en Plastic, y algunos libros y cuadernos en Miscellaneous Trash.
- **La caneca es más fácil que la clase.** Cerca del 70 % de las fotos usadas van a la blanca, así que responder siempre "blanca" ya acierta esa parte.

## Resultados

Medidos una sola vez, el 22 de diciembre de 2026, con 665 fotos de prueba **de RealWaste**. No miden cómo funciona con un celular en una casa.

| Medida | Resultado | Para comparar |
|---|---|---|
| Acierto del tipo de residuo | **76,8 %** (entre 69 % y 83 %, agrupando fotos del mismo objeto) | 21,7 % respondiendo siempre lo mismo |
| F1 promedio de las clases | 75,1 % | |
| Acierto de la caneca | **89,6 %** | 69,8 % respondiendo siempre "blanca" |

| Clase | Fotos | Precisión | Recall |
|---|---|---|---|
| Plástico | 138 | 88,0 % | 52,9 % |
| Papel y cartón | 144 | 87,8 % | 89,6 % |
| Vidrio | 63 | 82,0 % | 79,4 % |
| Metal | 119 | 58,0 % | 88,2 % |
| Orgánico | 127 | 87,3 % | 92,1 % |
| No aprovechable | 74 | 62,7 % | 50,0 % |

*Precisión*: de lo que llamó así, cuánto lo era. *Recall*: de lo que había, cuánto encontró.

![Matriz de confusión](../docs/confusion.png)

- **Lo que más falla:** confunde el 30 % de los plásticos con metal, y solo encuentra la mitad de los no aprovechables.
- **Con umbral de 0,75** responde el 77 % de las fotos y acierta el tipo en el 86 % de ellas. En el resto dice que no está seguro.
- **¿Usa el fondo?** En validación, el recall promedio es 78,2 % con la foto completa y 19,4 % con el objeto tapado; el azar da 16,7 %.
- **Contra el modelo anterior** (el de tres canecas), en las mismas fotos: 89,6 % contra 32,6 % por caneca. La comparación favorece al nuevo, porque se entrenó con fotos de este mismo conjunto. No demuestra que sea mejor con el celular.

## Datos y licencia

**RealWaste**, de Sam Single, Saeid Iranmanesh y Raad Raad.

- Datos: Single, S., Iranmanesh, S., & Raad, R. (2023). *RealWaste* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5SS4G
- Artículo: Single, S., Iranmanesh, S., & Raad, R. (2023). *RealWaste: A Novel Real-Life Data Set for Landfill Waste Classification Using Deep Learning*. Information, 14(12), 633. https://doi.org/10.3390/info14120633

**Las fuentes no coinciden en la licencia** (revisado el 22 de diciembre de 2026):

- La [página de UCI](https://archive.ics.uci.edu/dataset/908/realwaste) dice [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- El README dentro del ZIP y el [GitHub de los autores](https://github.com/sam-single/realwaste) dicen [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), que no permite uso comercial y pide compartir las adaptaciones con la misma licencia.

Mientras los autores no lo aclaren, este proyecto sigue la más estricta: uso personal y educativo, sin fines comerciales.

**Qué se modificó:** se dejó por fuera "Textile Trash", se juntaron carpetas en 6 clases y las fotos se redujeron a 224x224. Al entrenar se les aplican cambios al azar de posición, tamaño, luz y color. Las fotos, originales o modificadas, no se publican en este repositorio.
