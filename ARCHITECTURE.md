# Arquitectura

Hoy: captura externa - Bronce versionado - Pandera/cuarentena - Plata/Oro - Streamlit; el modelo SES se genera desde el notebook y el mapa usa DENUE/OSRM con límites documentados.

Destino: monolito modular Django/DRF con límites de dominio, PostgreSQL/PostGIS, trabajos asíncronos cuando se requieran y frontend independiente. El pipeline actual permanece como módulo de datos: no duplicar ni reescribir lógica financiera. Mantener entornos público y privado separados. Aislamiento por membresía y organización en cada consulta y escritura, pruebas de IDOR y roles antes de almacenar información real. SQLite puede usarse solo en desarrollo; aún no acredita PostGIS ni operación multiempresa.

La migración debe ser incremental: datos públicos de lectura y cálculos sin persistencia primero; autenticación y membresías después; operaciones privadas solo con aislamiento, auditoría y respaldo verificados. Integraciones deben declarar fecha, fuente, permisos y estado. No desplegar sin revisión.

## Avance local de Fase 1

`frontend/` usa Next.js y envía solicitudes al proxy local; `backend/` ofrece Django REST Framework para el último TEU observado y el escenario calculado por `src.negocio`. Se añadieron sesiones y persistencia SQLite para datos de prueba. La configuración está limitada al desarrollo; no contiene servidor de producción ni controles de producción. El frontend no sustituye Streamlit.

## Fase 1: operación local

Se añadieron usuarios Django, sesiones, protección CSRF, empresas, membresías con roles y registro de servicios en SQLite local. Cada consulta se filtra por membresía y empresa en el servidor; la interfaz `/operacion/` permite iniciar sesión, elegir empresa, registrar y consultar servicios. Las pruebas verifican accesos entre empresas, membresías inactivas, permisos de consulta y CSRF. No se ha evaluado la seguridad para producción. Eliminar un servicio está reservado al administrador mediante la API.
