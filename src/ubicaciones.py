"""Búsqueda y rutas libres en HeiGIT: solicitudes explícitas, sin caché ni persistencia."""
from __future__ import annotations

import math
import os

import requests

GEOCODIFICAR = 'https://api.heigit.org/pelias/v1/search'
RUTAS = 'https://api.heigit.org/openrouteservice/v2/directions/driving-car/geojson'


class ServicioNoDisponible(Exception):
    """Error neutro que no revela dirección, coordenadas ni credenciales."""


def clave() -> str:
    token = os.getenv('HEIGIT_API_KEY', '').strip()
    if not token:
        raise ServicioNoDisponible('Falta configurar HEIGIT_API_KEY en el servidor.')
    return token


def validar_coordenada(lat, lon):
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError, OverflowError):
        raise ValueError('Coordenadas inválidas.') from None
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError('Coordenadas fuera de rango.')
    return lat, lon


def buscar(texto: str) -> list[dict]:
    texto = texto.strip()
    if not 3 <= len(texto) <= 200:
        raise ValueError('Escribe entre 3 y 200 caracteres.')
    from src.limites_rutas import limitar
    limitar('heigit_busqueda', 30)
    try:
        respuesta = requests.get(GEOCODIFICAR, headers={'Authorization': clave()},
                                 params={'text': texto, 'size': 5}, timeout=(5, 20),
                                 allow_redirects=False)
        if respuesta.status_code != 200:
            raise ServicioNoDisponible('Proveedor no disponible; verifica credenciales y cuota.')
        documento = respuesta.json()
        features = documento['features']
        if not isinstance(features, list):
            raise ValueError()
        encontrados = []
        for feature in features[:5]:
            props = feature['properties']
            lon, lat = feature['geometry']['coordinates'][:2]
            lat, lon = validar_coordenada(lat, lon)
            etiqueta = str(props.get('label') or props.get('name') or '').strip()
            if etiqueta:
                encontrados.append({'nombre': etiqueta[:300], 'lat': lat, 'lon': lon})
        return encontrados
    except ServicioNoDisponible:
        raise
    except (requests.RequestException, KeyError, ValueError, TypeError, IndexError, AttributeError):
        raise ServicioNoDisponible('La búsqueda no está disponible; intenta después o usa coordenadas.') from None


def ruta_libre(origen: dict, destino: dict, regreso: bool = False) -> dict:
    a = validar_coordenada(origen.get('lat'), origen.get('lon'))
    b = validar_coordenada(destino.get('lat'), destino.get('lon'))
    if a == b:
        raise ValueError('Selecciona puntos de origen y destino distintos.')
    puntos = [a, b, a] if regreso else [a, b]
    from src.limites_rutas import limitar
    limitar('heigit_rutas', 30)
    try:
        respuesta = requests.post(RUTAS, headers={'Authorization': clave(), 'Content-Type': 'application/json'},
                                  json={'coordinates': [[lon, lat] for lat, lon in puntos],
                                        'instructions': False}, timeout=(5, 30), allow_redirects=False)
        if respuesta.status_code != 200:
            raise ServicioNoDisponible('Proveedor no disponible; verifica credenciales y cuota.')
        feature = respuesta.json()['features'][0]
        resumen = feature['properties']['summary']
        distancia = float(resumen['distance']) / 1000
        segundos = float(resumen['duration'])
        geometria = feature['geometry']
        coords = geometria['coordinates']
        if geometria['type'] != 'LineString' or not 2 <= len(coords) <= 100000:
            raise ValueError()
        if not (math.isfinite(distancia) and 0 < distancia <= 6000 and math.isfinite(segundos) and segundos >= 0):
            raise ValueError()
        for punto in coords:
            validar_coordenada(punto[1], punto[0])
        return {'distancia_km': distancia, 'duracion_min': segundos / 60,
                'coordenadas': coords, 'regreso': regreso}
    except ServicioNoDisponible:
        raise
    except (requests.RequestException, KeyError, ValueError, TypeError, IndexError, AttributeError):
        raise ServicioNoDisponible('No se pudo calcular el recorrido. Puedes ingresar kilómetros manualmente.') from None
