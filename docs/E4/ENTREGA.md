# Entrega E4 · Observatorio del Puerto de Manzanillo

- **Equipo:** Emilio Rodrigo Ayala Reynoso (Data Engineer) y Karol Gabriel Morán Aréchiga (Data Statistician).
- **Repositorio:** https://github.com/gabeMoran05-coder/TDL-MANZADOCKER (etiqueta `e4`).
- **Tablero público:** https://tdl-manzadocker.streamlit.app/. Si está dormido, el botón de la página lo despierta en unos segundos.

## Resumen en tres líneas

- **Qué hace:** cada día captura datos oficiales de ASIPONA, Banxico e INEGI. Los pasa por una puerta de calidad con cuarentena y linaje verificable, y publica un pronóstico mensual de TEU con su rango.
- **Qué encontramos:** el pronóstico de noviembre es de 344,909 TEU (rango de 307,550 a 382,269). Las cuatro terminales tienen perfiles de tráfico distintos, y el total, los buques y la carga varían juntos (68.5 % de la variación).
- **Por qué confiar:** 0 secretos, 0 hallazgos críticos de auditoría, Oro completo al 100 %, más de 60 % de cobertura de pruebas y reproducción desde un clon limpio.

## Entregables

| Entregable | Archivo |
|---|---|
| Reporte técnico final | [reporte-final.pdf](../reporte-final.pdf) · [versión Markdown](../reporte-final.md) |
| Reporte de inteligencia (2 páginas, para el cliente) | [reporte-inteligencia.pdf](reporte-inteligencia.pdf) · [Markdown](reporte-inteligencia.md) |
| Relatoría final | [relatoria-final.md](../relatoria-final.md) |
| Modelo de negocio | [modelo-negocio.md](modelo-negocio.md) · [cálculo](../../scripts/modelo_negocio_e4.py) · [resultado](../../calidad/e4/modelo_negocio.json) |

## Mapa de la rúbrica E4

| Criterio (puntos) | Evidencia | Estado |
|---|---|---|
| Optimización medida (50) | [Ficha E3: optimización](../E3/ENTREGA.md#optimización-de-normalización-entrada-real) · [recomendación H7 medida](../E3/ENTREGA.md#recomendación-de-la-auditoría-aplicada-y-medida) | Tiempo −71.2 % con la misma salida. Filas perdidas 481 → 0 y fallas silenciosas 2 → 0. DENUE 0 → 29 celdas |
| Dataset publicado (40) | [Datasheet](../E3/datasheet.md) · [licencia](../E3/licencia-dataset-denue.md) · [CSV](../../data/oro/denue_celdas.csv) · [GeoJSON](../../data/oro/denue_celdas.geojson) | Completo |
| Relatoría de etapa (10) | [Relatoría final](../relatoria-final.md) | Historia E0–E4, uso de IA y reflexión de cada integrante |
| Reporte de inteligencia (20) | [PDF](reporte-inteligencia.pdf) | Tres hallazgos, incertidumbre y recomendaciones |
| Reporte técnico y relatoría final (20) | [Reporte técnico](../reporte-final.md) · [reproducción](../reporte-final.md#reproducción-y-operación) · [evidencia de reproducción](../../calidad/e4/reproduccion_e4.json) | Arquitectura, fuentes, limpieza, estadística, calidad, auditoría, reproducción, operación y lecciones |
| Modelo de negocio (10) | [Modelo de negocio](modelo-negocio.md) | Cliente y problema; precio propuesto de $1,490 al mes como hipótesis; costos con fuente; equilibrio de 3, 5 o 7 clientes según el valor de la hora; plan de validación |
| Bono: Sello TDL (+5) | [Reporte técnico: umbrales](../reporte-final.md#umbrales-de-e4) | **No se solicita.** Disponibilidad de 71.43 % (19/11–2/12) |
| Bono: cliente real (+5) | — | **No se obtuvo** carta ni video |

## Umbrales de E4

| Criterio | Umbral | Resultado |
|---|---|---|
| Completitud de Oro (ISO/IEC 25012) | ≥95 % | 100 % ([indicadores al 2/12](../../calidad/e3/indicadores_2026-12-02.json)) |
| Cobertura de pruebas | ≥60 % | 93.22 % de `src/`, 132 pruebas ([evidencia](../../calidad/e4/reproduccion_e4.json)) |
| Secretos expuestos | 0 | 0 (`gitleaks` en cada CI sobre todo el historial) |
| Hallazgos críticos abiertos | 0 | 0 ([auditoría](../E3/calidad.md#auditoría-cruzada)) |
| Reproducibilidad | Un tercero obtiene lo mismo | Parcial: clon limpio por el equipo ([evidencia](../../calidad/e4/reproduccion_e4.json)); falta alguien externo |

## Reproducir

```bash
git clone https://github.com/gabeMoran05-coder/TDL-MANZADOCKER.git && cd TDL-MANZADOCKER
git checkout e4
python -m venv .venv && .venv/Scripts/activate     # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q --cov=src
python -m src.e2 && python -m src.linaje validar
python -m scripts.analisis_e3 && python -m scripts.manova_e3 && python -m scripts.resumen_multivariado_e4
git status    # sin cambios en data/oro ni calidad/e3 = mismos resultados
```

La guía completa y la operación diaria están en el [reporte técnico](../reporte-final.md#reproducción-y-operación).

## Pendientes declarados

- **Precio de la suscripción:** $1,490 al mes es una hipótesis. Ningún cliente lo ha aceptado; se valida con el piloto descrito en el [modelo de negocio](modelo-negocio.md#cómo-validarlo).
- **Hallazgos abiertos de la auditoría:**
  - H1, protección de `main` (Gabriel);
  - H9, más contratos Pandera (Emilio);
  - H13, utilidades duplicadas (Emilio);
  - H14, rotar el token de Banxico (Emilio).
- **`LICENSE` del código y consentimiento del entrevistado.** Son decisiones del equipo y de Gabriel.
- **Experimento factorial E2:** no se realizó.
- **Carga de regreso:** queda como [trabajo futuro](../reporte-final.md#trabajo-futuro).
