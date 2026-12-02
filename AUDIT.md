# Auditoría técnica inicial - PortIQ

Revisión del repositorio en `1983b4e`, 25/11/2026. Observatorio Python/Streamlit; `extractores/` captura ASIPONA, Banxico y DENUE; `src/limpieza.py` normaliza, valida con Pandera y produce Plata/Oro y cuarentena; `src/e2.py` integra geografía y linaje; `laboratorio/E1_pronostico.ipynb` ajusta pronóstico; `tablero/` muestra datos y simulaciones; Actions programa captura y pruebas. Hay 93 pruebas reportadas en E3, no una auditoría completa de seguridad.

**Reutilizable:** captura, contratos, cuarentena, respaldo, linaje, pronóstico, geografía y cálculos del escenario. **Ausente:** cuentas, persistencia de operaciones, aislamiento empresarial, API y sitio comercial independiente. La simulación no acredita ahorros reales. Los modelos no predicen tiempos de espera.

**Riesgos:** licencias ASIPONA y uso comercial sin aclarar; histórico Git puede conservar detalles DENUE; datos de geoceldas suprimidas y ubicación no son demanda; ruta OSRM usa automóvil; GitHub Actions fijado por etiquetas, ramas sin protección confirmada y secretos compartidos requieren rotación; dependencias con rangos y sin lock integral; permisos, respaldo probado y políticas de retención multiempresa faltan. No se afirma explotación ni corrección sin evidencia. Ver `docs/E1/seguridad.md` y `docs/etica-datos.md`.

**Migración:** conservar pipeline y tablero; crear API modular paralela de solo lectura y cálculos existentes; agregar persistencia y aislamiento probado antes de aceptar datos privados; separar frontend, migrar rutas progresivamente y contrastar resultados. No modificar Bronce ni histórico. El prompt integral describe un objetivo de varias fases, no funcionalidades ya implantadas.
