# API local de PortIQ

Configuración de desarrollo local, sin HTTPS ni endurecimiento de producción. No utilizar datos empresariales reales.

- `GET /api/v1/observatorio/`: último periodo y TEU observado de ASIPONA; 503 si no hay datos válidos.
- `POST /api/v1/escenarios/`: escenario sin persistencia. Campos obligatorios: `solicitados`, `capacidad`, `tarifa`, `costo_variable`, `horas_espera`, `costo_hora`, `costos_fijos`, `suscripcion`.
- `GET /api/v1/csrf/`: entrega token y cookie para las operaciones autenticadas.
- `POST /api/v1/sesion/`: recibe `usuario` y `password`, requiere cabecera `X-CSRFToken` y cookie CSRF; establece cookie de sesión. Al iniciar sesión se debe solicitar un token nuevo.
- `POST /api/v1/sesion/cerrar/`: cierra sesión con CSRF.
- `GET /api/v1/empresas/`: empresas con membresía activa del usuario.
- `GET/POST /api/v1/empresas/{id}/servicios/`: consulta hasta 100 servicios o registra uno para la empresa autorizada.
- `GET/PATCH/DELETE /api/v1/empresas/{id}/servicios/{servicio_id}/`: alcance por empresa y objeto; DELETE solo administrador, PATCH administrador o editor. El rol consulta solo lee.

Las operaciones privadas exigen sesión y verifican membresía activa en el servidor; identificadores ajenos devuelven 404. Campos del servicio: `fecha`, `referencia`, `ingreso_mxn` y `costo_mxn`. Margen directo: ingreso menos costo directo, no incluye costos fijos. Persistencia SQLite local. API OpenAPI, paginación completa, protección contra fuerza bruta, registros de auditoría, recuperación de contraseña y entorno seguro de producción siguen pendientes.

## Ubicaciones y cotizaciones de desarrollo

- `GET/POST /api/v1/empresas/{empresa_id}/ubicaciones/` y `GET/PATCH .../ubicaciones/{id}/`.
- `GET/POST /api/v1/empresas/{empresa_id}/cotizaciones/` y `GET/PATCH .../cotizaciones/{id}/`.
- `POST .../cotizaciones/{id}/duplicar/` crea un borrador nuevo; `GET .../cotizaciones/{id}/exportar/` descarga CSV con protección básica contra fórmulas.

Requieren sesión y membresía activa; escrituras con CSRF y rol editor o administrador. Las listas están limitadas a 100 filas sin paginación adicional. Los montos de casetas, otros costos y espera son entradas manuales, no tarifas verificadas. Costo sin espera = distancia × costo/km + casetas + otros; espera = horas × costo/hora; total = ambos, redondeados a centavos; margen = precio − total. No usar datos sensibles en el entorno local de pruebas.

## Consultar ruta desde una cotización

`POST /api/v1/empresas/{empresa_id}/consulta-ruta/` exige sesión, CSRF y membresía activa de editor o administrador. Recibe coordenadas de origen y destino, `modo` (`automovil` o `camion`), `regreso`, `acepto_envio` y, para camión, los seis parámetros del vehículo. El servidor envía al proveedor solo los puntos y parámetros necesarios; responde con distancia, duración, fecha, proveedor, perfil y advertencias sin almacenar la consulta. Casetas y espera no se incluyen. Devuelve 400 por datos inválidos, 404 para empresa ajena y 503 si el proveedor, la clave o el limitador fallan. La respuesta usa `Cache-Control: no-store`.

Cotización admite `fecha_consulta_utc`, `procedencia_distancia` y `advertencias_ruta` además de los campos anteriores. Los datos siguen siendo revisables y editables; no constituyen un sello de autenticidad del proveedor.
