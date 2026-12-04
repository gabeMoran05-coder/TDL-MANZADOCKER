# Lo que muestran los datos del puerto

**Para empresas transportistas · corte de fuentes: octubre de 2026**

1. **El movimiento mensual ofrece contexto para planear capacidad.** Con datos de enero de 2021 a octubre de 2026, el modelo estimó 344,909 contenedores equivalentes de 20 pies (TEU) para noviembre, con un rango nominal de 307,550 a 382,269. Es una estimación condicionada al comportamiento previo, no una garantía. No indica cuántos viajes recibirá una empresa ni predice citas, tráfico o esperas. Úsala junto con los avisos de tus clientes. [Evidencia](../E1/pronostico.md).

2. **Las terminales tienen perfiles distintos.** En los datos de 2020–2026, OCUPA tuvo, en promedio, mayor proporción de exportación (57.4 %) y SSA mayor proporción de transbordo (28.2 %). El análisis compara la composición registrada, no el tiempo de atención ni demuestra por qué difieren. Hay dependencia entre años y 2026 es parcial, por lo que la certeza estadística es limitada. Contrasta terminal y tipo de movimiento con tu operación. [Evidencia](../../calidad/e3/manova.json).

3. **El total, los buques y la carga tienden a variar conjuntamente.** En 34 meses con datos completos, un primer resumen explicó 68.49 % de la variación conjunta de cinco indicadores. Es una descripción de patrones, no una prueba de que un indicador cause cambios en otro ni un cálculo de retrasos. Úsalo para contextualizar cambios del puerto, no para prometer una hora de entrega. [Evidencia](../../calidad/e3/pca.json).

## Qué tan seguro es esto

- **Los datos son oficiales y se pueden verificar.** Vienen de ASIPONA, Banxico e INEGI. Cada cifra pasa por una revisión automática antes de llegar al tablero y se puede rastrear hasta el archivo original. Un equipo externo auditó el sistema y no encontró fallas críticas.
- **El pronóstico es un rango, no una cifra exacta.** En los seis meses de prueba se equivocó en promedio 6.5 %. El rango supone que el puerto se comporta como en los años anteriores. Si algo cambia de golpe, como una huelga, un huracán o un cambio en el comercio con Asia, el resultado puede quedar fuera.
- **Los datos son mensuales.** No sirven para saber qué pasará mañana en una terminal ni para estimar tiempos de espera.

## Recomendaciones

1. **Revisa el pronóstico al inicio de cada mes** para decidir cuántas unidades y operadores tener disponibles. Planea pensando en el extremo alto del rango, no solo en la cifra central.
2. **Ajusta tu plan según la terminal con la que trabajas.** En OCUPA pesa más la exportación y en SSA el transbordo. Ese perfil cambia qué tipo de viajes conviene tener listos.
3. **Combina el observatorio con tus propios datos.** El comparador de recorridos y costos calcula tu escenario con tus kilómetros, tarifas y esperas. Las tarifas y resultados dependen de los datos que captures; no son una ganancia garantizada.
4. **Sigue usando los avisos de tus clientes** para la operación del día a día. El observatorio da el contexto del mes; no los sustituye.

Observatorio del Puerto de Manzanillo · Trusted Data Lab · Tablero: https://tdl-manzadocker.streamlit.app/
