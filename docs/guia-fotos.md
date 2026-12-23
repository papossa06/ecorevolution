# Guía para tomar las fotos

Sirven para dos cosas: enseñarle al modelo cómo son los residuos en una casa real y medirlo con objetos que nunca vio.

## 1. Antes de empezar (iPhone)

- [ ] **Formato JPG:** Ajustes > Cámara > Formatos > **Más compatible**. Hazlo antes: no cambia las fotos ya tomadas.
- [ ] **Sin ubicación:** Ajustes > Privacidad y seguridad > Localización > Cámara > **Nunca**. Al terminar puedes volver a activarla.
- [ ] Live Photo apagado, sin filtros y sin modo Retrato.
- [ ] Limpia el lente.

(En algunos iPhone, "Ajustes" se llama "Configuración").

## 2. Cuántas fotos

| Qué | Objetos | Fotos de cada uno |
|---|---|---|
| Cada una de las 6 clases | 5 a 10 distintos | 5 a 8 |
| Nada | 6 lugares distintos | 5 |

Si no alcanza el tiempo, **más objetos vale más que más fotos del mismo**. Dos botellas iguales cuentan como el mismo objeto.

## 3. Qué fotografiar

| Clase (carpeta) | Ejemplos |
|---|---|
| Plástico (`plastico`) | botella de gaseosa o agua, bolsa de leche lavada, tarro de champú, envase de yogur limpio, tapa |
| Papel y cartón (`papel-y-carton`) | hoja de cuaderno, periódico, caja de cereal, caja de huevos de cartón, tubo de papel higiénico |
| Vidrio (`vidrio`) | botella de cerveza, frasco de café o mermelada, compotera |
| Metal (`metal`) | lata de gaseosa, de atún o de fríjoles, tapa metálica, papel aluminio limpio |
| Orgánico (`organico`) | cáscara de plátano, naranja, papa o huevo, restos de verdura, cuncho de café |
| No aprovechable (`no-aprovechable`) | servilleta, paquete de papas, vaso de icopor, cartón con grasa, esfero gastado |

### Casos dudosos

| Objeto | Clase para la foto | Por qué |
|---|---|---|
| Servilleta usada o sucia | No aprovechable | MinAmbiente la pone en negro [2][3] |
| Servilleta limpia | No aprovechable | MinAmbiente dice "servilletas", sin separar limpias de sucias [2][3] |
| Cartón o papel con grasa o comida | No aprovechable | Contaminado con comida va en negro [2]. La parte limpia de la caja de pizza sí es cartón [4] |
| Paquete de papas (metalizado) | No aprovechable | MinAmbiente pone los "papeles metalizados" en negro [2] y MinTIC las envolturas de alimento [4] |
| Vaso o plato de icopor | No aprovechable ⚠️ | **No está claro:** la norma no lo nombra. MinTIC lo pone en negro [4], pero técnicamente se puede reciclar y otras guías dicen blanco |
| Tetrapak (caja de leche o jugo) | Papel y cartón ⚠️ | Va en **blanco** ("multicapa" en la norma [1]). La clase es decisión nuestra, porque no hay una para multicapa |

La norma fija los colores: blanco para aprovechables (plástico, vidrio, metales, multicapa, papel y cartón), verde para orgánicos aprovechables y negro para lo demás. **No trae la lista de casos dudosos**; esos salen de guías oficiales, y tu municipio puede tener reglas propias.

No fotografíes pilas, bombillos, medicinas, jeringas ni papel higiénico usado: necesitan otro manejo o son un riesgo.

## 4. Cómo tomarlas

**Un solo objeto, en el centro.** El programa recorta un cuadrado del centro, así que lo que quede arriba o abajo se pierde.

En las 5 a 8 fotos de cada objeto, cambia:

- [ ] **Fondo:** mesa, piso, cama, cartón, baldosa. Al menos 3. Es lo más importante, porque las fotos que ya tenemos son casi todas de fondo claro.
- [ ] **Luz:** ventana, bombillo, algo de sombra.
- [ ] **Ángulo:** desde arriba, de lado, inclinado.
- [ ] **Distancia:** en unas que llene el cuadro, en otras que ocupe más o menos la mitad.
- [ ] **Estado:** entero, aplastado o arrugado, si se puede.

Usa **los mismos fondos para todas las clases**. Si todo el plástico sale en la mesa y todo el vidrio en el piso, el modelo aprende la mesa y el piso.

Evita: fotos borrosas, varios residuos juntos, zoom, capturas de pantalla y fotos de internet.

### Fotos de "Nada"

Es lo que ve la cámara cuando no hay ningún residuo. Haz 5 fotos en cada lugar, moviendo un poco el celular:

- [ ] mesa vacía
- [ ] piso
- [ ] pared
- [ ] mano vacía
- [ ] cuarto o cocina de lejos, sin residuos a la vista
- [ ] lente tapado con el dedo

## 5. Cuidado

- **Vidrio roto: no lo uses.** Solo botellas y frascos enteros.
- **Latas:** el borde corta. No metas los dedos ni las aplastes con la mano.
- Lávate las manos después de tocar residuos.
- **Privacidad:** nada de caras, otras personas, documentos, recibos, direcciones, pantallas ni etiquetas de envío. Mira también los reflejos en vidrio y metal. Si algo salió, borra la foto.

## 6. El truco para no confundir objetos

1. Escribe en un papel la clase y el objeto: `plastico / botella-coca`.
2. **Tómale una foto al papel.**
3. Toma seguidas todas las fotos de ese objeto.
4. Pasa al siguiente con otro papel.

En el PC, ordenadas por nombre, cada foto del papel dice a qué carpeta van las que siguen. **La foto del papel no se copia en ninguna carpeta.**

## 7. Pasarlas al PC con Windows

**Opción principal: cable USB**

1. Conecta el iPhone, desbloquéalo y toca **Confiar** o **Permitir**.
2. Abre Explorador de archivos > Este equipo > Apple iPhone > Internal Storage > DCIM. Si no aparece, instala **Dispositivos Apple** desde Microsoft Store, que es lo que recomienda Apple [5].
3. Copia las fotos de hoy a una carpeta temporal del PC, por ejemplo `fotos-iphone`.
4. Revisa que terminen en **.JPG**. Si dicen .HEIC, revisa la sección 1 y repítelas; cambiarles el nombre no sirve.

Si usas Fotos de iCloud, los originales deben estar descargados en el iPhone.

**Alternativa: nube.** Desde Fotos, selecciónalas > Compartir > **Opciones** > apaga **Ubicación** [6], y guárdalas en tu Drive u OneDrive **privado**. Después descárgalas en el PC. No uses WhatsApp: les baja la calidad.

## 8. Ordenarlas en carpetas

Siempre igual: **clase / objeto / fotos**.

```
datos/propias/
  plastico/
    botella-coca/      IMG_0001.JPG, IMG_0002.JPG ...
    bolsa-leche/
  papel-y-carton/
    caja-cereal/
  vidrio/
  metal/
  organico/
  no-aprovechable/
  nada/
    mesa-cocina/       (aquí la carpeta es el lugar)
    lente-tapado/
```

- **Una carpeta por objeto real.** Dos botellas distintas: `botella-coca` y `botella-agua`. Si repartes un objeto en dos carpetas, la medición sale engañosa.
- No hay que cambiarles el nombre a las fotos.

Para crear las 7 carpetas de una vez, abre PowerShell en la carpeta del proyecto y pega:

```powershell
"plastico","papel-y-carton","vidrio","metal","organico","no-aprovechable","nada" | ForEach-Object { mkdir "datos/propias/$_" -Force }
```

## 9. Revisarlas

```powershell
python entrenamiento/importar_fotos.py
```

Muestra cuántas fotos quedaron por clase y qué hay que arreglar. No cambia tus originales, y lo que guarda no lleva ubicación ni otros datos de la foto. Si arreglas algo, córrelo otra vez.

La carpeta `datos/` no se sube a GitHub.

## Lista final

- [ ] 5 o más objetos por clase, con 5 o más fotos cada uno
- [ ] 6 lugares de "Nada", con 5 fotos cada uno
- [ ] Al menos 3 fondos por objeto, los mismos para todas las clases
- [ ] Sin caras, documentos ni direcciones
- [ ] Todo en JPG
- [ ] Una carpeta por objeto, sin las fotos del papel
- [ ] `importar_fotos.py` corre y ya no hay nada importante "PARA REVISAR"

## Fuentes

1. [Resolución 2184 de 2019, artículo 4](https://normas.cra.gov.co/gestor/docs/resolucion_minambienteds_2184_2019.htm) (texto de la norma, CRA)
2. [MinAmbiente: código de colores](https://www.minambiente.gov.co/gobierno-unifica-el-codigo-de-colores-para-la-separacion-de-residuos-en-la-fuente-a-nivel-nacional/)
3. [MinAmbiente: cartilla del código de colores (PDF)](https://www.minambiente.gov.co/wp-content/uploads/2020/12/CODIGO_COLORES_VFF.pdf)
4. [MinTIC: ABC del Reciclaje, 2025 (PDF)](https://www.mintic.gov.co/portal/715/articles-135683_Cartilla_ABC_del_Reciclaje_del_MinTIC_20250905.pdf) (guía de una entidad pública, no es norma)
5. [Apple: pasar fotos al PC](https://support.apple.com/es-lamr/120267)
6. [Apple: quitar la ubicación de las fotos](https://support.apple.com/es-lamr/guide/personal-safety/ips0d7a5df82/web)
