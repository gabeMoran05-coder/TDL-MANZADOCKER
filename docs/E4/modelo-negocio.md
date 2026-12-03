# Modelo de negocio · aportación de Gabriel

**Cliente previsto:** empresas de autotransporte de carga que operan en el Puerto de Manzanillo, tanto nacionales como de maniobras locales. La propuesta es contexto mensual para apoyar la planeación, sin sustituir los avisos del cliente ni prometer información diaria que la fuente no ofrece.

**Propuesta de cobro:** suscripción por empresa con tablero o reporte; el monto, la periodicidad y la disposición de pago siguen pendientes de validación. Ninguna de las personas entrevistadas confirmó un precio ni una compra. [Entrevista y alcance](../E0/propuesta.md) · [hipótesis comercial](../E2/enfoque-producto.md).

## Costo de operar el observatorio · aportación de Emilio

Corte: 3 de diciembre de 2026. Primero va lo **medido**; después, lo que depende de **supuestos**, marcado como tal.

### Infraestructura: medida

| Componente | Uso real | Costo hoy |
|---|---|---|
| GitHub Actions: captura diaria | 24 ejecuciones programadas con mediana de 1.2 min (máx. 2.7 min), unos 36 min al mes | **$0.** Los *runners* estándar son gratuitos en repositorios públicos ([GitHub](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) |
| GitHub Actions: CI | Mediana de 2.1–2.3 min por push o PR (42 ejecuciones medidas) | **$0** por la misma razón |
| Tablero en Streamlit Community Cloud | Una aplicación pública | **$0.** Plan gratuito; se duerme tras 12 horas sin visitas y no hay plan de pago para evitarlo ([Streamlit](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)) |
| Fuentes de datos | ASIPONA (PDF públicos), Banxico (token gratuito) e INEGI DENUE (descarga libre) | **$0** |
| Almacenamiento | Repositorio en GitHub | **$0** |

Duraciones obtenidas con la API de GitHub Actions el 3/12/2026 (ejecuciones del 9/11 al 3/12).

**Resultado: la infraestructura actual cuesta $0 al mes.** Si el repositorio fuera privado, unos 36 minutos al mes de captura más el CI caben en los 2,000 minutos incluidos en el plan gratuito de organizaciones de GitHub.

### Trabajo humano: supuestos

El costo real es el tiempo de una persona que vigila la captura y corrige cuando una fuente cambia. Lo observado del 9/11 al 3/12 (25 días):
- **Un incidente** que exigió cambiar código: INEGI cambió los encabezados de DENUE (26–28/11).
- **Varios días sin ejecución programada**, que solo requieren revisar y, si hace falta, lanzar la captura a mano.

| Supuesto | Valor | Base |
|---|---|---|
| Revisión de la bitácora | 5 min al día, unas 2.5 h al mes | Supuesto del equipo |
| Corrección de incidentes | 1 incidente al mes de unas 2 h | Lo observado: 1 cambio de formato en 25 días |
| **Total** | **unas 4.5 h al mes** | |
| Valor de la hora | $150, $250 o $400 MXN | **Supuesto sin fuente**; se muestran tres escenarios |

| Valor de la hora | Costo mensual (4.5 h) | Costo por empresa con 3 clientes | Con 5 | Con 10 |
|---:|---:|---:|---:|---:|
| $150 | $675 | $225 | $135 | $68 |
| $250 | $1,125 | $375 | $225 | $113 |
| $400 | $1,800 | $600 | $360 | $180 |

Montos en pesos mexicanos al mes, antes de impuestos. Es el **precio mínimo para no perder**, sin utilidad. Sirve de piso para el precio que proponga el equipo; no es una disposición de pago medida.

### Lo que cambiaría el costo

- **Datos privados de empresas.** PortIQ guarda servicios y cotizaciones en SQLite local y no está preparado para producción ([ARCHITECTURE.md](../../ARCHITECTURE.md)). Atender a clientes con sus datos exige un servidor con base de datos, HTTPS y respaldo. Ese costo no se ha cotizado y no se inventa aquí.
- **Disponibilidad garantizada.** Streamlit Community Cloud no garantiza que la app esté despierta. Ofrecer disponibilidad por contrato requeriría un alojamiento de pago.
- **Rutas de camión.** Usar los proveedores de rutas (HeiGIT/openrouteservice o HERE) con muchos usuarios puede salir de su capa gratuita.
