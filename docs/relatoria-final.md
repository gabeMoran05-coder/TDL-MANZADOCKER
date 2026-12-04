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
  - el [modelo de negocio](E4/modelo-negocio.md): costos con fuente, precio propuesto como hipótesis y punto de equilibrio;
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

**Ingeniería de Datos.** Aprendí que un pipeline no está terminado cuando funciona una vez, sino cuando sigue funcionando aunque la fuente cambie. Tres de mis diez defectos registrados vinieron de fuentes que se comportaron distinto a lo esperado:
- INEGI cortó una descarga a la mitad;
- cambió sus encabezados a mayúsculas;
- un `robots.txt` respondió con error 429, y mi extractor de E0 lo tomaba como permiso.

Lo que me salvó cada vez fue guardar Bronce sin tocar: pude corregir el código y volver a procesar sin perder datos. También aprendí que minimizar datos no obliga a perder cobertura. Agregar DENUE por celda pasó de 2 a 632 establecimientos representados sin guardar ningún dato individual.

**Análisis Estadístico.** Mi papel fue de ingeniería, pero aprendí a medir sin exagerar. Cuando optimizamos la normalización, comparé con la misma entrada y un proceso por versión. Así pude decir que el tiempo bajó 71 % y, también, que la memoria no bajó. En E1 vi que "100 % de disponibilidad" con 4 observaciones casi no dice nada. Y en la reproducción final entendí el valor de que el pipeline sea determinista: los resultados de Oro y de la MANOVA salieron idénticos byte por byte en un clon limpio.

**Calidad en los Sistemas de Información.** La lección más fuerte fue mi defecto 8. Yo suprimía las categorías pequeñas de DENUE, pero publicaba el total de la celda, y el valor oculto se podía despejar restando. Mi propia prueba mostraba el caso y la di por buena. **Una prueba que pasa no significa que el requisito se cumpla.** Gabriel lo encontró al revisar mi trabajo, y eso me enseñó para qué sirve la revisión entre pares. El registro PSP también me mostró un patrón: dos de mis defectos (4 y 7) los introduje al corregir otros. Y el plan SQA que escribimos no sirvió de mucho mientras `main` no estuvo protegida; los dos nos lo saltamos.

**Qué haría distinto.**
- Proteger `main` desde el primer día.
- Poner una alerta cuando la captura diaria falle. Me enteré de las fallas del 26 y 27/11 al revisar la bitácora, y eso nos costó el Sello TDL.
- Registrar mis tiempos con más constancia.

## Reflexión de Gabriel sobre las tres materias

**Ingeniería de Datos.** Aprendí que elegir una fuente también es una decisión ética. Overpass prohibía el acceso en su `robots.txt`, así que la cambiamos por la descarga oficial del DENUE. Después aparecieron problemas que no esperaba:
- el CSV venía en otra codificación;
- Git cambiaba los saltos de línea al clonar y eso rompía los hashes del linaje.

Preservar los bytes exactos con `.gitattributes` fue lo que permitió comprobar el linaje en un clon nuevo. En E3 encontré que un `robots.txt` con error 429 se tomaba como permiso para descargar. Lo corregí y lo probé con 400 casos simulados: las decisiones incorrectas bajaron de 100 a 0.

**Análisis Estadístico.** Comparé cuatro modelos de pronóstico y ganó SES por MAPE (6.48 %). Lo más importante que aprendí fue que no rechazar una prueba no demuestra el supuesto. Por eso el intervalo se presenta como nominal. En el PCA, un componente explicó 68.49 % de la variación de 34 meses, pero eso describe patrones, no causas. En la MANOVA por terminal, la dependencia entre años y un 2026 incompleto limitan cuánto se puede concluir. Traducir eso al reporte para transportistas, sin prometer más de lo que dicen los datos, fue más difícil que hacer el cálculo.

**Calidad en los Sistemas de Información.** Revisar el trabajo de mi compañero sirvió: encontré que el agregado DENUE dejaba despejar categorías suprimidas en 11 celdas. También aprendí de mis errores de registro. No anoté mis horas en E1 ni en E3, y sin esos datos el PSP no permite estimar nada. En el check-in, además, dejé un documento que decía que faltaba la auditoría cuando ya había llegado; lo corregí y lo registré como defecto.

**Qué haría distinto.**
- Registrar el tiempo al momento, no después.
- Revisar el estado de cada documento contra la evidencia antes de entregar.
