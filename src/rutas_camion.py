"""Cliente de ruta HERE para pruebas: requiere OAuth Bearer y cuenta habilitada."""
import math
import os

import flexpolyline
import requests

from src.limites_rutas import limitar
from src.ubicaciones import ServicioNoDisponible, validar_coordenada

URL = 'https://router.hereapi.com/v8/routes'


def ruta_camion(origen, destino, vehiculo, regreso=False):
    a = validar_coordenada(origen.get('lat'), origen.get('lon'))
    b = validar_coordenada(destino.get('lat'), destino.get('lon'))
    if a == b:
        raise ValueError('Selecciona puntos distintos.')
    campos = {'altura_cm': ('height', 1000), 'ancho_cm': ('width', 1000),
              'largo_cm': ('length', 5000), 'peso_kg': ('currentWeight', 200000),
              'peso_bruto_kg': ('grossWeight', 200000), 'ejes': ('axleCount', 20)}
    valores = {}
    for clave, (parametro, maximo) in campos.items():
        valor = vehiculo.get(clave)
        if isinstance(valor, bool) or not isinstance(valor, int) or not 1 <= valor <= maximo:
            raise ValueError('Completa los datos del vehículo con enteros positivos en los rangos indicados.')
        valores[f'vehicle[{parametro}]'] = valor
    if vehiculo['peso_kg'] > vehiculo['peso_bruto_kg']:
        raise ValueError('El peso actual no puede superar el peso bruto máximo.')
    token = os.environ.get('HERE_ACCESS_TOKEN', '').strip()
    if not token:
        raise ServicioNoDisponible('Falta HERE_ACCESS_TOKEN OAuth en el servidor; usa ruta de automóvil o km manuales.')
    limitar('here_rutas', 10)
    params = {'transportMode': 'truck', 'origin': f'{a[0]},{a[1]}',
              'destination': f'{a[0]},{a[1]}' if regreso else f'{b[0]},{b[1]}',
              'return': 'polyline,summary', **valores}
    if regreso:
        params['via'] = f'{b[0]},{b[1]}'
    try:
        respuesta = requests.get(URL, params=params, headers={'Authorization': f'Bearer {token}'},
                                 timeout=(5, 30), allow_redirects=False)
        if respuesta.status_code != 200:
            raise ServicioNoDisponible('HERE no está disponible; revisa acceso, token y cuota.')
        ruta = respuesta.json()['routes'][0]
        tramos = ruta['sections']
        if not isinstance(tramos, list) or not tramos:
            raise ValueError()
        metros, segundos, coordenadas = 0, 0, []
        avisos = [str(aviso.get('code', 'aviso'))[:100] for aviso in ruta.get('notices', [])]
        for tramo in tramos:
            metros += float(tramo['summary']['length'])
            segundos += float(tramo['summary']['duration'])
            codificada = tramo['polyline']
            if not isinstance(codificada, str) or len(codificada) > 2000000:
                raise ValueError()
            for punto in flexpolyline.decode(codificada):
                lat, lon = validar_coordenada(punto[0], punto[1])
                coordenadas.append([lon, lat])
            for aviso in tramo.get('notices', []):
                avisos.append(str(aviso.get('code', 'aviso'))[:100])
        if not (math.isfinite(metros) and 0 < metros <= 6000000 and math.isfinite(segundos) and segundos >= 0
                and 2 <= len(coordenadas) <= 100000):
            raise ValueError()
        return {'distancia_km': metros / 1000, 'duracion_min': segundos / 60,
                'coordenadas': coordenadas, 'regreso': regreso, 'avisos': avisos,
                'proveedor': 'HERE Routing API', 'perfil': 'camión con parámetros introducidos'}
    except ServicioNoDisponible:
        raise
    except (requests.RequestException, ValueError, TypeError, KeyError, IndexError, AttributeError, StopIteration, OverflowError):
        raise ServicioNoDisponible('No se pudo calcular la ruta de camión; usa el respaldo manual.') from None
