import flexpolyline
import pytest

from src import limites_rutas, rutas_camion
from src.ubicaciones import ServicioNoDisponible

A = {'lat': 19.05, 'lon': -104.3}
B = {'lat': 19.1, 'lon': -104.2}
V = {'altura_cm': 400, 'ancho_cm': 250, 'largo_cm': 1800,
     'peso_kg': 30000, 'peso_bruto_kg': 40000, 'ejes': 5}


def test_camion_parametros_y_avisos(monkeypatch):
    monkeypatch.setenv('HERE_ACCESS_TOKEN', 'secreto-prueba')
    monkeypatch.setattr(rutas_camion, 'limitar', lambda *a: None)
    class Respuesta:
        status_code = 200
        def json(self):
            return {'routes': [{'sections': [{'summary': {'length': 12000, 'duration': 600},
                    'polyline': flexpolyline.encode([(19.05,-104.3), (19.1,-104.2)]),
                    'notices': [{'code':'violatedVehicleRestriction'}]}]}]}
    def get(url, **kwargs):
        assert url == rutas_camion.URL and 'secreto' not in url
        assert kwargs['headers']['Authorization'] == 'Bearer secreto-prueba'
        assert kwargs['params']['vehicle[height]'] == 400
        assert kwargs['params']['vehicle[axleCount]'] == 5
        assert kwargs['params']['via'] == '19.1,-104.2'
        assert kwargs['allow_redirects'] is False
        return Respuesta()
    monkeypatch.setattr(rutas_camion.requests, 'get', get)
    resultado = rutas_camion.ruta_camion(A, B, V, regreso=True)
    assert resultado['distancia_km'] == 12
    assert resultado['avisos'] == ['violatedVehicleRestriction']
    assert resultado['coordenadas'][0] == [-104.3, 19.05]


def test_camion_error_clave_restricciones_y_proveedor(monkeypatch):
    monkeypatch.delenv('HERE_ACCESS_TOKEN', raising=False)
    with pytest.raises(ServicioNoDisponible, match='HERE_ACCESS_TOKEN'):
        rutas_camion.ruta_camion(A, B, V)
    with pytest.raises(ValueError):
        rutas_camion.ruta_camion(A, A, V)
    with pytest.raises(ValueError):
        rutas_camion.ruta_camion(A, B, {**V, 'peso_kg': 50000})
    monkeypatch.setenv('HERE_ACCESS_TOKEN', 'secreto')
    monkeypatch.setattr(rutas_camion, 'limitar', lambda *a: None)
    class Respuesta:
        status_code = 429
    monkeypatch.setattr(rutas_camion.requests, 'get', lambda *a, **kw: Respuesta())
    with pytest.raises(ServicioNoDisponible) as error:
        rutas_camion.ruta_camion(A, B, V)
    assert 'secreto' not in str(error.value)


def test_limite_sin_guardar_consultas(monkeypatch, tmp_path):
    monkeypatch.setenv('PORTIQ_RATE_LIMIT_DB', str(tmp_path / 'limites.sqlite3'))
    monkeypatch.setattr(limites_rutas.time, 'time', lambda: 100)
    limites_rutas.limitar('prueba', 1)
    with pytest.raises(ServicioNoDisponible):
        limites_rutas.limitar('prueba', 1)
    monkeypatch.setattr(limites_rutas.time, 'time', lambda: 161)
    limites_rutas.limitar('prueba', 1)


def test_limite_compartido_entre_procesos(tmp_path):
    import os
    import subprocess
    import sys

    entorno = os.environ.copy()
    entorno['PORTIQ_RATE_LIMIT_DB'] = str(tmp_path / 'compartido.sqlite3')
    codigo = ("from src.limites_rutas import limitar; "
              "limitar('concurrencia', 1)")
    procesos = [subprocess.Popen([sys.executable, '-c', codigo], env=entorno,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for _ in range(3)]
    codigos = [p.wait(timeout=30) for p in procesos]
    assert codigos.count(0) == 1
