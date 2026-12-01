"""Pruebas del proveedor libre; no realizan solicitudes externas."""
import pytest
import requests

from src import ubicaciones as u


def test_busqueda_varias_y_sin_resultados(monkeypatch):
    monkeypatch.setenv('HEIGIT_API_KEY', 'test-secret')
    class Respuesta:
        status_code = 200
        def json(self):
            return {'features': [
                {'geometry': {'coordinates': [-104.3, 19.1]}, 'properties': {'label': 'A'}},
                {'geometry': {'coordinates': [-99.1, 19.4]}, 'properties': {'label': 'B'}},
            ]}
    def get(url, **kwargs):
        assert kwargs['headers']['Authorization'] == 'test-secret'
        assert kwargs['params']['size'] == 5
        assert kwargs['allow_redirects'] is False
        return Respuesta()
    monkeypatch.setattr(u.requests, 'get', get)
    assert [r['nombre'] for r in u.buscar('calle ejemplo')] == ['A', 'B']
    Respuesta.json = lambda self: {'features': []}
    assert u.buscar('sin resultados') == []


def test_clave_ausente_y_error_no_revela_datos(monkeypatch):
    monkeypatch.delenv('HEIGIT_API_KEY', raising=False)
    with pytest.raises(u.ServicioNoDisponible, match='HEIGIT_API_KEY'):
        u.buscar('una direccion')
    monkeypatch.setenv('HEIGIT_API_KEY', 'secreto')
    def fallo(*args, **kwargs):
        raise requests.ConnectionError('secreto y direccion privada')
    monkeypatch.setattr(u.requests, 'get', fallo)
    with pytest.raises(u.ServicioNoDisponible) as error:
        u.buscar('direccion privada')
    assert 'secreto' not in str(error.value) and 'direccion privada' not in str(error.value)


@pytest.mark.parametrize('lat,lon', [(91, 0), (0, 181), (float('nan'), 1), ('x', 0)])
def test_coordenadas_invalidas(lat, lon):
    with pytest.raises(ValueError):
        u.validar_coordenada(lat, lon)


def test_ruta_global_y_mismo_punto(monkeypatch):
    monkeypatch.setenv('HEIGIT_API_KEY', 'test-secret')
    a, b = {'lat': 19.05, 'lon': -104.3}, {'lat': 19.43, 'lon': -99.13}
    class Respuesta:
        status_code = 200
        def json(self):
            return {'features': [{'geometry': {'type': 'LineString', 'coordinates': [[-104.3, 19.05], [-99.13, 19.43]]},
                                  'properties': {'summary': {'distance': 750000, 'duration': 36000}}}]}
    def post(url, **kwargs):
        assert kwargs['json']['coordinates'] == [[-104.3, 19.05], [-99.13, 19.43], [-104.3, 19.05]]
        assert kwargs['allow_redirects'] is False
        return Respuesta()
    monkeypatch.setattr(u.requests, 'post', post)
    ruta = u.ruta_libre(a, b, regreso=True)
    assert ruta['distancia_km'] == 750 and ruta['duracion_min'] == 600
    with pytest.raises(ValueError, match='distintos'):
        u.ruta_libre(a, a)


def test_respuesta_de_ruta_invalida_no_inventa_resultado(monkeypatch):
    monkeypatch.setenv('HEIGIT_API_KEY', 'test-secret')
    class Respuesta:
        status_code = 200
        def json(self):
            return {'features': []}
    monkeypatch.setattr(u.requests, 'post', lambda *a, **kw: Respuesta())
    with pytest.raises(u.ServicioNoDisponible):
        u.ruta_libre({'lat': 19, 'lon': -104}, {'lat': 20, 'lon': -104})


def test_interfaz_busqueda_ruta_y_transferencia(monkeypatch):
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    import tablero.ubicaciones_libres as ui

    mapas = []
    def mapa_simulado(mapa, **kwargs):
        mapas.append(mapa)
        return {}
    monkeypatch.setattr(ui, 'st_folium', mapa_simulado)
    monkeypatch.setattr(ui, 'buscar', lambda texto: [
        {'nombre': 'A ' + texto, 'lat': 19.1, 'lon': -104.1},
        {'nombre': 'B ' + texto, 'lat': 19.2, 'lon': -104.2},
    ])
    monkeypatch.setattr(ui, 'ruta_libre', lambda a, b, regreso: {
        'distancia_km': 10, 'duracion_min': 20,
        'coordenadas': [[a['lon'], a['lat']], [b['lon'], b['lat']]], 'regreso': regreso,
    })
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'tablero/app.py'), default_timeout=30).run()
    next(c for c in app.checkbox if c.key == 'libre_mostrar_mapa').check()
    next(c for c in app.checkbox if c.key == 'libre_envio_busqueda').check()
    next(r for r in app.radio if r.key == 'libre_modo_Destino').set_value('Buscar dirección o establecimiento')
    app.run()
    next(x for x in app.text_input if x.key == 'libre_texto_Destino').set_value('empresa ejemplo')
    next(b for b in app.button if b.key == 'libre_buscar_Destino').click()
    app.run()
    assert not app.exception
    resultado = next(s for s in app.selectbox if s.key == 'libre_opcion_Destino')
    assert len(resultado.options) == 2
    resultado.set_value(1)
    app.run()
    next(c for c in app.checkbox if c.label.startswith('Confirmo los puntos')).check()
    app.run()
    next(b for b in app.button if b.label == 'Calcular ruta aproximada').click()
    app.run()
    assert not app.exception
    assert any('10.00 km' in s.value for s in app.success)
    assert any(any(type(x).__name__ == 'PolyLine' for x in m._children.values()) for m in mapas)
    next(n for n in app.number_input if n.label.startswith('Ubicaciones libres: costo por km')).set_value(20.0)
    next(n for n in app.number_input if n.key == 'negocio_horas').set_value(2.0)
    next(n for n in app.number_input if n.key == 'negocio_costo_hora').set_value(100.0)
    next(c for c in app.checkbox if c.key == 'libre_incluir_casetas').check()
    app.run()
    next(n for n in app.number_input if n.label.startswith('Ubicaciones libres: casetas')).set_value(30.0)
    app.run()
    assert any('430.00' in m.value for m in app.markdown)
    next(b for b in app.button if b.label == 'Usar costo libre sin esperas en el escenario mensual').click()
    app.run()
    assert not app.exception
    assert next(n for n in app.number_input if n.key == 'negocio_costo_variable').value == 230.0


def test_intercambio_conserva_ambas_coordenadas(monkeypatch):
    import tablero.ubicaciones_libres as ui

    class Estado:
        session_state = {}

    monkeypatch.setattr(ui, 'st', Estado)
    a = {'lat': 19.1, 'lon': -104.1}
    b = {'lat': 20.2, 'lon': -99.2}
    ui.intercambiar(a, b)
    assert Estado.session_state['libre_punto_Origen'] == (20.2, -99.2)
    assert Estado.session_state['libre_punto_Destino'] == (19.1, -104.1)
    assert Estado.session_state['libre_modo_Origen'] == 'Coordenadas o mapa'


def test_interfaz_kilometros_manuales_sin_clave(monkeypatch):
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    monkeypatch.delenv('HEIGIT_API_KEY', raising=False)
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'tablero/app.py'), default_timeout=30).run()
    next(r for r in app.radio if r.key == 'libre_distancia').set_value('Ingresar kilómetros manualmente')
    app.run()
    next(n for n in app.number_input if n.label == 'Ubicaciones libres: kilómetros totales manuales').set_value(12.0)
    app.run()
    next(n for n in app.number_input if n.label.startswith('Ubicaciones libres: costo por km')).set_value(10.0)
    app.run()
    assert not app.exception
    assert any('120.00' in m.value for m in app.markdown)



def test_camion_sin_token_conserva_respaldo_manual(monkeypatch):
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    monkeypatch.delenv('HERE_ACCESS_TOKEN', raising=False)
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'tablero/app.py'), default_timeout=30).run()
    next(r for r in app.radio if r.key == 'libre_distancia').set_value('Consultar ruta para camión')
    app.run()
    for clave, valor in {'altura_cm':400, 'ancho_cm':250, 'largo_cm':1800,
                         'peso_kg':30000, 'peso_bruto_kg':40000, 'ejes':5}.items():
        next(n for n in app.number_input if n.key == f'here_{clave}').set_value(valor)
    app.run()
    next(c for c in app.checkbox if c.label.startswith('Confirmo los puntos')).check()
    app.run()
    app.run()
    next(b for b in app.button if b.label == 'Calcular ruta aproximada').click()
    app.run()
    assert not app.exception
    assert any('HERE_ACCESS_TOKEN' in w.value for w in app.warning)
    next(r for r in app.radio if r.key == 'libre_distancia').set_value('Ingresar kilómetros manualmente')
    app.run()
    assert any(n.label == 'Ubicaciones libres: kilómetros totales manuales' for n in app.number_input)
