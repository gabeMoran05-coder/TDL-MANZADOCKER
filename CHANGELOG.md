# Cambios

## PortIQ - avance local
- Auditoría, arquitectura, requisitos, diseño, seguridad y backlog iniciales.
- API local Django REST para el último dato portuario y escenario de capacidad y margen, reutilizando lógica existente.
- Frontend local Next.js con dato observado y simulador; no tiene cuentas ni persistencia.
- Sin despliegue ni modificaciones de datos históricos.

- Se agregó un espacio privado de prueba con sesiones, CSRF, membresías y servicios separados por empresa. Persistencia SQLite local, pruebas de autorización; aún no apto para producción.
