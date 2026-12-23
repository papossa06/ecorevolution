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

## Próximos pasos

- [ ] Probar el modelo actual con residuos reales.
- [ ] Entrenar un modelo propio que reconozca el tipo de residuo, con una clase "Nada".
- [ ] Medir su precisión con objetos que no se usaron al entrenar.
- [ ] Mostrar el residuo detectado y su caneca.

## Tecnologías

HTML, CSS, JavaScript, TensorFlow.js, Teachable Machine y Chart.js.
