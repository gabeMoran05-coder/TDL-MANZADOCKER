# Fuentes, estructura y límites · Ingeniería de Datos

Corte: 1 de diciembre de 2026. Cada fuente aporta una dimensión distinta; ninguna demuestra por sí sola la demanda o rentabilidad de una transportista. La [ficha del dataset](datasheet.md) documenta DENUE y [ética de datos](../etica-datos.md) conserva términos y evidencia histórica de robots.

## ASIPONA Manzanillo · estadística portuaria

**Justificación:** series oficiales para describir el movimiento portuario mensual. **Origen:** informes estadísticos mensuales públicos de ASIPONA. **Estructura Bronce:** `anio`, `mes`, `variable`, `valor`, `publicado`, `mes_reporte`, `acumulado_reportado`, `suma_meses`, `cuadra`, `diferencia`, `archivo_origen`, `url_origen` y `fecha_captura_utc`. El valor es una cifra portuaria, no un registro de cliente. **Transformaciones:** extracción de PDF, normalización, validación de períodos y acumulados, cuarentena, imputación causal identificada y agregados. Ver [limpieza](../../src/limpieza.py) y [puerta](../../src/calidad.py).

**Límites:** revisiones de cifras y meses no publicados; sus condiciones de redistribución y uso comercial no se han acreditado como licencia abierta. Se consulta robots y se aplican pausas y reintentos documentados; un 404 de robots no prueba licencia ni autorización. La revisión histórica no garantiza el estado actual.

## Banxico SIE · tipo de cambio FIX

**Justificación:** contexto económico reproducible; no es el tipo efectivamente pagado por un cliente. **Origen:** serie SF43718 del SIE. **Estructura Bronce:** `fecha` (día), `serie` (identificador), `valor` (tipo de cambio), `valor_crudo` (respuesta original), `url_origen` y `fecha_captura_utc`. **Transformaciones:** normalización y validación, rechazo de datos inválidos y promedio mensual con días observados. El token se configura como secreto de ejecución.

**Límites:** no inventar fines de semana ni días ausentes; una consulta diaria puede no traer observaciones nuevas. La API tiene [límites de consulta](https://www.banxico.org.mx/SieAPIRest/service/v1/doc/limiteConsultas); comprobarlos y evitar reintentos agresivos. El Banco permite uso con atribución y enlace bajo sus [condiciones](https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html). No se presenta como CC0. Las comprobaciones de robots se registran por fecha en la evidencia histórica.

## INEGI DENUE · establecimientos por celda

**Justificación:** contexto territorial de autotransporte, servicios relacionados y almacenamiento. **Origen:** descarga masiva DENUE Colima, municipio 007 y SCIAN 484, 488 y 493. **Estructura publicada:** `celda`, `registro_bronce`, `sur`, `oeste`, `norte`, `este`, `lat`, `lon`, `total`, `zona_estudio`, `paso_grados`, `k_minimo`, `url_origen`, `fecha_captura_utc`, `archivo_bronce`. Los límites y coordenadas son de la celda, no de un establecimiento.

**Transformaciones:** procesar ZIP/CSV en memoria, agregar antes de persistir, suprimir celdas de menos de tres y eliminar el desglose por actividad. Bronce conserva el agregado; Plata valida y asigna zona; Oro publica CSV y GeoJSON. [Datasheet y diccionario](datasheet.md) · [Condiciones de libre uso](../../data/oro/LICENCIA_DENUE.md).

**Límites:** captura de 28/11/2026, sin actualización garantizada hoy. El caché se reutiliza hasta siete días, con pausas y reintentos; el cambio de encabezados causó fallas el 26–27/11. La revisión histórica de robots no equivale a permiso perpetuo. El agregado no publica PII directa; exclusión, agregación y supresión reducen riesgos, pero no garantizan anonimato ni eliminan el historial Git. Las celdas omitidas subrepresentan zonas dispersas. No permite inferir flota, empleos ni demanda.

## Seguridad y controles comunes

Los extractores verifican fuentes, esquema y bitácora; las reglas Pandera y cuarentena separan datos inválidos. Se conserva linaje y hashes. Los secretos reales no deben versionarse ni aparecer en pantallas o bitácoras. No se afirma que todas las fuentes o artefactos históricos estén libres de riesgos de identificación; ver [ética](../etica-datos.md) y [calidad](calidad.md).
