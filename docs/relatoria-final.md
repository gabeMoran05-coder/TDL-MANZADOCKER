# Relatoría final

**Observatorio del Puerto de Manzanillo (TDL-MANZADOCKER)**
- **Equipo:** Emilio Rodrigo Ayala Reynoso (Data Engineer) y Karol Gabriel Morán Aréchiga (Data Statistician).
- **Periodo:** 2 de noviembre al 4 de diciembre de 2026.
- **Relatorías de etapa:** [E1](relatoria-E1.md), [E2](relatoria-E2.md) y [E3](relatoria-E3.md). Esta relatoría las integra; las de E0 y E4 se resumen aquí.

## Historia E0–E4 (Emilio)

### E0 · Arranque (2–9 de noviembre)

**Qué nos propusimos.** Elegimos una idea propia: pronosticar cuántos TEU moverá el Puerto de Manzanillo el mes siguiente, para quien planea camiones y citas en terminal.

**Qué hicimos:**
- Capturamos dos fuentes con GitHub Actions: los PDF de Estadística Mensual de ASIPONA (70 meses de TEU) y el tipo de cambio FIX de Banxico.
- Descartamos Open-Meteo porque su `robots.txt` prohíbe el acceso automatizado.
- Entrevistamos a un transportista nacional y a una transportista local. Ninguno dio un precio, y el nacional pidió información diaria que una fuente mensual no puede dar.

**Qué quedó abierto:** los términos de gob.mx limitan redistribuir los PDF que guardamos. Lo registramos como riesgo 1 y la decisión sigue siendo del equipo.

### E1 · Datos de confianza y pronóstico (9–13 de noviembre)

**Qué hicimos:**
- Construimos la puerta de calidad con Pandera y la cuarentena con motivo: 626 de 648 registros de ASIPONA aceptados y 22 en cuarentena por ser meses aún no publicados.
- Comparamos cuatro modelos de pronóstico. Ganó SES por MAPE (6.48 %), con 344,909 TEU para noviembre y un intervalo nominal de 307,550 a 382,269.
- Medimos la fiabilidad, el respaldo de Bronce, la seguridad y el plan SQA.

**Qué salió mal:** los tres primeros PR se unieron sin revisión previa porque `main` no tenía protección. Lo dijimos en la relatoría y sigue como hallazgo H1. [Relatoría E1](relatoria-E1.md).

### E2 · Fuente especializada y dirección comercial (14–23 de noviembre)

**Qué hicimos:**
- Agregamos el DENUE de INEGI. El primer filtro solo dejaba 2 establecimientos; lo cambiamos por un agregado por celda con umbral de 3, que representa más de 600.
- Construimos el linaje verificable de Oro a Bronce.
- Con la retroalimentación del profesor, enfocamos el producto en transportistas que retiran contenedores de importación. TEU se queda como contexto: no se convierte en viajes ni en ganancias.

**Qué salió mal:**
- **Un defecto de privacidad.** Publicar el total de cada celda junto a categorías suprimidas permitía despejarlas. Gabriel lo encontró y se quitó el desglose.
- **El experimento factorial no se hizo**, y sigue pendiente. [Relatoría E2](relatoria-E2.md).

### E3 · Optimización, dataset y mapa multivariado (24–30 de noviembre)

**Qué hicimos:**
- La normalización de Banxico quedó un 71 % más rápida con la misma salida; la memoria no bajó.
- Publicamos el dataset DENUE con datasheet y los términos del INEGI.
- Hicimos el PCA de 34 meses y la MANOVA por terminal con acumulados anuales.

**Qué salió mal:**
- INEGI cambió sus encabezados y la captura DENUE falló el 26 y el 27/11. Eso dejó la disponibilidad de 14 días por debajo del 95 % que pide el Sello TDL.
- La auditoría cruzada llegó el 29/11, con 14 hallazgos y ninguno crítico. Aplicamos la recomendación H7 y la medimos: las filas perdidas bajaron de 481 a 0.

Entregamos la etiqueta `e3-revision-4`. [Relatoría E3](relatoria-E3.md).

### Check-in y E4 (1–4 de diciembre)

**Qué hicimos:**
- **Check-in de las sesiones 54 y 55.** Consolidamos el dataset, las fuentes y la optimización medida ([check-in](E3/checkin-s54-s55.md)).
- **Rediseño del tablero.** El Mtro. Román dijo que era poco atractivo, así que lo rediseñamos con la misma composición visual de PortIQ (PR #11). También sugirió ayudar al transportista a no regresar vacío. Lo definimos sin mostrar ofertas de carga inventadas y quedó como trabajo futuro ([reporte técnico](reporte-final.md#trabajo-futuro)).
- **Integración del trabajo de Gabriel.** Sus cambios del 1/12 entraron con los PR #12 a #14: la sección estadística, el reporte de inteligencia y sus registros PSP.
- **Cierre de Emilio:**
  - las secciones de ingeniería, calidad, reproducción y operación del [reporte técnico](reporte-final.md);
  - el costo de operación del [modelo de negocio](E4/modelo-negocio.md);
  - una prueba de reproducción desde un clon limpio;
  - esta relatoría y la [ficha de entrega](E4/ENTREGA.md).

**Qué no se logró:**
- **El Sello TDL.** Del 19/11 al 2/12 la captura funcionó 10 de 14 días.
- **El experimento factorial.**
- **La protección de `main`** (H1).
- **Una reproducción hecha por alguien fuera del equipo.**
- **Un precio validado con un cliente.** Ningún entrevistado confirmó un monto.

### Uso de IA generativa

- **Gabriel:** usó Codex (OpenAI).
- **Emilio:** usó Claude Code (Anthropic).

Las dos herramientas sirvieron para programar, probar, medir y redactar. Cada cifra sale de una ejecución guardada en el repositorio, y los dos debemos poder explicar el trabajo del otro.

## Reflexión de Emilio sobre las tres materias

Pendiente: la escribe Emilio en primera persona.

## Reflexión de Gabriel sobre las tres materias

Pendiente: la escribe Gabriel en primera persona.
