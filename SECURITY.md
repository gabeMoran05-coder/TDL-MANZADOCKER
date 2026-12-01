# Seguridad y privacidad

Estado: prototipo académico, no apto para información empresarial real. No existe autenticación o aislamiento multiempresa probado en el observatorio actual. No publicar credenciales ni información de clientes; los escenarios Streamlit viven en sesión. El uso comercial de datos y privacidad requieren revisión profesional.

Amenazas prioritarias: exposición de secretos o datos por repositorio/logs, IDOR entre empresas, sesiones secuestradas, cambios no revisados, datos externos alterados y sobrescritura de capturas. Requerir autorización del servidor en cada objeto, CSRF, controles de sesión, límites de petición, auditoría, validación, pruebas cruzadas y copias restauradas antes de producción.

Pendientes documentados: fijar Actions por SHA; revisar protección de `main`; rotar token compartido; precisar licencia ASIPONA; validar privacidad del historial DENUE; análisis de dependencias y secretos. Ver `docs/E1/seguridad.md`; no se certifica cumplimiento OWASP ni legal.

La API y frontend nuevos usan configuración exclusivamente local; cuentan con sesión y persistencia para pruebas. El simulador no debe recibir datos confidenciales hasta contar con cifrado, sesión, controles y políticas revisados. El proxy solo apunta a `127.0.0.1` y el servidor se inicia en loopback. `npm audit --omit=dev` reportó cero vulnerabilidades el 25/11/2026; eso no equivale a una auditoría integral.

Avance local: sesiones Django, CSRF, membresías y filtrado por empresa para servicios, con pruebas de aislamiento. La base SQLite, clave local fija, falta de HTTPS, control contra fuerza bruta, registro de auditoría, gestión segura de secretos y revisión integral mantienen el entorno fuera de producción; usar exclusivamente datos de prueba. El observatorio Streamlit no comparte esta autenticación.

## Configuración externa y controles pendientes

`backend/portiq/settings_seguro.py` exige variables de entorno explícitas, PostgreSQL, HTTPS y cookies seguras; no es una certificación de producción. El entorno local continúa separado. El límite SQLite de proveedores coordina procesos en un solo equipo, no servidores distintos, y falla cerrado si no puede comprobarse. Faltan controles contra fuerza bruta por identidad e IP con almacenamiento compartido, auditoría de accesos y eventos sensibles, gestión/rotación de secretos, monitoreo y alertas, pruebas de restauración y revisión de privacidad y proveedores. No se registran deliberadamente claves ni cuerpos de consultas, pero la infraestructura y los proveedores pueden conservar metadatos; revisar sus políticas antes de usar datos privados.
