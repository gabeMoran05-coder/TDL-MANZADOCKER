"""Cliente local para la API SAKBÉ de INEGI; nunca persiste consultas ni credenciales."""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone

import requests

from src.ubicaciones import ServicioNoDisponible, validar_coordenada

BASE = 'https://gaia.inegi.org.mx/sakbe_v3.1/'


def _post(metodo, parametros):
    token = os.environ.get('INEGI_SAKBE_TOKEN', '').strip()
    if not token:
        raise ServicioNoDisponible('Falta configurar INEGI_SAKBE_TOKEN en el servidor.')
    from src.limites_rutas import limitar
    limitar('sakbe', 15)
    try:
        r = requests.post(BASE + metodo, data={**parametros, 'type': 'json', 'key': token},
                          timeout=(8, 60), allow_redirects=False)
        if r.status_code != 200:
            raise ServicioNoDisponible('INEGI no está disponible o no aceptó la credencial.')
        doc = r.json()
        if not isinstance(doc, dict) or doc.get('response', {}).get('success') is not True:
            raise ServicioNoDisponible('INEGI no pudo resolver la consulta; intenta de nuevo.')
        return doc['data']
    except ServicioNoDisponible:
        raise
    except requests.Timeout:
        raise ServicioNoDisponible('INEGI tardó demasiado en responder; vuelve a intentarlo o usa kilómetros manuales.') from None
    except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError):
        raise ServicioNoDisponible('No se pudo consultar INEGI; prueba más tarde.') from None


def buscar_destinos(texto):
    texto = texto.strip()
    if not 3 <= len(texto) <= 150:
        raise ValueError('Escribe entre 3 y 150 caracteres.')
    datos = _post('buscadestino', {'buscar': texto, 'num': 10, 'proj': 'GRS80'})
    if not isinstance(datos, list):
        raise ServicioNoDisponible('INEGI devolvió una respuesta de búsqueda inválida.')
    resultado = []
    for fila in datos[:10]:
        try:
            ident = int(fila['id_dest'])
            nombre = str(fila['nombre']).strip()
            geo = json.loads(fila['geojson']) if isinstance(fila['geojson'], str) else fila['geojson']
            lon, lat = geo['coordinates'][:2]
            validar_coordenada(lat, lon)
            if ident <= 0 or not nombre or geo['type'] != 'Point':
                raise ValueError()
            resultado.append({'id': ident, 'nombre': nombre[:250], 'lat': float(lat), 'lon': float(lon)})
        except (ValueError, TypeError, KeyError, IndexError, OverflowError):
            raise ServicioNoDisponible('INEGI devolvió una ubicación inválida.') from None
    return resultado


def ruta(origen, destino, vehiculo, preferencia):
    if not isinstance(origen, int) or not isinstance(destino, int) or min(origen, destino) <= 0 or origen == destino:
        raise ValueError('Selecciona dos destinos diferentes.')
    if vehiculo not in range(13) or preferencia not in ('optima', 'cuota', 'libre'):
        raise ValueError('Configuración de ruta inválida.')
    p = {'dest_i': origen, 'dest_f': destino, 'v': vehiculo, 'e': 0, 'proj': 'GRS80'}
    data = _post(preferencia, p)
    try:
        km, minutos, costo = float(data['long_km']), float(data['tiempo_min']), float(data['costo_caseta'])
        if not all(math.isfinite(v) for v in (km, minutos, costo)) or not (0 < km <= 10000 and minutos >= 0 and costo >= 0):
            raise ValueError()
        geo = json.loads(data['geojson']) if isinstance(data['geojson'], str) else data['geojson']
        lineas = [geo['coordinates']] if geo['type'] == 'LineString' else geo['coordinates'] if geo['type'] == 'MultiLineString' else []
        if not lineas or sum(len(x) for x in lineas) > 100000:
            raise ValueError()
        for linea in lineas:
            if len(linea) < 2:
                raise ValueError()
            for lon, lat, *_ in linea:
                validar_coordenada(lat, lon)
    except (ValueError, TypeError, KeyError, OverflowError, AttributeError):
        raise ServicioNoDisponible('INEGI devolvió una ruta o tarifa inválida.') from None
    return {'km': km, 'minutos': minutos, 'casetas': costo, 'lineas': lineas,
            'advertencia': str(data.get('advertencia') or '')[:1000],
            'fecha': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}


def detalle(origen, destino, vehiculo, preferencia):
    if not isinstance(origen, int) or not isinstance(destino, int) or min(origen, destino) <= 0 or origen == destino:
        raise ValueError('Selecciona dos destinos diferentes.')
    if vehiculo not in range(13) or preferencia not in ('optima', 'cuota', 'libre'):
        raise ValueError('Configuración de ruta inválida.')
    sufijo = {'optima': 'o', 'cuota': 'c', 'libre': 'l'}[preferencia]
    datos = _post('detalle_' + sufijo, {'dest_i': origen, 'dest_f': destino, 'v': vehiculo, 'e': 0, 'proj': 'GRS80'})
    if not isinstance(datos, list) or len(datos) > 50000:
        raise ServicioNoDisponible('INEGI devolvió un detalle inválido.')
    casetas = []
    try:
        for fila in datos:
            valor = float(fila['costo_caseta'])
            if not math.isfinite(valor) or valor < 0:
                raise ValueError()
            if fila.get('punto_caseta') or valor > 0:
                casetas.append({'tramo': str(fila.get('direccion') or 'Caseta sin nombre')[:250], 'importe': valor})
    except (TypeError, KeyError, ValueError):
        raise ServicioNoDisponible('INEGI devolvió un detalle de casetas inválido.') from None
    return casetas
