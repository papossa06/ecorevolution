# ECOREVOLUTION

Página web de una caneca inteligente que usa la cámara e inteligencia artificial para indicar en qué caneca va cada residuo: **blanca**, **negra** o **verde**.

Nació como proyecto de colegio, con idea de Ossa, Michell y Ocampo. Hoy lo continúo como proyecto personal.

## Qué incluye

- **Cámara IA:** clasifica en vivo lo que ve la cámara y muestra el porcentaje de cada clase. Si la confianza es menor al 75 %, avisa que no está segura.
- **Dashboard:** ejemplo del panel de la caneca, con datos de muestra.
- **Páginas del proyecto:** objetivos, misión, visión, integrantes y prototipo.

## Cómo abrirlo

Necesitas Python e internet (las librerías y el modelo se cargan en línea).

```
python -m http.server 8000
```

Abre http://localhost:8000, entra a **Cámara IA** y acepta el permiso de la cámara.

## Cómo funciona la IA

El modelo se entrenó con fotos en [Teachable Machine](https://teachablemachine.withgoogle.com/) y corre en el navegador con TensorFlow.js. Las imágenes de la cámara no se envían a ningún servidor.

Para usar otro modelo, publícalo en Teachable Machine y cambia la constante `MODELO` en `Camara.html`.

## Limitaciones

- No hay una clase para "sin objeto", así que puede mostrar una caneca aunque no haya ningún residuo.
- La base de datos de usuarios y puntos está en diseño.

## Tecnologías

HTML, CSS, JavaScript, TensorFlow.js, Teachable Machine y Chart.js.
