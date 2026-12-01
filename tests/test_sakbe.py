"""Pruebas SAKBÉ con respuestas ficticias, sin red ni credenciales reales."""
import json

import pytest
import requests

from src import sakbe
from src.ubicaciones import ServicioNoDisponible


class Respuesta:
    status_code = 200

    def __init__(self, data):
        self.data = data

    def json(self):
        return {'response': {'success': True}, 'data': self.data}


@pytest.fixture(autouse=True)
def entorno(monkeypatch, tmp_path):
    monkeypatch.setenv('INEGI_SAKBE_TOKEN', 'token-ficticio')
    monkeypatch.setenv('PORTIQ_RATE_LIMIT_DB', str(tmp_path / 'limite.sqlite3'))


def test_busqueda_y_respuesta_vacia(monkeypatch):
    datos = [{'id_dest': 10, 'nombre': 'Colima ficticio', 'geojson': json.dumps({'type': 'Point', 'coordinates': [-104, 19]})},
             {'id_dest': 20, 'nombre': 'Colima 2', 'geojson': {'type': 'Point', 'coordinates': [-103, 19]}}]
    def post(url, **kwargs):
        assert kwargs['data']['key'] == 'token-ficticio'
        assert kwargs['data']['buscar'] == 'Colima'
        assert kwargs['allow_redirects'] is False
        assert 'token-ficticio' not in url
        return Respuesta(datos)
    monkeypatch.setattr(sakbe.requests, 'post', post)
    assert len(sakbe.buscar_destinos('Colima')) == 2
    datos.clear()
    assert sakbe.buscar_destinos('Colima') == []


def test_ruta_y_casetas(monkeypatch):
    def post(url, **kw):
        assert kw['data']['e'] == 0
        if url.endswith('detalle_c'):
            return Respuesta([{'direccion': 'Tramo ficticio', 'costo_caseta': 123, 'punto_caseta': '{}'}])
        return Respuesta({'long_km': 100, 'tiempo_min': 80, 'costo_caseta': 123,
                          'geojson': json.dumps({'type': 'MultiLineString', 'coordinates': [[[-104, 19], [-103, 20]]]})})
    monkeypatch.setattr(sakbe.requests, 'post', post)
    r = sakbe.ruta(10, 20, 5, 'cuota')
    assert (r['km'], r['casetas']) == (100, 123)
    assert sakbe.detalle(10, 20, 5, 'cuota')[0]['importe'] == 123


def test_clave_faltante_fallo_y_sin_filtrar_secreto(monkeypatch):
    monkeypatch.delenv('INEGI_SAKBE_TOKEN')
    with pytest.raises(ServicioNoDisponible, match='INEGI_SAKBE_TOKEN'):
        sakbe.buscar_destinos('Colima')
    monkeypatch.setenv('INEGI_SAKBE_TOKEN', 'secreto')
    def fallo(*args, **kwargs):
        raise requests.ConnectionError('secreto y dirección')
    monkeypatch.setattr(sakbe.requests, 'post', fallo)
    with pytest.raises(ServicioNoDisponible) as exc:
        sakbe.buscar_destinos('Colima')
    assert 'secreto' not in str(exc.value)


def test_entradas_y_respuestas_invalidas(monkeypatch):
    with pytest.raises(ValueError):
        sakbe.ruta(10, 10, 1, 'cuota')
    with pytest.raises(ValueError):
        sakbe.ruta(10, 20, 99, 'cuota')
    monkeypatch.setattr(sakbe.requests, 'post', lambda *a, **k: Respuesta(
        [{'id_dest': 1, 'nombre': 'X', 'geojson': {'type': 'Point', 'coordinates': [999, 19]}}]))
    with pytest.raises(ServicioNoDisponible):
        sakbe.buscar_destinos('Colima')
    monkeypatch.setattr(sakbe.requests, 'post', lambda *a, **k: Respuesta(
        {'long_km': 10, 'tiempo_min': 3, 'costo_caseta': -1, 'geojson': {}}))
    with pytest.raises(ServicioNoDisponible):
        sakbe.ruta(10, 20, 1, 'cuota')
