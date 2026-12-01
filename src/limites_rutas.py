"""Límite compartido entre procesos locales; no coordina máquinas distintas."""
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from src.ubicaciones import ServicioNoDisponible


def limitar(nombre, maximo, ventana=60):
    ruta = Path(os.environ.get('PORTIQ_RATE_LIMIT_DB', Path(__file__).resolve().parents[1] / '.state/limites.sqlite3'))
    ahora = time.time()
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(ruta, timeout=5, isolation_level=None)) as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS eventos (proveedor TEXT NOT NULL, instante REAL NOT NULL)')
            db.execute('DELETE FROM eventos WHERE instante <= ?', (ahora - ventana,))
            cantidad = db.execute('SELECT COUNT(*) FROM eventos WHERE proveedor = ?', (nombre,)).fetchone()[0]
            if cantidad >= maximo:
                db.execute('ROLLBACK')
                raise ServicioNoDisponible('Límite local de consultas alcanzado; espera un minuto.')
            db.execute('INSERT INTO eventos (proveedor, instante) VALUES (?, ?)', (nombre, ahora))
            db.execute('COMMIT')
    except ServicioNoDisponible:
        raise
    except (OSError, sqlite3.Error):
        raise ServicioNoDisponible('No se pudo comprobar el límite de consultas; intenta después.') from None
