# ECOREVOLUTION

Clasificador de residuos con cámara e inteligencia artificial. Muéstrale un residuo y te dice en qué caneca va: **blanca**, **negra** o **verde**.

**[Probar la cámara](https://papossa06.github.io/ecorevolution/Camara.html)** (funciona en el navegador, sin instalar nada)

## Qué va en cada caneca

Según el código de colores de Colombia (Resolución 2184 de 2019):

| Caneca | Residuos |
|---|---|
| Blanca | Aprovechables limpios y secos: plástico, vidrio, metal, papel y cartón |
| Negra | No aprovechables: papel higiénico, servilletas, papel o cartón con comida |
| Verde | Orgánicos: restos de comida, cáscaras, residuos de jardín |

## Cómo funciona

- El modelo se entrenó con fotos en [Teachable Machine](https://teachablemachine.withgoogle.com/) y corre en el navegador con TensorFlow.js.
- Las imágenes de la cámara no se envían a ningún servidor.
- El resultado promedia varias lecturas. Si la confianza es menor al 75 %, avisa que no está seguro.

## Modelo nuevo: qué residuo es (en prueba)

**[Probar la versión nueva](https://papossa06.github.io/ecorevolution/prueba-residuos/)**: dice el tipo de residuo (plástico, papel y cartón, vidrio, metal, orgánico o no aprovechable) y su caneca.

Lo entrené en Python con TensorFlow, partiendo de una red MobileNetV2 ya entrenada, y corre en el navegador con ONNX Runtime Web. En 665 fotos de prueba del conjunto público RealWaste acertó el tipo en el **76,8 %** y la caneca en el **89,6 %** (responder siempre "blanca" daría 69,8 %). Todavía no se ha medido con fotos de celular.

El método, los resultados por clase y las limitaciones están en [entrenamiento/README.md](entrenamiento/README.md).

## Abrirlo en tu PC

Necesitas Python e internet (las librerías y el modelo se cargan en línea).

```
python -m http.server 8000
```

Abre http://localhost:8000 y acepta el permiso de la cámara.

## Historia

Nació como proyecto de colegio, con idea de Ossa, Michell y Ocampo. En ese momento un ESP32 movía las canecas según lo que veía la IA. Hoy lo continúo como proyecto personal, enfocado solo en la cámara.

## Limitaciones

- Reconoce la caneca, no el tipo exacto de residuo.
- No hay una clase para "sin objeto", así que puede mostrar una caneca aunque no haya nada.
- La precisión todavía no se ha medido.

## Pruebas en un iPhone

Pruebas manuales con el modelo actual (22 de diciembre de 2026):

| Qué vio la cámara | Resultado |
|---|---|
| Servilleta | La reconoció con más del 90 % |
| Papel y botella | La misma caneca para los dos: el modelo no distingue el material |
| Cámara tapada, sin objeto | Blanco con 60 %: no llega al mínimo de 75 %, así que no da una caneca por segura |

Falta probar residuos orgánicos. Son pocas pruebas, no una medida de precisión.

## Próximos pasos

- [ ] Probar el modelo actual con residuos orgánicos.
- [x] Entrenar un modelo propio que reconozca el tipo de residuo.
- [ ] Agregar fotos propias y una clase "Nada" ([guía](docs/guia-fotos.md)).
- [x] Medir su precisión con fotos de prueba de RealWaste.
- [ ] Medirla con objetos propios, en una casa y con el celular.
- [ ] Pasar el modelo nuevo a la cámara principal cuando demuestre que es mejor.

## Cómo trabajo con ramas

Uso GitHub Flow: `main` siempre está estable y es lo que publica GitHub Pages. Cada cambio se hace en una rama corta.

1. Actualizar `main` antes de empezar.
2. Crear una rama con prefijo `feature/` (algo nuevo), `fix/` (un arreglo) o `docs/` (documentación).
3. Hacer commits pequeños.
4. Subir la rama y abrir un pull request.
5. Revisar los cambios y probar la página.
6. Hacer merge a `main` y borrar la rama.

```
git switch main
git pull
git switch -c feature/nombre-corto

# ...hacer cambios y probar...
git add archivo.html
git commit -m "Describe el cambio"
git push -u origin feature/nombre-corto

# después del merge en GitHub
git switch main
git pull
git branch -d feature/nombre-corto
```

## Tecnologías

HTML, CSS, JavaScript, TensorFlow.js y Teachable Machine. El modelo nuevo usa Python, TensorFlow/Keras, NumPy y ONNX Runtime Web.

## Créditos

El modelo nuevo (`prueba-residuos/modelo.onnx`) se entrenó con [RealWaste](https://doi.org/10.24432/C5SS4G), de Sam Single, Saeid Iranmanesh y Raad Raad (2023). Se comparte para uso no comercial, con licencia [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es). [Detalles](entrenamiento/README.md#datos-y-licencia).
