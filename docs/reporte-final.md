# Reporte técnico final · Trusted Data Lab

**Observatorio del Puerto de Manzanillo (TDL-MANZADOCKER).**
- **Equipo:** Emilio Rodrigo Ayala Reynoso (Data Engineer) y Karol Gabriel Morán Aréchiga (Data Statistician).
- **Corte de datos:** captura del 3 de diciembre de 2026. Las cifras del puerto llegan hasta octubre de 2026.
- **Tablero público:** https://tdl-manzadocker.streamlit.app/
- **Ficha de entrega:** [docs/E4/ENTREGA.md](E4/ENTREGA.md)

**Pregunta central:** ¿cuántos contenedores (TEU) moverá el Puerto de Manzanillo el próximo mes y cómo se compone esa actividad? La respuesta está pensada para empresas de autotransporte que planean su flota.

**Autoría:**
- **Gabriel:** la sección de análisis estadístico.
- **Emilio:** las secciones de ingeniería, calidad, reproducción y operación.

**Contenido del PDF:**
- **Parte I:** este reporte técnico.
- **Parte II:** la [relatoría final](relatoria-final.md), con la reflexión de cada integrante.
- **Parte III:** el [modelo de negocio y sostenibilidad](E4/modelo-negocio.md).

## Arquitectura

El observatorio sigue una arquitectura *medallion* de tres capas, con una cuarentena para los registros rechazados:

```
GitHub Actions (diario)                     src/ (sin red)
extractores/ ──► data/bronce/ ──► puerta de calidad (Pandera) ──► data/plata/ ──► data/oro/ ──► tablero/ (Streamlit)
  robots.txt,      crudo, inmutable,      │                                         │
  pausas,          SHA-256 + bitácora     └──► data/cuarentena/ (fila + motivo)     └──► calidad/e2/linaje.json
  reintentos                                                                              (Oro → Bronce)
```

| Capa | Qué contiene | Quién la escribe |
|---|---|---|
| **Captura** | Un extractor por fuente ([extractores/](../extractores/)). Heredan un extractor ético ([base.py](../extractores/base.py)) que consulta `robots.txt`, espera entre peticiones, reintenta ante cortes de red y escribe de forma atómica. Una tabla nunca se reemplaza por otra con menos filas. | [captura.yml](../.github/workflows/captura.yml), todos los días a las 08:00 de Colima |
| **Bronce** | El dato tal como llegó: PDF de ASIPONA, CSV de Banxico y el agregado DENUE. No se modifica nunca; cada archivo tiene su SHA-256. | Extractores |
| **Plata** | Datos tipados y validados. Incluye las imputaciones marcadas como tales y los atípicos señalados, no eliminados. | [src/limpieza.py](../src/limpieza.py) y [src/e2.py](../src/e2.py) |
| **Oro** | Productos para análisis y tablero: serie mensual integrada, terminales, pronóstico, métricas y celdas DENUE (8 archivos). | Mismo pipeline, más el notebook de pronóstico |
| **Cuarentena** | Las filas rechazadas, con su contenido original y el motivo. | Puerta de calidad ([src/calidad.py](../src/calidad.py)) |
| **Linaje** | Manifiesto que liga cada registro Oro con sus registros Bronce, la URL y la fecha real de ingesta. Lo validan el CI y cada captura. | [src/linaje.py](../src/linaje.py) |
| **Presentación** | El tablero Streamlit en la nube lee Oro. PortIQ es un prototipo local (Next.js + Django) para el comparador de recorridos y cotizaciones; no está desplegado. | [tablero/](../tablero/), [frontend/](../frontend/), [backend/](../backend/) |

**Automatización.** Hay dos flujos de GitHub Actions:
- **Captura diaria** ([captura.yml](../.github/workflows/captura.yml)): extrae las tres fuentes, regenera Plata y Oro, valida el linaje, recalcula la fiabilidad y respalda Bronce. Guarda los cambios con un commit del bot. Si falla cualquier paso, la ejecución queda en rojo.
- **Integración continua** ([ci.yml](../.github/workflows/ci.yml)), en cada push y PR:
  - `gitleaks` sobre todo el historial;
  - `pip-audit` de dependencias;
  - `ruff`;
  - pruebas con cobertura;
  - regeneración de Plata y Oro desde Bronce.

Las acciones de terceros están fijadas por SHA de commit.

**Decisiones de diseño.**
1. **El pipeline no usa red.** Todo Plata y Oro se reconstruye desde Bronce, así que cualquiera puede verificar los resultados sin tokens.
2. **Separar captura y transformación.** Si una fuente cambia su formato, falla la captura y no se corrompe Oro.
3. **Minimizar antes de guardar.** DENUE se agrega por celda en memoria y nunca se persisten establecimientos individuales.

## Fuentes y limitaciones

| Fuente | Qué aporta | Acceso y condiciones | Limitaciones principales |
|---|---|---|---|
| **ASIPONA Manzanillo**, Estadística Mensual (EM) | TEU mensuales por terminal y por tráfico; toneladas; arribos de buques. 70 meses, de enero de 2021 a octubre de 2026 | PDF públicos en el sitio del puerto. No hay licencia abierta acreditada para redistribuirlos | El tráfico por terminal solo aparece como acumulado anual. Las cifras pueden revisarse y hay meses aún no publicados |
| **Banxico SIE**, serie SF43718 (tipo de cambio FIX) | Pesos por dólar, diario desde 2021 | API con token gratuito (secreto `BANXICO_TOKEN`). Uso con atribución, según las condiciones del Banco | Es contexto económico; no es el tipo de cambio que paga un cliente. No hay dato en fines de semana ni días festivos |
| **INEGI DENUE**, Colima, municipio 007, SCIAN 484, 488 y 493 | Establecimientos de autotransporte, servicios relacionados y almacenamiento, agregados en celdas de ~1 km | Descarga masiva con términos de libre uso del INEGI ([licencia](E3/licencia-dataset-denue.md)) | Celdas con menos de 3 establecimientos suprimidas. No permite inferir flota, empleo ni demanda |

El detalle de estructura, transformaciones y límites por fuente está en [fuentes y limitaciones](E3/fuentes-limitaciones.md). La ficha del dataset publicado es el [datasheet DENUE](E3/datasheet.md) y la ética de datos está en [etica-datos.md](etica-datos.md).

**Fuentes descartadas:**
- **Open-Meteo:** su `robots.txt` prohíbe el acceso automatizado.
- **OpenStreetMap/Overpass:** bloqueo en la instancia principal y la alternativa no respondía.
- **SEMAR en datos.gob.mx:** solo cubre desde diciembre de 2025 y responde 403 a clientes automatizados.

**Riesgo abierto:** el repositorio público contiene los PDF de ASIPONA y los términos de gob.mx limitan la redistribución. Está registrado como riesgo 1 de la [propuesta E0](E0/propuesta.md). La decisión legal es del equipo.

## Limpieza y transformaciones

Las decisiones completas, con su justificación, están en [limpieza E1](E1/limpieza.md). En resumen:

| Problema | Decisión | Resultado medido |
|---|---|---|
| Meses todavía no publicados (campos vacíos) | Cuarentena con motivo `periodo_no_publicado`; no se extrapolan | 22 de 648 registros de ASIPONA en cuarentena; 626 aceptados |
| Ceros falsos de las cuatro terminales en noviembre y diciembre de 2021 | Mediana de hasta 3 meses **anteriores** de la misma terminal, marcada `imputado`. `teu_total` nunca se imputa | 8 valores imputados e identificados |
| Valores no numéricos, negativos o fuera de contrato | Cuarentena; nunca se imputan para ocultar un error | Contratos Pandera en [src/calidad.py](../src/calidad.py) |
| Atípicos | Se marcan por IQR y por puntaje robusto (MAD); no se eliminan ni se recortan | 10 registros ASIPONA marcados por IQR |
| Fines de semana sin FIX | No se inventan días; el promedio mensual usa solo días observados y guarda cuántos fueron | 1,489 registros Banxico aceptados, 0 rechazados |
| Escalas | Min-Max y Z-Score ajustados **solo** con el entrenamiento (hasta abril de 2026) | Sin fuga de información hacia los 6 meses de prueba |
| Encabezados DENUE en mayúsculas (cambio de INEGI, 26/11) | El extractor acepta ambas formas; hay una prueba que lo comprueba | De 0 a 29 celdas con la descarga real |
| Tráfico por terminal | Se extrae de los PDF ya guardados como acumulado anual (28 observaciones terminal-año) | [terminal_trafico_anual.csv](../data/plata/terminal_trafico_anual.csv) |

**Balance verificable:** en cada fuente, entrada = aceptados + rechazados. Cada corrida guarda hashes de entrada y de código, versiones y conteos en [calidad/e1/resumen.json](../calidad/e1/resumen.json).

## Análisis estadístico

### Pronóstico mensual

Se compararon SES, Holt, Holt-Winters y SARIMA con 64 meses de entrenamiento y seis meses de prueba (mayo a octubre de 2026). La regla elegida previamente prioriza MAPE: SES obtuvo 6.4824 %, frente a 6.5107 % de Holt-Winters; este último obtuvo el menor MAE y SARIMA el menor RMSE. Una prueba de seis meses no demuestra superioridad futura. La tabla completa y el notebook están en [pronóstico E1](E1/pronostico.md).

SES reentrenado con 70 meses dio para noviembre de 2026 344,909 TEU y un intervalo nominal individual del 95 % de 307,550 a 382,269. Es un intervalo condicional al modelo, no una garantía ni demanda de una transportista. Ljung-Box para residuos dio p=0.08368, 0.37389 y 0.31651 en rezagos 6, 12 y 24. No rechazar no demuestra independencia; tampoco se acreditó cobertura futura del intervalo. Los valores, diagnósticos y cortes se conservan en [métricas](../data/oro/pronostico_metricas.json).

### Experimento factorial

El factorial 2³ con aleatorización y réplicas figura como pendiente en [E2](E2/ENTREGA.md). No hay resultados disponibles para estimar interacciones, ANOVA o una combinación ganadora. Los ensayos de H7 y el simulador financiero no lo sustituyen.

### Resumen multivariado y PCA

El análisis usa 34 meses completos, enero de 2024 a octubre de 2026, para TEU total, toneladas contenerizadas, buques contenerizados, importación y exportación. Se excluyeron imputaciones y se estandarizaron las variables. El vector de medias en ese orden es aproximadamente (332392.91; 1908002.97; 95.97; 143169.85; 140124.68). La matriz de covarianzas en unidades originales y su orden están en [resumen reproducible](../calidad/e3/resumen_multivariado_e4.json); mezclar sus unidades exige cautela.

Los valores propios de la matriz de correlación son 3.4243, 0.8741, 0.3746, 0.2986 y 0.0284. PC1 explica 68.49 % y PC2 17.48 %: juntos 85.97 %. Los vectores propios aproximados en el orden anterior son PC1=(0.5198, 0.4151, 0.4573, 0.4068, 0.4277) y PC2=(0.1655, -0.4907, 0.1970, -0.5701, 0.6067). PC1 resume actividad conjunta; PC2 contrapone principalmente exportación e importación. El signo de un vector propio es arbitrario. [Cargas y diagnósticos](../calidad/e3/pca.json) y [código](../scripts/analisis_e3.py).

La distancia de Mahalanobis compara cada vector con la media teniendo en cuenta la covarianza. La mayor distancia cuadrada fue 10.0091 en junio de 2025, usando la convención de Mardia con divisor n; no acredita por sí sola un error o una causa. Reproducir media, matriz, vectores y distancia con `python -m scripts.resumen_multivariado_e4`. Mardia dio p=0.9922 para asimetría y p=0.0621 para curtosis: no rechazar normalidad multivariada no la demuestra. Meses consecutivos pueden ser dependientes; el PCA es descriptivo.

### MANOVA

Se analizaron 28 registros terminal-año de CONTECON, OCUPA, SSA y TIMSA, para 2020–2026, con tres respuestas transformadas y año como bloque. Lambda de Wilks=0.001131, F=66.205 y p≈7.29×10⁻²¹; traza de Pillai=1.9180 y p≈2.87×10⁻⁹. La prueba de permutación dentro de año produjo p=0.0001 con 9,999 permutaciones. Son diferencias descriptivas de perfiles, no evidencia de causalidad.

En residuos, Mardia no rechazó asimetría ni curtosis (p=0.243 y 0.968); Box M dio p=0.223. No rechazar no garantiza los supuestos: solo hay siete observaciones por grupo, las mismas terminales se repiten y persiste correlación serial; los valores p pueden ser optimistas. 2026 es un periodo parcial y no equivale a un año completo. Véase [evidencia y supuestos](../calidad/e3/manova.json).

## Sistema de calidad y auditoría

### Controles automáticos

| Control | Dónde | Qué impide |
|---|---|---|
| Contratos Pandera y cuarentena | [src/calidad.py](../src/calidad.py) | Que un dato inválido llegue a Plata u Oro o se borre en silencio |
| Linaje Oro → Bronce con SHA-256 | [src/linaje.py](../src/linaje.py), validado en el CI y en cada captura | Un registro Oro sin origen o un Bronce modificado |
| Escritura atómica y "nunca menos filas" | [extractores/base.py](../extractores/base.py) | Tablas truncadas o capturas vacías registradas como éxito |
| Fiabilidad y respaldo verificados | [src/fiabilidad.py](../src/fiabilidad.py), [src/respaldo.py](../src/respaldo.py) | Perder Bronce sin enterarse; la captura queda en rojo si fallan |
| `gitleaks`, `pip-audit` y `ruff` en cada push | [ci.yml](../.github/workflows/ci.yml) | Secretos expuestos, dependencias vulnerables y errores de código |
| Pruebas automáticas | [tests/](../tests/) | Regresiones en la puerta, el pipeline, los extractores y el tablero |

### Umbrales de E4

| Criterio | Umbral | Resultado | Evidencia |
|---|---|---|---|
| Completitud de la capa Oro (ISO/IEC 25012) | ≥95 % | **Cumple:** 100 % de celdas no nulas en la serie integrada (2,100/2,100), terminales (4,480/4,480) y DENUE (435/435) | [indicadores al 2/12](../calidad/e3/indicadores_2026-12-02.json) |
| Cobertura de pruebas automáticas | ≥60 % | **Cumple:** 93.22 % de `src/` con 132 pruebas aprobadas (3/12, clon limpio). No cubre todo el tablero ni los extractores (hallazgo H6). | [Reproducción E4](../calidad/e4/reproduccion_e4.json) |
| Secretos expuestos | 0 | **Cumple:** `gitleaks` sobre todo el historial en cada CI; la última ejecución de `main` pasó | [CI de main](https://github.com/gabeMoran05-coder/TDL-MANZADOCKER/actions/runs/47188955745) · [evidencia E3](../calidad/e3/secretos.json) |
| Hallazgos críticos de auditoría abiertos | 0 | **Cumple:** la auditoría cruzada reportó 0 críticos | [Cierre de auditoría](E3/calidad.md#auditoría-cruzada) |
| Reproducibilidad | Un tercero clona y obtiene lo mismo | **Parcial:** un integrante clonó el repositorio en un entorno nuevo y obtuvo idénticos los productos Oro y los resultados del PCA, la MANOVA y el resumen multivariado. Falta que lo haga alguien fuera del equipo | [Reproducción E4](../calidad/e4/reproduccion_e4.json) |

**Disponibilidad de la captura** (criterio del Sello TDL, no de E4): en la ventana del 19/11 al 2/12 hubo 10 de 14 días con captura programada exitosa (71.43 %). Faltan el 23/11 (GitHub no inició la ejecución), el 26 y el 27/11 (cambio de formato de DENUE) y el 30/11 (no hubo ejecución programada ese día UTC). Desde el 28/11 todas las capturas que se ejecutaron terminaron bien en las tres fuentes. **El Sello TDL no se declara obtenido.**

### Auditoría cruzada

José Miguel Castellanos y Leonardo Rodríguez García auditaron la etiqueta `e1` el 29/11/2026 con ISO/IEC 25010, ISO/IEC 25012 e ISO 9001 ([informe](E3/auditoria/reporte-auditoria-cruzada-e1.pdf)). Encontraron **14 hallazgos: 0 críticos, 10 mayores y 4 menores**.

Estado al 3/12 (el detalle está en [calidad E3](E3/calidad.md#auditoría-cruzada)):
- **Cerrados (6):** H4, H5, H7, H8, H10 y H11. Destaca **H7**, la recomendación que se aplicó y midió: en 3 fallas simuladas sobre Bronce real, las filas perdidas bajaron de 481 a 0 y las fallas registradas como éxito de 2 a 0 ([medición](E3/ENTREGA.md#recomendación-de-la-auditoría-aplicada-y-medida)).
- **Parciales (4):** H2 (registros PSP de Gabriel), H3 (archivo `LICENSE` y consentimiento), H6 (cobertura de extractores y tablero) y H12 (archivo de bloqueo de versiones).
- **Abiertos con responsable (4):**
  - H1, protección de la rama `main` (Gabriel; la API de GitHub seguía reportando `protected: false` el 3/12);
  - H9, más contratos Pandera (Emilio);
  - H13, utilidades duplicadas (Emilio);
  - H14, rotar el token de Banxico (Emilio).

Ningún hallazgo abierto es crítico. También auditamos al otro equipo (14 hallazgos, 0 críticos).

### Modelos de proceso y PSP

La autoevaluación contra MoProSoft, CMMI, SPICE e ISO 9001 está en [calidad E3](E3/calidad.md#autoevaluación-de-proceso). Concluye que el perfil es **parcial y reactivo**: hay prácticas de gestión a nivel proyecto, pero no evidencia suficiente para asignar un nivel 2. Ningún nivel está certificado.

Registros PSP:
- **Emilio:** [tiempo](../calidad/tiempo-emilio.csv) y [defectos](../calidad/defectos-emilio.csv).
- **Gabriel:** [tiempo](../calidad/tiempo-gabriel.csv) y [defectos](../calidad/defectos-gabriel.csv). Sus entradas de E3 y E4 se reconstruyeron a partir de commits ([nota](E4/pendientes-gabriel.md)).

No hay estimaciones previas, así que no puede medirse la exactitud de estimación.

## Reproducción y operación

### Reproducir los resultados

Requisitos: Git y Python 3.12 o posterior. No hace falta ningún token para reproducir; solo para capturar datos nuevos.

```bash
git clone https://github.com/gabeMoran05-coder/TDL-MANZADOCKER.git
cd TDL-MANZADOCKER
git checkout e4                      # la versión entregada
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

python -m pytest -q --cov=src        # pruebas y cobertura
python -m src.e2                     # Bronce -> Plata -> Oro, sin red
python -m src.linaje validar         # linaje Oro -> Bronce
python -m scripts.analisis_e3        # PCA
python -m scripts.manova_e3          # MANOVA
python -m scripts.resumen_multivariado_e4  # medias, covarianzas, Mahalanobis
git status                           # ¿cambió algún resultado versionado?
streamlit run tablero/app.py         # tablero local
```

Si `git status` no muestra cambios en `data/oro/` ni en `calidad/e3/`, los resultados coinciden con los versionados. Las pruebas regeneran algunos archivos de evidencia con fecha en `calidad/e2/`; se restauran con `git checkout -- calidad/e2/`.

**Prueba hecha el 3/12/2026** ([evidencia](../calidad/e4/reproduccion_e4.json)): Emilio clonó el repositorio en el commit `b4fdb30`, creó un entorno nuevo (Windows 11, Python 3.14.7) e instaló las dependencias desde cero. Resultados:
- `ruff` sin errores y **132 pruebas aprobadas**, con 93.22 % de cobertura de `src/`.
- El pipeline regeneró Oro desde Bronce sin red: 576 registros Oro con linaje (100 %).
- **Idénticos byte a byte:** los cuatro CSV de Oro (serie integrada, terminales, pronóstico y DENUE), `pca.json`, `pca_puntos.csv`, `manova.json` y `resumen_multivariado_e4.json`.
- **Mismo contenido con otra forma:**
  - `parametros_transformacion.json` solo cambia en los fines de línea de Windows;
  - la figura del PCA tiene los mismos píxeles, pero guarda otra versión de matplotlib (`requirements.txt` no fija versiones exactas; hallazgo H12).
- **Cambian por diseño:** la bitácora del pipeline y la fecha del manifiesto de linaje.

La hizo un integrante del equipo, no un tercero externo; esa reproducción externa sigue pendiente.

### Operar el observatorio

| Tarea | Cómo |
|---|---|
| Captura diaria | Automática, a las 08:00 de Colima ([captura.yml](../.github/workflows/captura.yml)). GitHub puede retrasarla u omitirla en horas de carga; se puede lanzar a mano con *Run workflow* |
| Saber si algo falló | La ejecución queda en rojo; [bitacora_captura.csv](../calidad/bitacora_captura.csv) registra por fuente el estado, los registros y el error |
| Una fuente cambió su formato | Bronce y Oro no se tocan (la captura falla antes). Reproducir con la descarga real, corregir el extractor con una prueba y volver a lanzar (caso DENUE, 26–28/11) |
| Secretos | `BANXICO_TOKEN` como secreto de Actions y en `.env` local (ignorado por Git). Nunca en el código ni en bitácoras |
| Tablero público | Streamlit Community Cloud se redespliega solo con cada push a `main`. Se duerme tras 12 horas sin visitas; abrir la URL lo despierta |
| Respaldo | Cada captura sube un respaldo verificado de Bronce como artefacto de Actions (90 días); `python -m src.respaldo probar` lo comprueba localmente |
| PortIQ local | Instrucciones en el [README](../README.md#portiq---inicio-local-de-fase-1). Solo datos de prueba; no está preparado para producción |

### Trabajo futuro

- **Carga de regreso.** Lo sugirió el Mtro. Román el 1/12: cuando el usuario elige "ida y vuelta", ayudarle a no regresar vacío. No se implementó en esta entrega. La propuesta es:
  - mostrar cuánto cuesta el regreso vacío y la tarifa mínima que haría rentable una carga de regreso, con los datos del comparador;
  - añadir el balance de exportación e importación del puerto (ASIPONA), que indica qué tan probable es encontrar carga de salida;
  - no mostrar ofertas de carga, porque no hay una fuente pública y serían inventadas.
- **Calidad:** cerrar H1, H9, H13 y H14; buscar una reproducción por alguien fuera del equipo; vigilar la disponibilidad diaria para el Sello TDL.
- **Análisis:** el experimento factorial E2 sigue pendiente (ver arriba).

## Lecciones aprendidas

**Ingeniería de Datos.**
- **Guardar el crudo, el motivo de cada rechazo y el balance permite explicar cualquier cifra.** Los 22 rechazos de ASIPONA no son errores: son meses que el puerto aún no publica.
- **Una fuente externa cambia sin avisar.** INEGI pasó los encabezados a mayúsculas y la captura DENUE falló dos días. La bitácora lo detectó y la prueba con la descarga real confirmó la causa antes de corregir.
- **Minimizar no tiene por qué costar cobertura.** Agregar DENUE por celda con un umbral de 3 pasó de 2 a más de 600 establecimientos representados sin guardar ningún dato individual. También aprendimos que un total junto a categorías suprimidas permite despejarlas.
- **Para medir una optimización hay que fijar la entrada.** La misma versión tardó 8.17 s y 1.65 s en corridas distintas. Con la entrada fija por SHA-256, la mejora (71 % menos tiempo) quedó separada de lo que no mejoró (la memoria).

**Análisis Estadístico.**
- Que una prueba no rechace no demuestra el supuesto. Ljung-Box y Mardia no rechazan, pero con pocas observaciones tienen poca potencia; por eso el intervalo se presenta como nominal.
- La unidad de análisis la impone la fuente. La MANOVA por terminal usa acumulados anuales porque ASIPONA no publica el tráfico por terminal y mes.

**Calidad en los Sistemas de Información.**
- **Un plan de calidad solo funciona si la herramienta lo impone.** Escribimos que todo cambio pasaría por revisión, pero sin la protección de `main` los PR se siguieron uniendo sin aprobación previa.
- **Una métrica sin tamaño de muestra engaña.** Una disponibilidad del 100 % con 4 capturas apenas garantiza un 47 % con 95 % de confianza.
- **La auditoría externa encontró lo que nosotros no veíamos,** como capturas vacías que se registraban como éxito. Medir la corrección antes y después la volvió evidencia, no promesa.
- **Los registros PSP tienen que llevarse al momento.** Reconstruirlos después con commits deja huecos que no se pueden llenar con estimaciones.
