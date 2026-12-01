# Mapa y costos por trayecto · Ampliación de ManzaDocker

## Comportamiento

El mapa conserva la selección original de dos establecimientos DENUE y agrega un catálogo de referencia de cinco organizaciones: OCUPA Puerto, Estacionamiento de OCUPA, Terminal de Servicios HAZESA, Transportes HAZESA y SSA México. Todas sus coordenadas proceden de registros reales del DENUE Colima. Sus nombres son etiquetas públicas de organizaciones identificadas; no se incorporan representantes, personas, contactos ni domicilios. La clasificación del catálogo es de referencia y no certifica que un punto sea un acceso de carga.

El usuario elige origen, hasta dos destinos y si el servicio incluye regreso. Puede consultar un recorrido vial o introducir kilómetros que haya validado para su operación. La introducción manual se aplica a un único destino y representa los kilómetros totales; no se duplican automáticamente al seleccionar regreso.

Los recorridos consultados son de **OSRM/FOSSGIS con perfil de automóvil**. No verifican peso, altura, acceso portuario, permisos, horarios ni tráfico en tiempo real. La app muestra distancias de referencia y ajuste de los puntos a la red vial; no ofrece navegación certificada para tractocamiones ni promete tiempos de espera.

## Conexión con el cálculo económico

```text
costo variable sin esperas = km del servicio × costo variable por km
                            + otros cargos que absorba la empresa
costo de espera = horas de espera × costo por hora
margen de contribución = cobro por servicio − costo sin esperas − costo de espera
```

El costo por kilómetro y los otros cargos son entradas del usuario, no tarifas obtenidas del mapa. Las horas de espera y el cobro se toman del escenario económico. Si faltan esas entradas, se conserva desconocido el costo total o margen; no se sustituye por cero. Los costos fijos y el precio de la app se descuentan únicamente en el escenario mensual.

El botón **Usar este costo sin esperas en el escenario mensual** actualiza solo el costo variable. La espera conserva su campo separado para evitar duplicarla. No modifica cantidad de servicios, capacidad, tarifas, costos fijos ni precio de la app. El usuario debe excluir del costo/km partidas ya consideradas como fijas.

Se comparan recorridos a lugares diferentes; menor costo estimado no significa que dos patios ofrezcan el mismo servicio, tengan disponibilidad o sean intercambiables. La app no asume convenios ni relaciones comerciales con las organizaciones mostradas.

## Procedencia y privacidad

El catálogo tiene una proyección mínima y explícita en `data/bronce/catalogo_logistico/`, con URL del ZIP oficial, SHA-256 del ZIP, CSV fuente, posición del registro, identificador DENUE, actividad, coordenadas y fecha de ingesta. El puntero en `data/referencias/catalogo_logistico.json` verifica el hash de ese archivo antes de usarlo. No se guarda el ZIP íntegro. La edición del directorio se distingue de la fecha de descarga.

Los recorridos y cálculos interactivos se mantienen en sesión y no se incorporan como nuevas filas históricas de Oro. Las ocho salidas de Oro existentes mantienen su verificación de linaje. El mapa actual no se añade a meses pasados del pronóstico.

La consulta externa envía únicamente las coordenadas de los puntos públicos del catálogo. No se envían costos, ingresos, nombres de clientes ni ubicaciones privadas introducidas libremente. FOSSGIS registra peticiones según su política. Una consulta por segundo como máximo por proceso, sin paralelismo, máximo dos destinos por acción, un intento y caché de 24 horas. No hay consultas automáticas al abrir el tablero. Para una operación comercial intensiva o validación de camiones se requiere un proveedor apropiado o infraestructura propia.

El mapa base utiliza CARTO/OpenStreetMap; los establecimientos proceden de INEGI/DENUE; los recorridos derivados de OSM conservan atribución ODbL. Son fuentes distintas.

## Fuentes

- [INEGI, descarga DENUE Colima](https://www.inegi.org.mx/contenidos/masiva/denue/denue_06_csv.zip) y [Términos de Libre Uso](https://www.inegi.org.mx/inegi/terminos.html).
- [OSRM/FOSSGIS: condiciones, privacidad y límite de uso](https://routing.openstreetmap.de/about.html).
- [OSRM, servicio de rutas](https://project-osrm.org/docs/v26.6.1/http.html).
- [OpenStreetMap, licencia y atribución](https://www.openstreetmap.org/copyright).

## Verificación

Pruebas de catálogo e integridad, error del motor, ida y regreso solicitados como tramos completos, costos con campos desconocidos y transferencia sin doble contabilización. Las pruebas de interfaz y CI usan respuestas sintéticas o kilómetros manuales; no consultan la API pública. La comprobación real del servicio se documenta por separado y sus parámetros económicos se identifican como ficticios.

Esta ampliación se desarrolla después del tag `e2` publicado. No reescribe esa etiqueta ni declara terminado el piloto comercial o el paquete de las tres materias.

## Ubicaciones libres y estimación vial (desarrollo local)

El comparador conserva el catálogo y la entrada manual de kilómetros. En **Buscar o seleccionar ubicaciones libres** se puede elegir cada extremo del catálogo, buscar una dirección o nombre, o indicar coordenadas. La búsqueda es explícita, devuelve hasta cinco coincidencias y requiere confirmar el envío del texto. El mapa es opcional: al activarlo, las teselas se descargan de OpenStreetMap; hacer clic y asignar el punto como origen o destino. También se pueden intercambiar los extremos. Para consultar la ruta es necesario revisar ambos puntos y aceptar el envío de coordenadas.

El cálculo libre utiliza los servicios alojados de HeiGIT: búsqueda Pelias y `driving-car` de openrouteservice. Requiere una clave personal habilitada, únicamente en el proceso del servidor, por ejemplo en PowerShell antes de iniciar Streamlit:

```powershell
$env:HEIGIT_API_KEY = "TU_CLAVE"
.\.venv\Scripts\python.exe -m pip install -r tablero/requirements.txt
.\.venv\Scripts\streamlit.exe run tablero/app.py --server.address 127.0.0.1
```

Obtén una clave en [HeiGIT Account](https://account.heigit.org/); nunca la pegues en el chat ni en archivos versionados. La variable no se lee automáticamente de `.env`. Sin ella, la búsqueda y la ruta libre explican que falta configuración; el comparador previo y kilómetros manuales siguen disponibles. No se validó una llamada real a HeiGIT sin credenciales; las pruebas usan respuestas simuladas. El sitio publicado conserva su versión anterior hasta un despliegue autorizado.

Las búsquedas envían el texto introducido a HeiGIT y las rutas envían coordenadas; no se envían costos ni ingresos. No introducir datos personales ni confidenciales: una dirección o coordenada puede identificar a una persona o una operación. El mapa expone la IP al servidor de teselas. No se persisten búsquedas ni rutas en archivos del repositorio; se conservan durante la sesión de Streamlit. El historial del proveedor, la red, el navegador o la infraestructura pueden registrar solicitudes: no se garantiza privacidad frente a terceros.

Se muestra distancia y duración aproximadas de automóvil, no validadas para vehículos pesados. No incluye tráfico en vivo, casetas, restricciones, accesos ni espera. La duración no predice citas ni congestión; verificar viabilidad antes de circular. Los importes de espera e ingreso se toman del escenario mensual; el botón copia solamente el costo sin espera. La ruta de ida y regreso se solicita completa, no se duplica arbitrariamente la distancia.

**Condiciones revisadas 26/11/2026:** el [plan Standard publicado por openrouteservice](https://staging.openrouteservice.org/plans/) enumera 1,000 búsquedas al día/100 por minuto y 2,000 rutas al día/40 por minuto; son límites del proveedor, no una garantía de capacidad propia. El plan Collaborative mostrado en esa página prohíbe uso comercial; soporte de HeiGIT ha señalado que [Standard permite uso comercial dentro de sus condiciones](https://ask.openrouteservice.org/t/free-plan-in-an-app-with-a-paid-tier-license-cc-by-sa-4-0-personal-data-and-attribution-questions/8079/). Revisar el contrato vigente de la cuenta, límites, atribución y licencia de resultados antes de ofrecer el servicio comercial: la página de planes redirige a la cuenta y puede cambiar. El software no implementa un limitador distribuido de cuota, por lo que no está listo para producción multiusuario. Atribución: © openrouteservice.org by HeiGIT | datos © colaboradores de OpenStreetMap; revisar [términos](https://openrouteservice.org/terms-of-service/) y licencia de resultados.

El catálogo antiguo sigue usando el [servidor de demostración OSRM/FOSSGIS](https://routing.openstreetmap.de/about.html), con restricciones y sin garantía; no se utiliza para las rutas libres nuevas. El [Nominatim público](https://operations.osmfoundation.org/policies/nominatim/) prohíbe autocompletar, limita las consultas por aplicación y restringe datos personales; no se utiliza aquí. Las teselas OSM también requieren observar la [política de uso](https://operations.osmfoundation.org/policies/tiles/) y sustituirlas para cargas o uso comercial que no cumplan sus condiciones.

En ubicaciones libres, la opción **Ingresar kilómetros manualmente** admite un total aportado por el usuario sin clave ni consulta de rutas; también utiliza el cálculo de costos y su transferencia sin esperas. El mapa no se conecta al servidor de teselas hasta que se activa expresamente. Las búsquedas y rutas requieren acceso autorizado a HeiGIT y están sujetas a cobertura y resultados del proveedor.

## Ruta de camión y cotizaciones locales · 26/11/2026

### Consulta experimental de casetas INEGI SAKBÉ

El observatorio local incorpora «Consultar rutas y casetas de INEGI» como sección independiente. Busca localidades o sitios de la Red Nacional de Caminos, solicita confirmación de los destinos y categoría de vehículo, y consulta ruta sugerida, de cuota o libre. Muestra el total de peajes de la respuesta, el detalle disponible, fecha y costo calculado una sola vez. Es únicamente ida y usa cero ejes excedentes; no interpreta la categoría tarifaria como validación de dimensiones, peso o acceso de carga. Las ubicaciones libres de HeiGIT y la captura manual se conservan. SAKBÉ no sustituye la búsqueda de direcciones y establecimientos arbitrarios de HeiGIT.

Se requiere obtener el token personal mediante [registro INEGI](https://gaia.inegi.org.mx/sakbe_v3.1/genera_token.jsp) y definir `INEGI_SAKBE_TOKEN` únicamente como variable de entorno del proceso del servidor, antes de iniciar Streamlit. No introducirlo en el repositorio ni enviarlo por chat. El token se envía a INEGI en el cuerpo POST por HTTPS, no en URL. El servidor comparte con INEGI los nombres de búsqueda, IDs de destinos y categoría vehicular. No se guardan búsquedas ni rutas, pero el proveedor o infraestructura podrían registrar peticiones; no usar información confidencial. Se aplica un límite local preventivo de 15 solicitudes por minuto compartido entre procesos en esta máquina, no una cuota oficial ni un límite distribuido.

La [documentación de SAKBÉ](https://www.inegi.org.mx/servicios/api-ruteo/) indica que los peajes pueden diferir de los reales por los plazos de actualización; no se afirma vigencia en tiempo real ni cobertura completa. Su duración supone condiciones óptimas sin tráfico, semáforos o paradas. Confirmar cuotas, términos comerciales, atribución y uso de logotipo exigido por INEGI antes de publicar. La integración se ha probado con respuestas simuladas, no con token autorizado ni tarifas reales. Si falta la credencial o falla el servicio, la sección informa del problema y el flujo manual sigue disponible. La lista de casetas no pretende ser un catálogo nacional completo ni acredita la vigencia de cada tarifa. El importe de casetas es el total de la ruta de INEGI, no la suma de importes agregada una segunda vez.

El comparador permite elegir **Consultar ruta para camión** e ingresar altura, ancho y largo en centímetros; peso actual y bruto en kg; y número total de ejes. Solicita confirmación antes de transmitir coordenadas y configuración a HERE Routing API v8 por HTTPS. Se envía un token OAuth de corta duración en `Authorization`, nunca en la URL. Definir `HERE_ACCESS_TOKEN` solo en el entorno del servidor; la integración no obtiene ni renueva tokens. El token facilitado anteriormente para HeiGIT no es una credencial HERE. La cuenta debe tener acceso a Routing API; sin token o si falla el proveedor, usar automóvil o km manuales. **No se ha probado una consulta real a HERE ni validado su contratación.**

HERE indica [cobertura de restricciones para camiones en México](https://docs.here.com/routing/docs/routing-v8-truck-routing-coverage), con posibles excepciones en vías pequeñas. Su [documentación de camión](https://docs.here.com/routing/docs/routing-v8-truck-routing) señala que dimensiones y pesos solo se consideran cuando se envían; una ruta puede incluir avisos de restricciones violadas, que aquí se muestran. El cálculo no cubre parámetros como mercancías peligrosas o acceso a instalaciones; incluso sin avisos se debe verificar la normativa y la ruta. Se presenta duración estimada sin afirmar tráfico en vivo; el motor no devuelve una medición de espera portuaria. La ruta de automóvil sigue siendo solo referencia y no se valida para carga.

Las **casetas** se capturan manualmente como costo separado; si no se incorporan, la interfaz declara que el total no las incluye. No se integran automáticamente ni se identifica una tarifa como vigente. [SICT publica información por vía y clase de ejes](https://app.sct.gob.mx/sibuac_internet/ControllerUI?action=cmdDatosOperRepDet&idVia=28), y [CAPUFE publica información de tarifas](https://www.datos.gob.mx/dataset/tarifas_capufe), cuyo recurso visible de datos abiertos enumera 2016–2023; no acredita una cobertura actual para todos los concesionarios. Falta relacionar tramos y clase de vehículo con tarifas vigentes, verificadas y autorizadas.

Evaluación de proveedores: [HERE](https://docs.here.com/routing/docs/routing-v8-truck-routing) admite perfil truck y parámetros; México figura en su cobertura, pero no existe cuenta HERE comprobada ni evidencia de cada acceso. [TomTom](https://developer.tomtom.com/blog/build-different/using-tomtom-location-services-develop-fleet-logistics-applications/) documenta dimensiones y modo camión; cobertura y costos concretos para este caso no fueron acreditados. [HeiGIT/openrouteservice](https://openrouteservice.org/plans/) se conserva para automóvil y búsqueda, con cuotas del plan y términos sujetos a la cuenta. HERE anuncia [plan inicial y facturación escalable](https://www.here.com/get-started) pero la tabla detallada de precios no fue accesible en esta revisión: **no se asigna un precio o cuota numérica** y debe revisarse el contrato. Antes de comercializar, confirmar derechos de uso, atribución y si el contrato permite superponer geometría de HERE sobre el mapa base elegido.

Los límites preventivos son 30 búsquedas HeiGIT/min, 30 rutas HeiGIT/min y 10 rutas HERE/min. Se coordinan mediante SQLite local entre procesos que usan el mismo archivo; solo se guardan nombre del servicio y hora, no consultas, coordenadas ni claves. No comparten el conteo entre máquinas distintas; para eso hace falta un limitador distribuido. Son topes propios, no cuotas oficiales. Las llamadas tienen tiempo de espera, no redirigen, no registran claves y muestran errores sin detalles de solicitud. Los proveedores y la infraestructura pueden registrar coordenadas y consultas; no enviar información confidencial o personal sin acuerdos adecuados.

La página local `/cotizaciones/`, tras iniciar sesión, permite guardar ubicaciones por empresa y capturar, editar, duplicar y exportar cotizaciones en CSV. Incluye un **comparador autenticado propio** que calcula a partir de coordenadas y transfiere al formulario distancia, proveedor, perfil, fecha, advertencias y los costos manuales introducidos; la persona revisa y completa antes de guardar. Si modifica el origen, destino, distancia, proveedor o perfil, la distancia queda marcada como manual. Esta etiqueta es información declarada y editable, no prueba criptográfica de procedencia. El servidor calcula con decimales distancia × costo/km + casetas manuales + otros costos y suma la espera una sola vez; precio menos costo total es margen estimado antes de costos fijos. El CSV neutraliza fórmulas en celdas. Las ubicaciones guardadas pueden elegirse por nombre al llenar cotizaciones. El comparador separado de Streamlit conserva su mapa y búsqueda; **no hay transferencia automática desde esa aplicación**, que no comparte sesión con Next.js. Los roles consulta leen y exportan; editor y administrador crean, editan, duplican y consultan proveedores. El acceso se filtra por membresía activa y empresa en el servidor.

**Seguridad:** la persistencia es SQLite en esta computadora, con sesiones y CSRF de desarrollo. No tiene HTTPS, respaldo operativo, rotación automática, cuota distribuida, protección contra fuerza bruta ni auditoría completa. Usar solo datos de prueba, no datos empresariales reales. No se desplegó a producción. Antes de la migración se creó una copia local de la base existente si no había una previa; está excluida de Git.

Para probar HERE en una instancia local independiente, después de obtener un token OAuth temporal de una cuenta HERE habilitada y verificar sus condiciones, inicia Streamlit desde la misma terminal con las variables necesarias:

```powershell
$env:HEIGIT_API_KEY = "CLAVE_HEIGIT"
$env:HERE_ACCESS_TOKEN = "TOKEN_OAUTH_TEMPORAL_DE_HERE"
.\.venv\Scripts\streamlit.exe run tablero/app.py --server.address 127.0.0.1 --server.port 8503
```

No compartas los valores ni guardes ese comando con credenciales reales. El proceso no renueva el token; al vencer se debe obtener otro de forma segura y reiniciar la instancia. El plan, coste, autenticación y compatibilidad con el uso concreto deben confirmarse en la cuenta antes de usar el servicio.

## Transferencia integrada en una copia aislada

Para no modificar la base local existente, las migraciones de la nueva procedencia se evaluaron en una copia SQLite independiente dentro de `.state/` (directorio excluido de Git). La aplicación de prueba utiliza el frontend local 3002 y API 8001, mientras la instancia previa conserva su propia configuración. Antes de cualquier migración futura de una base de trabajo hay que acordar una ventana, verificar copia y restauración, y probar la migración en un clon. El ajuste `PORTIQ_SQLITE_PATH` permite apuntar deliberadamente a una base de desarrollo distinta.

`POST /api/v1/empresas/{id}/consulta-ruta/` requiere sesión, CSRF, membresía activa, rol editor/administrador y consentimiento explícito. El cuerpo contiene coordenadas, opción de ida/vuelta, proveedor y parámetros del vehículo cuando corresponda; no se mandan nombres de clientes, precios, casetas ni esperas. La respuesta no se almacena y lleva `Cache-Control: no-store`. El usuario transfiere el resultado al formulario, lo revisa y lo guarda explícitamente. La sesión y cookies existentes no se comparten con Streamlit. La etiqueta de procedencia es editable y no demuestra integridad del resultado.

El módulo `backend/portiq/settings_seguro.py` es una base de configuración externa que falla si faltan clave, hosts, orígenes HTTPS o una URL PostgreSQL; activa `DEBUG=False`, cookies seguras y redirección HTTPS. Dependencias adicionales: `backend/requirements-seguro.txt`. No se aplicó a la base local ni se conectó a PostgreSQL. `manage.py check --deploy` con credenciales ficticias reportó advertencias por la clave de prueba y por HSTS para subdominios/preload, que deben decidirse según el dominio. Antes de producción faltan pruebas reales de PostgreSQL y restauración, TLS y proxy, gestión de secretos, protección contra fuerza bruta, auditoría de accesos, controles de cuota entre máquinas y revisión de licencias. No usar datos reales ni desplegar.

Fuentes revisadas: [Django: lista de despliegue](https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/); [HERE: rutas de camión](https://docs.here.com/routing/docs/routing-v8-truck-routing), [cobertura](https://docs.here.com/routing/docs/routing-v8-truck-routing-coverage) y [OAuth](https://docs.here.com/identity-and-access-management/docs/how-to-authorize-with-oauth-20). HERE confirma que las condiciones dependen de la cuenta; no se proporcionó un token OAuth de HERE y no se verificaron sus permisos, cuota concreta, licencia de visualización ni precio contratado. Su [Base Plan](https://knowledge.here.com/csm_kb?id=public_kb_csm_details&number=KB0028268) se anuncia con umbrales y cobro por uso, pero sin un importe específico verificado para esta cuenta. La clave de HeiGIT es independiente. No se consulta HERE con esa clave.

Para casetas se verificó que la [SICT ofrece un portal de tarifas por vía](https://app.sct.gob.mx/sibuac_internet/ControllerUI?action=CmdSelTarifaRep1Data), sin acreditar una API, cobertura completa y licencia para unir automáticamente todos los tramos a la ruta. Se mantienen importes manuales. No se presentan datos de tráfico como observados ni se inventan mediciones de una transportista; véase [protocolo de validación](validacion-ruta.md).

**Ensayo de restauración SQLite:** se abrió la base local original en modo de solo lectura y se copió a memoria mediante la API de respaldo de SQLite. `PRAGMA integrity_check` devolvió `ok` y la huella del volcado lógico coincidió. Este ensayo no modifica el archivo original ni sustituye un respaldo externo, un simulacro de pérdida o una prueba de restauración de PostgreSQL.
