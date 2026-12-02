# Plan de demostración y respaldo · sesiones 54 y 55

## Recorrido principal

1. Abrir el [tablero público](https://tdl-manzadocker.streamlit.app/) y mostrar una métrica observada, su fuente y fecha; distinguir el pronóstico de un dato observado y la simulación del transportista de una medición real.
2. Mostrar el [datasheet DENUE](datasheet.md), su [CSV](../../data/oro/denue_celdas.csv), [condiciones abiertas](../../data/oro/LICENCIA_DENUE.md) y el [linaje](../../calidad/e2/linaje.json). Explicar que la salida de 29 celdas contiene 612 establecimientos y suprime 23 en 17 celdas; no mide viajes ni clientes.
3. Explicar [captura](../../extractores/run_captura.py), [limpieza](../../src/limpieza.py), [puerta de calidad](../../src/calidad.py), [proceso geoespacial](../../src/geoespacial.py) y [pipeline](../../src/e2.py). Bronce conserva capturas y metadatos sanitizados; Plata normaliza y valida; Oro publica agregados con linaje. Los rechazos se documentan en cuarentena.
4. Mostrar la [ejecución programada exitosa](https://github.com/gabeMoran05-coder/TDL-MANZADOCKER/actions/runs/46575783667) y la [comparación medida](ENTREGA.md). No confundir la corrección simulada de 429 con fallas reales en producción.

## Plan B ante falta de conexión o cuota

- Preparar antes de la presentación un clon del commit elegido, dependencias y las salidas existentes en `data/` y `calidad/`. Comprobar antes el funcionamiento del entorno. No registrar claves en el repositorio ni en la pantalla.
- Si una fuente no responde o agota la cuota, evitar reintentos agresivos y no presentar datos antiguos como recién capturados. Mantener la última captura ya disponible, indicar su fecha y su limitación.
- Desde el clon, ejecutar `python -m src.e2` y `python -m src.linaje validar` para procesar los Bronce disponibles sin red. Estos comandos escriben salidas y evidencias en ese clon: ejecutarlos en una copia para conservar la versión original.
- Si no inicia el tablero, explicar el flujo con la ficha, el CSV y la ejecución de Actions ya enlazados. Guardar anticipadamente capturas sin secretos. No inventar una consulta en vivo.

## Dominio cruzado

Cada integrante debe practicar: origen y formato de las tres fuentes; función de Bronce, Plata y Oro; validación y cuarentena; qué mide el benchmark; limitaciones de la licencia y privacidad. La práctica conjunta y la auditoría por otro equipo deben registrarse solo cuando hayan ocurrido.
