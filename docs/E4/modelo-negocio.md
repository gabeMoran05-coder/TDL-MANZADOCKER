# Modelo de negocio

Corte: 4 de diciembre de 2026. Cada cifra va marcada como **medida** (sale del repositorio o de GitHub), con **fuente** (precio público citado al final) o como **supuesto** del equipo. Montos en pesos mexicanos al mes, **sin IVA**. Los escenarios se recalculan con `python -m scripts.modelo_negocio_e4`, que guarda el resultado en [modelo_negocio.json](../../calidad/e4/modelo_negocio.json).

## Cliente y problema

**Cliente:** empresas de autotransporte de carga que retiran contenedores de importación en el Puerto de Manzanillo, tanto nacionales como de maniobras locales. Compra el dueño o el responsable de operaciones; usa la herramienta quien cotiza y programa los servicios ([enfoque del producto](../E2/enfoque-producto.md)).

**Problema:** planear cuántas unidades y operadores tener el mes siguiente, y saber cuánto deja cada retiro una vez descontadas las esperas. Hoy se decide con los avisos de los clientes y la experiencia. Ninguna de las dos personas entrevistadas en E0 dio un precio ni se comprometió a comprar ([entrevista](../E0/propuesta.md)).

**Qué no vendemos:** información diaria, citas, tiempos de espera ni ofertas de carga. La fuente oficial es mensual y no permite prometer eso.

## Qué se ofrece

| | Observatorio (gratis) | Plan Planeación (de pago) |
|---|---|---|
| Para quién | Cualquiera | Una empresa transportista |
| Contenido | Tablero público: serie de TEU, pronóstico con rango, perfiles por terminal y mapa DENUE | Lo del observatorio, más:<ul><li>un reporte mensual en PDF con el pronóstico y qué significa para su terminal;</li><li>el simulador de margen y capacidad con sus propios datos, guardados en privado;</li><li>una hora de soporte al mes.</li></ul> |
| Estado hoy | Funciona en https://tdl-manzadocker.streamlit.app/ | El reporte y el simulador existen. Falta el servidor privado para guardar datos de clientes |

El observatorio se queda gratis por dos razones. Se construye con datos públicos, y abrirlo sirve para que los transportistas conozcan el producto. Lo que se cobra es el trabajo sobre los datos de cada empresa y el acompañamiento.

## Precio propuesto (hipótesis)

**$1,490 al mes por empresa, más IVA ($1,728.40 con IVA).** Antes de cobrar se ofrece un **piloto gratis de cuatro semanas**.

Es una **hipótesis por validar**: ningún cliente lo ha aceptado. Se eligió así:
- **Cubre el costo completo con pocos clientes.** Con la hora a $250 (el escenario medio), alcanza el punto de equilibrio con 5 empresas. Con la hora a $150 basta con 3.
- **No se calculó a partir de un ahorro supuesto.** No tenemos datos de la operación de ninguna empresa para medir cuánto ahorraría. Ese número debe salir del piloto.

## Costos

### Lo que cuesta hoy: $0 (medido)

| Componente | Uso real | Costo |
|---|---|---|
| GitHub Actions: captura diaria | 24 ejecuciones con mediana de 1.2 min (máx. 2.7 min), unos 36 min al mes | **$0.** Los *runners* estándar son gratuitos en repositorios públicos |
| GitHub Actions: CI | Mediana de 2.1–2.3 min por push o PR (42 ejecuciones medidas) | **$0** |
| Tablero en Streamlit Community Cloud | Una aplicación pública | **$0.** Se duerme tras 12 horas sin visitas |
| Fuentes de datos | ASIPONA (PDF públicos), Banxico (token gratuito), INEGI DENUE | **$0** |

Duraciones obtenidas con la API de GitHub Actions el 3/12/2026, con ejecuciones del 9/11 al 3/12.

### Lo que costaría operar con clientes

Para guardar los datos privados de cada empresa hace falta un servidor propio con respaldo. El simulador actual guarda en SQLite local y no está listo para producción ([ARCHITECTURE.md](../../ARCHITECTURE.md)).

**Costos fijos al mes**

| Concepto | Monto | Origen |
|---|---:|---|
| Servidor de 2 GB con respaldo semanal | $273.09 | **Fuente:** 12 USD + 20 % de respaldo = 14.40 USD × 18.9643. El tipo de cambio es el FIX promedio de noviembre de 2026, **medido** por el pipeline |
| Dominio .com.mx | $51.08 | **Fuente:** $612.99 al año ÷ 12 |
| Tablero público, CI y fuentes | $0 | **Medido** |
| Contabilidad (declaraciones y facturas) | $1,000 | **Supuesto:** sin cotización |
| Operación diaria: revisar la captura y corregir incidentes | 4.5 h | **Supuesto** basado en lo observado: 1 incidente en 25 días |
| Preparar el reporte mensual | 3 h | **Supuesto:** los scripts ya generan las cifras; falta revisar y redactar |
| Venta: buscar y atender prospectos | 6 h | **Supuesto** |

**Costos por cliente al mes**

| Concepto | Monto | Origen |
|---|---:|---|
| Soporte | 1 h | **Supuesto** |
| Comisión por cobro con tarjeta | (3.6 % + $3) + IVA = $65.70 | **Fuente:** Stripe México |

**Valor de la hora.** Son tres escenarios, porque no sabemos cuánto cobrarían quienes operen el servicio:
- **$150:** cerca del máximo que gana un profesionista con sueldo. El IMCO reporta ingresos promedio de **$15,934 a $29,887 al mes** según la carrera. A 173 horas al mes (40 h por semana), eso equivale a **$92 a $172 por hora**.
- **$250 y $400:** tarifas de trabajo independiente, sin prestaciones. Son **supuestos**.

### Resultado por escenario

Precio de $1,490 por empresa al mes, antes de impuestos.

| Hora | Costo fijo | Equilibrio | Resultado con 3 clientes | Con 5 | Con 10 |
|---:|---:|---:|---:|---:|---:|
| $150 | $3,349 | **3 clientes** | +$474 | +$3,022 | +$9,394 |
| $250 | $4,699 | **5 clientes** | −$1,176 | +$1,172 | +$7,044 |
| $400 | $6,724 | **7 clientes** | −$3,651 | −$1,603 | +$3,519 |

**Cómo leer la tabla:**
- **El costo de la infraestructura es pequeño.** El servidor y el dominio suman $324 al mes. Casi todo el costo es tiempo de personas.
- **Con 3 clientes, el negocio solo funciona si la hora vale $150.** A partir de 5 clientes cubre el escenario medio.
- **Con 10 clientes** deja ganancia en los tres escenarios. Pero 10 empresas pagando no es un dato: es una meta que habría que conseguir.

## Cómo validarlo

1. **Piloto gratis de cuatro semanas** con 2 o 3 transportistas, con datos agregados y sin nombres, placas ni contenedores ([plan del piloto](../E2/enfoque-producto.md#cómo-comprobar-que-alguien-pagaría)).
2. **Medir el uso:** si consultan el reporte y si capturan datos en el simulador.
3. **Preguntar al final:** ¿pagarían $1,490 al mes? Si no, ¿cuánto sí?
4. **Decidir:** seguir si al menos 2 empresas aceptan pagar. Si nadie paga ni siquiera la mitad, replantear el producto antes de invertir más horas.

## Lo que este modelo no incluye

- **Impuestos sobre la ganancia y régimen fiscal.** Se decide con un contador.
- **Contratación formal** (IMSS y prestaciones). Los escenarios suponen trabajo independiente.
- **Publicidad pagada.** Las ventas se suponen directas, con 6 h al mes.
- **Uso comercial de los datos de ASIPONA.** Los términos de gob.mx limitan la redistribución (riesgo 1 de la [propuesta](../E0/propuesta.md)). Antes de cobrar hay que resolverlo. El precio se cobra por el análisis y por los datos propios del cliente, no por revender los PDF; la decisión legal es del equipo.
- **Proveedores de rutas** (openrouteservice o HERE). Con muchos usuarios podrían salir de su capa gratuita; no se cotizó.

## Fuentes de precios

Consultadas el 4 de diciembre de 2026.
- [DigitalOcean: precios de Droplets](https://www.digitalocean.com/pricing/droplets). Basic de 2 GB a 12 USD al mes; el respaldo semanal suma el 20 %.
- [Hostinger: dominio .com.mx](https://www.hostinger.com/mx/tld/dominio-com-mx). Renovación de $612.99 al año.
- [Stripe México: precios](https://stripe.com/en-mx/pricing). 3.6 % + $3 por cobro con tarjeta nacional, más IVA.
- [IMCO: Compara Carreras 2026](https://imco.org.mx/wp-content/uploads/2026/08/Compara-Carreras-2026_Comunicado_IMCO.pdf). Ingreso promedio mensual por carrera, de $15,934 a $29,887.
- [GitHub Actions: facturación](https://docs.github.com/en/billing/concepts/product-billing/github-actions) y [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app).
