# Calidad, modelos de proceso y Sello TDL · E3

## Auditoría cruzada

**Informe recibido:** [reporte de auditoría cruzada](auditoria/reporte-auditoria-cruzada-e1.pdf) (SHA-256 `b88772a4…2eb8ba`).
- **Auditores:** José Miguel Castellanos y Leonardo Rodríguez García.
- **Fecha y alcance:** realizado el 29/11/2026 sobre la etiqueta `e1` (`61b4524`), con ISO/IEC 25010, ISO/IEC 25012 e ISO 9001.
- **Resultado:** 14 hallazgos (**0 críticos**, 10 mayores, 4 menores).
- **Conformidades verificadas por los auditores:** 0 secretos expuestos, 54/54 pruebas y 97 % de cobertura en `src/`, integridad de Bronce y ausencia de fuga temporal.

El informe llegó el 29/11, después del plazo de E2 (19–23/11). Por eso los cierres se registran un día antes de la entrega E3. Los cambios de esta sección están en la rama `emilio/e3-auditoria`.

**Estados posibles:**
- **Cerrado:** se corrigió y hay evidencia.
- **Parcial:** parte corregida; lo pendiente tiene responsable.
- **Aceptado:** no se cambia, con justificación técnica.
- **Abierto:** sin corregir, con responsable y plan.

Seguimiento posterior al corte E3: [actualización de H2 del 3/12](../E4/pendientes-gabriel.md). Las cifras históricas que siguen corresponden al corte previo.

| ID | Sev. | Acción | Evidencia | Estado |
|---|---|---|---|---|
| H1 | Mayor | Desde E2, todo cambio entra por PR con CI en verde antes de unirse; #7 y #8 se unieron con autorización de Gabriel, que no es el autor. Sigue faltando la protección de rama, que solo el dueño puede activar (aprobación de otra persona + CI obligatorio). | PR #7 y #8 con CI `validar` en verde; API de GitHub: `main` con `protected: false` al 29/11 | **Abierto.** Responsable: Gabriel (dueño del repositorio), antes de E4 |
| H2 | Mayor | Gabriel agregó registros en E2: 10 entradas de tiempo (8–17/11) y 7 defectos (17/11). Al corte del 29/11 aún no tenía registros de E3, y ninguna entrada tiene inicio, fin e interrupciones completos. No se estiman tiempos que no se midieron. | [tiempo-gabriel](../../calidad/tiempo-gabriel.csv) · [defectos-gabriel](../../calidad/defectos-gabriel.csv) (`f73862d`) | **Parcial.** Responsable: Gabriel |
| H3 | Mayor | Se agregó [ética de datos](../etica-datos.md) el 17/11 (`19f1f87`), con términos por fuente. Siguen pendientes dos cosas: el archivo `LICENSE` del código (decisión legal del equipo, no del agente) y la confirmación del consentimiento del entrevistado principal. | `docs/etica-datos.md`; [propuesta §2](../E0/propuesta.md#2-entrevista-con-el-sector) | **Parcial.** `LICENSE`: equipo. Consentimiento: Gabriel |
| H4 | Mayor | `fiabilidad.json` se regenera en cada captura (último: `31832af`, 29/11, 21 ejecuciones programadas) y el tablero lo lee. `respaldo_prueba.json` y `validacion_local.json` son instantáneas fechadas de E1 (10–12/11) y no se reescriben. El respaldo se verifica en cada captura (artefacto de 90 días) y ahora su falla pone la captura en rojo (H8). | `calidad/e1/fiabilidad.json`; paso «Respaldar Bronce» de `captura.yml` | **Cerrado** |
| H5 | Mayor | **Linaje:** manifiesto persistente Oro → Plata → Bronce con SHA-256, que valida el CI y cada captura (`src/linaje.py`, `19f1f87`). **`ejecucion_id`:** es una huella de entradas, código y versiones, así que dos corridas con la misma huella producen los mismos rechazos y el `.jsonl` se reescribe con el mismo contenido. La hora de cada corrida queda en `bitacora_pipeline.csv`. | [linaje.json](../../calidad/e2/linaje.json); `python -m src.linaje validar` → `ok` | **Cerrado** (linaje) · **Aceptado** (id por diseño) |
| H6 | Mayor | **Ruff** corre en CI sobre todo el repositorio (`ruff check .`); antes excluía extractores y scripts. **Pruebas:** extractores (`test_extractor_base.py`, `test_denue_agregado.py`) y tablero con AppTest (`test_tablero.py`). **Tablero:** `main()` ya no se ejecuta al importarlo. Falta medir en la puerta de CI la cobertura de `extractores/` y `tablero/`. | `.github/workflows/ci.yml`; `tablero/app.py` | **Parcial.** Cobertura de extractores y tablero: Emilio, E4 |
| H7 | Mayor | **Reintentos:** ante Timeout o ConnectionError desde el 19/11 (`a53e893`, con prueba). **Escritura atómica** con `os.replace` en ASIPONA y Banxico. **Sin pérdidas silenciosas:** la tabla no se reemplaza por una con menos filas, un PDF sin líneas esperadas es error y una respuesta de Banxico sin series ya no se registra como «ok» (3 pruebas nuevas). **Aceptado:** un error al leer robots.txt bloquea la descarga en esa corrida (RFC 9309, decisión ética), y la ventana de Banxico de 10 días no recupera caídas más largas (recaptura manual). | `extractores/base.py` (`escribir_csv_atomico`); `tests/test_extractor_base.py`; medición antes y después: 481 → 0 filas perdidas y 2 → 0 fallas silenciosas ([benchmark_auditoria.json](../../calidad/e3/benchmark_auditoria.json)) | **Cerrado** · ventana de 10 días **aceptada** |
| H8 | Mayor | **Fallos visibles:** si fallan fiabilidad o respaldo, la captura queda en rojo; esos pasos se ejecutaron bien en la corrida del 29/11, así que no se esperan falsos rojos. **Acciones** fijadas por SHA de commit. **gitleaks:** se verifica con el SHA-256 publicado en sus checksums (`551f6fc8…70eb`). **pip-audit:** ya revisa `tablero/requirements.txt` porque `requirements.txt` lo incluye con `-r` (streamlit, altair y pydeck aparecen en [auditoria_dependencias.json](../../calidad/e2/auditoria_dependencias.json)). | `.github/workflows/captura.yml`, `.github/workflows/ci.yml` | **Cerrado** |
| H9 | Mayor | Sin cambios en E3. Contratos que ya existen: pronóstico (`li_95 <= valor <= ls_95`) en `tests/test_pronostico.py` y DENUE en `extractores/denue.py`. **Plan para E4:** esquemas Pandera para `banxico_mensual`, `terminales_mes` y `pronostico_teu`, dominio `isin` en `esquema_oro`, y manejo de errores en el `finally` de `limpieza.py`, en `respaldo.verificar` y en `fiabilidad --corte`. | Hallazgo y plan en esta tabla | **Abierto.** Responsable: Emilio, E4 |
| H10 | Mayor | Se sincronizaron los documentos y se conserva el texto histórico con una nota fechada: estados de RF-11, RF-12 (con el matiz de que SES gana solo por MAPE) y RNF-10; cifras de seguridad al 12/11; entrevista vigente en E0. Se retiró `pipeline/`, que estaba vacío, del árbol y del README. | `docs/E1/requerimientos.md`, `docs/E1/seguridad.md`, `docs/E0/ENTREGA.md`, `README.md` | **Cerrado** |
| H11 | Menor | La salida del notebook ya no muestra la ruta local de Windows y el código imprime rutas relativas. El historial de Git no se reescribe, por regla del equipo de no eliminar historia. | `laboratorio/E1_pronostico.ipynb`; `tests/test_pronostico.py` en verde | **Cerrado** (historial: **aceptado**) |
| H12 | Menor | Se quitaron `beautifulsoup4` y `duckdb`, que no se importan en ningún módulo, y se declararon `numpy` y `Pillow`. Falta un archivo de bloqueo con versiones exactas. | `requirements.txt` | **Parcial.** Archivo de bloqueo: E4 |
| H13 | Menor | **Aceptado:** no se normalizan los fines de línea de `data/bronce/**`, porque cambiaría los SHA-256 que verifican el linaje y el respaldo (Bronce es inmutable). **Plan E4:** unificar utilidades (`sha256`, escritura CSV) y constantes en un módulo compartido. | `src/linaje.py` (verificación por SHA-256) | **Aceptado** (fines de línea) · **Abierto** (duplicación, E4) |
| H14 | Menor | **Token de Banxico:** sigue pendiente la rotación (hallazgo interno S5), a cargo de Emilio; se registrará la fecha sin publicar el valor. **E501:** hay 129 líneas de más de 100 caracteres; se activará junto con `ruff format` en E4 para no mezclar un reformateo masivo con la entrega. | `docs/E1/seguridad.md` (S5); `ruff check --select E501 .` → 129 | **Abierto** |

**Resumen:** de los 14 hallazgos, 0 son críticos.
- **Cerrados:** H4, H5, H7, H8, H10 y H11.
- **Parciales:** H2, H3, H6 y H12.
- **Abiertos con responsable y plan:** H1, H9, H13 (duplicación) y H14.

La rúbrica exige cero críticos abiertos; los mayores abiertos se declaran sin darlos por cerrados.

## Autoevaluación de proceso

Comparación orientativa sobre evidencia disponible, no evaluación acreditada. En MoProSoft se aprecian prácticas iniciales de operación (código, pruebas, captura y cuarentena), gerencia (plan SQA, riesgos, bitácoras parciales) y dirección (objetivos y propuesta), pero faltan seguimiento completo, auditoría externa y mediciones personales completas. Para CMMI existen prácticas de planeación, gestión de configuración, aseguramiento de calidad y medición en un proyecto; revisiones previas no fueron consistentes y las métricas no cubren todo el proceso. El perfil es **parcial y reactivo**, compatible con algunas prácticas de gestión a nivel de proyecto, pero sin evidencia suficiente para asignar formalmente capacidad o madurez de nivel 2. Ningún nivel está certificado. Prioridades: protección de rama y revisión previa; registrar estimaciones y tiempos; auditoría cruzada; control de versiones y reproducibilidad independiente.

| Enfoque | Alcance | Aplicación y brecha aquí |
|---|---|---|
| ISO 9001 | Sistema de gestión de calidad de la organización | SQA y riesgos existen; faltan evaluación integral, seguimiento y auditoría del sistema. |
| MoProSoft NMX-I-059 | Procesos de desarrollo y mantenimiento de software | Hay procesos de operación y gestión; falta evaluación formal de capacidad. |
| SPICE / ISO/IEC 33000 | Marco para evaluación de procesos y capacidad | Se requieren modelo de evaluación, evidencias y evaluación sistemática; no se ha aplicado formalmente. |
| CMMI | Mejora de desempeño mediante áreas de práctica y niveles | Hay prácticas parciales; no hay appraisal de madurez. |
| PSP/TSP | Medición y mejora personal y del equipo | Hay registros individuales; falta estimación, duración y cobertura completa. |

Referencias: [NYCE MoProSoft](https://nyce.org.mx/inspeccion-de-software-moprosoft-nmx-i-059-02-nyce-2016/), [CMMI niveles](https://prod.cmmiinstitute.com/learning/appraisals/levels), [ISO/IEC 33002](https://www.iso.org/standard/54177.html), [ISO 9001](https://www.iso.org/standard/62085.html). No se afirma conformidad con normas ni certificación.

## Retrospectiva PSP

Los [registros de tiempo de Emilio](../../calidad/tiempo-emilio.csv) contienen 32 entradas completas y 509 minutos netos: planeación 40, diseño 4, código 175, documentación 58 y revisión 232 (corte 29/11, 22:45). Los [de Gabriel](../../calidad/tiempo-gabriel.csv) contienen 10 entradas, sin ninguna con inicio, fin **e interrupciones** completos; la entrevista indica 15 minutos aproximados, pero no confirma interrupciones. No se calcula total personal comparable. No existen estimaciones previas en estos archivos, así que no puede calcularse exactitud de estimación.

En [defectos de Emilio](../../calidad/defectos-emilio.csv), hay 10 registrados: 7 se introdujeron en código y 3 en diseño; 7 se eliminaron en revisión y 3 en pruebas. Siete tienen tiempos que suman 29 minutos; los defectos 8, 9 y 10 no tienen duración medida. En [Gabriel](../../calidad/defectos-gabriel.csv), 4 se introdujeron en código, 2 en integración y 1 en selección de fuente; se eliminaron 4 en pruebas, 2 en revisión y 1 en validación de fuente; no hay minutos de corrección medidos. Son defectos registrados, no denominadores completos: no puede calcularse rendimiento de revisión ni tasa de escape.

Por fecha, Emilio registró 2 defectos el 8/11, 2 el 12/11, 4 entre el 19 y 22/11 y 2 en E3 (26 y 27/11: robots 429 y encabezados DENUE); Gabriel registró 7 el 17/11. Los registros no incluyen estimaciones ni una clasificación uniforme E0–E3 y en E3 solo hay dos sesiones de Emilio (27/11, 86 min en total, sin estimación previa): no se infiere una tendencia de rendimiento ni se convierte tiempo del agente en tiempo humano. Completar estimaciones previas, interrupciones, fase/etapa y defectos detectados por fase antes de comparar.

## Tendencia aplicada: observabilidad de datos

La observabilidad de datos vigila actualización, volumen, esquema y calidad durante todo el ciclo de vida. Aquí existen bitácoras por fuente, contratos Pandera, cuarentena con motivo, hashes y linaje; el caso DENUE ilustra privacidad antes de persistir. La brecha es que éxito técnico no equivale a captura puntual: medir días previstos sin ejecución, retraso y completitud por fuente, alertar y asignar dueño de respuesta. Mantener umbrales y resultados por fecha, sin sustituir la revisión del dato por un estado verde. El [plan SQA](../E1/plan-sqa.md) documenta umbrales y controles; aún no acredita un servicio de alertas independiente.

## Evaluación del Sello TDL

Corte de evidencia de captura: 24/11/2026 23:24 UTC. Ventana de 14 días completos UTC, 11–24/11: 13 días con al menos una ejecución programada exitosa de 14 (92.86 %); el 23 no registra inicio. El cron se retrasó hasta el 24 y hubo dos ejecuciones ese día. La métrica E1 de MTBF/MTTR registra 100 % observado para ejecuciones sin fallo, pero no mide ausencia de ejecución ni sustituye cumplimiento de calendario. Se muestra ambos por la ambigüedad del umbral de disponibilidad; bajo cumplimiento diario no alcanza 95 %.

| Criterio | Umbral | Evidencia y estado |
|---|---|---|
| Disponibilidad captura, últimos 14 días | ≥95 % | **No cumple.** Corte 24/11: 13/14 días (92.86 %). Corte 28/11 (15–28/11): 11/14 días (78.57 %), sin éxito el 23, 26 y 27. [Bitácora](../../calidad/bitacora_captura.csv) · [indicadores 28/11](../../calidad/e3/indicadores_2026-11-28.json). |
| Completitud Oro | ≥95 % | **Cumple.** 100 % de celdas no nulas en mensual integrado (2,100/2,100), terminales (4,480/4,480) y DENUE (420/420 al 24/11; 435/435 con la captura del 28/11). Medición parcial de tres CSV, no certifica todos los productos Oro ni pertinencia de campos. |
| Cobertura automática | ≥60 % | **Cumple.** 94.78 % de `src` con 97 pruebas aprobadas en `emilio/e3` el 27/11 (`pytest --cov=src`); [informe del 25/11](../../calidad/e3/cobertura.json). Al 29/11, en `emilio/e3-auditoria`: 94.47 % con 112 pruebas. No cubre todo el tablero ni los extractores. |
| Secretos expuestos | 0 | **Cumple.** gitleaks 8.30.1 el 27/11 sobre todo el historial (`--all`, 57 commits sin fusiones): 0 hallazgos. En la carpeta local solo aparece `.env`, ignorado por Git y nunca versionado. [Evidencia sin valores](../../calidad/e3/secretos.json). |
| Hallazgos críticos de auditoría abiertos | 0 | **Cumple.** El informe cruzado del 29/11 reporta 0 críticos (10 mayores y 4 menores, con su acción y estado en [Auditoría cruzada](#auditoría-cruzada)). |
| Reproducibilidad | Tercero clona y obtiene mismos resultados | **Parcial.** Emilio, que no escribió los scripts E3, los ejecutó en una copia limpia de `e3-revision-2` con entorno nuevo: `pca.json`, `pca_puntos.csv` e `indicadores.json` salieron con SHA-256 idéntico y pasaron 96 pruebas ([detalle](../../calidad/e3/reproduccion_emilio.json)). Es del mismo equipo y en su propio equipo de cómputo; falta un tercero externo. |

**Actualización del 27/11 (disponibilidad).** Las capturas programadas del 26 y 27/11 fallaron en DENUE: INEGI cambió los encabezados del CSV a mayúsculas y el extractor descartaba todas las filas («DENUE no devolvió celdas publicables»). ASIPONA y Banxico sí se capturaron. Con el mismo criterio de calendario, la ventana 14–27/11 da 11/14 días (78.57 %; sin éxito el 23, 26 y 27). La corrección se unió a `main` el 28/11 (PR #7) y la captura programada de ese día salió bien en las tres fuentes (DENUE con 29 celdas). Cualquier ventana de 14 días que cierre antes de la entrega incluye el 23, 26 y 27: el umbral de 95 % no puede alcanzarse para E3.

[Cálculo reproducible](../../scripts/indicadores_e3.py) y [resultados](../../calidad/e3/indicadores.json). Ejecutar `python -m scripts.indicadores_e3` para el corte del 24/11, o `python -m scripts.indicadores_e3 --fin 2026-11-28` para otra ventana, que se guarda en un archivo aparte. La disponibilidad del corte original se reproduce; la completitud lee el Oro vigente, así que cambia cuando una captura nueva actualiza DENUE.

No se solicita ni declara obtenido el sello mientras falten los criterios y evidencias. El formulario oficial de entrega no fue proporcionado.
