# Datasheet: establecimientos logísticos por celda en Manzanillo

## Motivación y responsables

El equipo Emilio Rodrigo Ayala Reynoso y Karol Gabriel Morán Aréchiga elaboró este agregado para describir el contexto territorial del observatorio. Fuente: INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE), Colima. Es una transformación del equipo, no un producto ni aval del INEGI.

## Acceso, versión y licencia

- Dataset: [CSV UTF-8](../../data/oro/denue_celdas.csv) y [GeoJSON EPSG:4326](../../data/oro/denue_celdas.geojson), en `main` desde la captura programada del commit `d31d145` (28/11/2026). La etiqueta final de E3 debe crearse sobre esta versión.
- SHA-256 CSV: `e551b323d049b00f47e94b66bf3d39e426db5d1516fcee80d7cce32bd1ef74a2`; GeoJSON: `5f2159b2d8ae6b420e2b356fc5544f293a15e117485eff3ffdb479f85e7672a6`.
- Fuente: [descarga DENUE Colima](https://www.inegi.org.mx/contenidos/masiva/denue/denue_06_csv.zip), SHA-256 del ZIP `f353b2575cd08d8d020b9cd02c61f04953ec9b8e381d19a531a3523b1f655189`. Captura: 2026-11-28 21:35:03 UTC; metadato del diccionario: 25/11/2026. Agregado sanitizado en Bronce: [archivo](../../data/bronce/denue/20261128T213503Z-029e71ce9907.json), SHA-256 `029e71ce99079beec99dd8aba721d85837707b88f72ad0c2f89bac4679878fbd`. La fecha del diccionario no prueba la fecha de actualización de todos los registros.
- Versiones: esta ficha describe la edición de INEGI con diccionario del 25/11/2026, capturada el 28/11. La versión anterior (captura del 19/11, diccionario del 20/05/2026, 28 celdas, CSV `6e9e5d40…`) se conserva en las etiquetas `e3` y `e3-revision-2` y en Bronce. Entre ambas, INEGI cambió los encabezados del CSV a mayúsculas; las capturas del 26 y 27/11 fallaron por eso hasta la corrección del extractor. La captura se renueva cuando el agregado tiene más de siete días; cada versión nueva cambia el hash y debe reflejarse en esta ficha.
- Condiciones abiertas del proveedor: [Términos de Libre Uso del INEGI](https://www.inegi.org.mx/inegi/terminos.html), revisados el 26/11/2026. Permiten copiar, publicar, adaptar y uso comercial con las condiciones de créditos, metadatos y señalamiento de transformaciones. Conservar atribución y metadatos, identificar la elaboración del equipo y no sugerir aval del INEGI. No se afirma que sea CC BY o CC0. [Aviso de fuente](../../data/bronce/denue/LICENCIA.md). Estos términos no licencian las otras fuentes del repositorio.

## Privacidad, condiciones y limitaciones de las fuentes

El agregado publicado no incorpora nombres, teléfonos, correos, identificadores ni coordenadas individuales de personas o establecimientos. Antes de guardar Bronce se excluye el detalle individual y se agregan las observaciones en celdas; se suprimen celdas con menos de tres establecimientos y el desglose por actividad. La salida aplica exclusión, agregación y supresión, no enmascaramiento de campos. Estas medidas reducen el riesgo, pero no garantizan anonimato; el historial Git puede conservar versiones con más detalle. El conjunto no es un padrón de clientes.

Las condiciones abiertas aplicables a este derivado se describen junto a los datos en [LICENCIA_DENUE.md](../../data/oro/LICENCIA_DENUE.md); los términos no se extienden a ASIPONA ni Banxico. Ver [estructura y limitaciones por fuente](fuentes-limitaciones.md) y [evidencia histórica de robots y fuentes](../../calidad/e2/fuentes_web.json). Las comprobaciones previas no garantizan disponibilidad ni vigencia futura.

## Composición y diccionario

29 filas, una por celda publicada; 612 establecimientos agregados de 635 seleccionados. Se suprimieron 17 celdas con 23 establecimientos por tener menos de 3. Por cuadrante de estudio: noreste 382, noroeste 151, suroeste 61, sureste 15 y fuera del área 3. No hay puntos individuales, nombres ni desglose por actividad. La unidad es la celda, no una empresa. Sin etiquetas objetivo ni datos de entrenamiento personales.

| Campo | Definición |
|---|---|
| celda | Identificador de rejilla de 0.01 grados |
| registro_bronce | Posición de la celda en el agregado Bronce, desde 1 |
| sur, oeste, norte, este | Límites de celda en grados, EPSG:4326 |
| lat, lon | Centro de celda, no ubicación de establecimiento |
| total | Número de establecimientos seleccionados, mínimo 3 |
| zona_estudio | Cuadrante asignado al centro; también puede quedar fuera |
| paso_grados, k_minimo | Resolución de 0.01° y umbral de 3 |
| url_origen, fecha_captura_utc, archivo_bronce | Procedencia, instante de ingesta UTC y ruta del agregado sanitizado |

## Recolección y procesamiento

Descarga pública del ZIP oficial; selección del municipio 007 de Colima y subsectores SCIAN 484, 488 y 493. Agregación en rejilla, supresión de celdas pequeñas y eliminación de detalle por categoría antes de persistir. La versión actual proviene de una descarga nueva del 28/11; el ZIP y el CSV completos solo existen en memoria y no se guardan. Se validan campos, duplicados, límites, tamaño y umbral; se asigna un cuadrante por intersección espacial del centro. El rectángulo de estudio no es un límite oficial. [Código](../../src/geoespacial.py), [resumen](../../calidad/e2/geoespacial.json), [linaje](../../calidad/e2/linaje.json). El historial Git contiene versiones previas con mayor detalle; la supresión actual no las revoca.

## Usos y limitaciones

Recomendado: exploración espacial agregada del contexto logístico y reproducción del mapa, atribuyendo la fuente. No recomendado: identificar establecimientos, medir flota, empleo, ingresos, demanda o accesos para camiones; usar esta captura como variable histórica anterior a su levantamiento; inferir cobertura completa de zonas poco densas. El umbral reduce riesgo de identificación sin garantizar anonimato; el directorio puede tener omisiones y desactualizaciones. La captura programada renueva el agregado cada siete días mientras opere el observatorio, sin garantía de continuidad; al actualizar, se conserva la captura anterior y sus metadatos y deben verificarse las condiciones vigentes.
