# Check-in de consolidación · sesiones 54 y 55

**Equipo:** Emilio Rodrigo Ayala Reynoso y Karol Gabriel Morán Aréchiga. **Corte:** 1 de diciembre de 2026, hora de México. **Repositorio:** https://github.com/gabeMoran05-coder/TDL-MANZADOCKER. [Tablero](https://tdl-manzadocker.streamlit.app/).

## 1. Dataset, fuentes y privacidad

El dataset para terceros es [DENUE por celda (CSV)](../../data/oro/denue_celdas.csv) y [GeoJSON](../../data/oro/denue_celdas.geojson). Tiene [datasheet](datasheet.md), [condiciones abiertas visibles](licencia-dataset-denue.md), atribución y explicación de transformaciones. La fuente mantiene los términos INEGI, no una licencia Creative Commons inventada. El agregado vigente en el commit base `7e5a8ae` presenta 29 celdas, 612 establecimientos publicados y 23 suprimidos en 17 celdas. La ficha documenta campos, SHA-256 y edición. El CSV no publica nombres ni coordenadas individuales; se usa exclusión, agregación y supresión. La agregación no garantiza anonimato y el historial puede conservar mayor detalle.

El observatorio también usa ASIPONA (estadística portuaria mensual) y Banxico (tipo de cambio FIX). [Ficha por fuente, estructura y límites](fuentes-limitaciones.md) · [Ética y términos](../etica-datos.md) · [evidencia histórica de robots](../../calidad/e2/fuentes_web.json). Los términos de cada fuente son distintos. La autorización comercial de ASIPONA sigue sin acreditarse. La declaración de E2 contiene métricas de la captura anterior; para el dataset actual prevalecen la ficha y sus hashes de 28/11.

## 2. Optimización medida

| Métrica | Antes | Después | Interpretación y evidencia |
|---|---:|---:|---|
| Normalización Banxico: mediana de 15 corridas, misma entrada real de 1,484 filas | 1.339 s | 0.385 s | −71.2 % de tiempo en el equipo medido; [JSON](../../calidad/e3/benchmark_proceso.json) y [script](../../scripts/benchmark_e3_proceso.py). No representa el pipeline completo. |
| Memoria de proceso, pico mediano | 124.8 MiB | 124.8 MiB | Sin reducción demostrada; memoria de proceso, separada de `tracemalloc`. |
| Calidad en el benchmark: rechazos reales; defectos sintéticos detectados | 0; 3/3 | 0; 3/3 | Salidas equivalentes por hash; no se demuestra reducción de errores en esa entrada. |
| H7: fallas simuladas sobre datos de Bronce | 481 filas perdidas; 2 fallas silenciosas | 0 filas perdidas; 0 fallas silenciosas | Tres casos controlados; no es una tasa operacional. [Evidencia](../../calidad/e3/benchmark_auditoria.json). |
| Captura DENUE, misma descarga real | 0 celdas | 29 celdas | La corrección acepta encabezados en mayúsculas. El agregado actual publica 612 de 635 establecimientos; [ficha E3](ENTREGA.md). |
| Decisiones incorrectas ante respuestas HTTP | 100/400 | 0/400 | Ensayo simulado, no tasa real de producción; [evidencia](../../calidad/e3/benchmark_captura.json). |

En la bitácora, DENUE falló el 26 y 27/11; hubo una captura nueva exitosa el 28/11 y usos posteriores de caché. Estas pocas observaciones no establecen una tasa de fallo estable ni un beneficio garantizado.

## 3. Pipeline y respaldo de demostración

[Acción de captura y pipeline exitosa](https://github.com/gabeMoran05-coder/TDL-MANZADOCKER/actions/runs/46575783667): el job y sus pasos de captura, limpieza y validación figuran como exitosos. La acción inició el 30/11 en horario de México (1/12 UTC). La ejecución local del 1/12 en copia aislada procesó los Bronce disponibles sin red: 29 celdas DENUE aceptadas y linaje de 576/576 registros Oro; 22 registros ASIPONA enviados a cuarentena por reglas de periodo. [Evidencia local](../../calidad/e3/checkin-s54-s55.json) · [Plan B y defensa](plan-demo.md). El resultado local no equivale a una captura nueva.

## 4. Auditoría cruzada y observaciones de clase

El equipo de José Miguel Castellanos y Leonardo Rodríguez García auditó E1; el informe se recibió el 29/11 y registra 14 hallazgos, ninguno crítico. Sus estados y evidencias se detallan en [calidad E3](calidad.md) y el [reporte recibido](auditoria/reporte-auditoria-cruzada-e1.pdf). Quedan acciones abiertas; no se afirma su cierre completo.

En la sesión del 1/12, el profesor Román observó que la interfaz era poco atractiva y sugirió aprovechar el regreso con carga. El rediseño visual se incorporó posteriormente mediante PR #11 (`a18e848`); el regreso con carga se plantea para E4 sin inventar ofertas.

La [relatoría E3](../relatoria-E3.md) registra actividades y evidencias. Commits relacionados: [dataset y optimización inicial](https://github.com/gabeMoran05-coder/TDL-MANZADOCKER/commit/9567583), [captura DENUE y medición](https://github.com/gabeMoran05-coder/TDL-MANZADOCKER/commit/105dce4) y [actualización del datasheet](https://github.com/gabeMoran05-coder/TDL-MANZADOCKER/commit/fb8d1a1).

## Pendientes antes de entregar

- Atender los hallazgos abiertos y documentar su cierre.
- Compartir el enlace del commit de este check-in una vez publicado; las versiones históricas de las etiquetas no se sobrescriben.
- Confirmar el enlace o acceso de Classroom y que ambos integrantes dominen la demostración. No se registró la participación presencial ni se envió ninguna entrega.
