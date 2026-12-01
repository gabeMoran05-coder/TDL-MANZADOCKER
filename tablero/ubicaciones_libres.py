"""Selector de ubicaciones libres y calculadora; datos de interacción solo en sesión."""
from __future__ import annotations

import hashlib
import html
import json
from datetime import datetime, timezone

import folium
import streamlit as st
from streamlit_folium import st_folium

from src.rutas import costear
from src.rutas_camion import ruta_camion
from src.ubicaciones import ServicioNoDisponible, buscar, ruta_libre, validar_coordenada
from tablero.logistica import aplicar_costo


def selector(tipo, catalogo):
    opciones = ['Catálogo', 'Buscar dirección o establecimiento', 'Coordenadas o mapa']
    modo = st.radio(f'{tipo}: método de selección', opciones, key=f'libre_modo_{tipo}', horizontal=True)
    if modo == opciones[0]:
        ids = list(range(len(catalogo)))
        indice = st.selectbox(f'{tipo}: ubicación del catálogo', ids,
                              format_func=lambda i: catalogo[i]['nombre'], key=f'libre_catalogo_{tipo}',
                              index=0 if tipo == 'Origen' else min(1, len(ids)-1))
        r = catalogo[indice]
        return {'nombre': r['nombre'], 'lat': r['lat'], 'lon': r['lon']}
    if modo == opciones[1]:
        consulta = st.text_input(f'{tipo}: dirección o nombre', key=f'libre_texto_{tipo}', max_chars=200)
        if st.button(f'Buscar {tipo.lower()}', key=f'libre_buscar_{tipo}'):
            st.session_state.pop(f'libre_resultados_{tipo}', None)
            if not st.session_state.get('libre_envio_busqueda'):
                st.warning('Confirma primero el envío de la búsqueda al proveedor.')
            else:
                try:
                    resultados = buscar(consulta)
                    st.session_state[f'libre_resultados_{tipo}'] = (consulta, resultados)
                except (ValueError, ServicioNoDisponible) as error:
                    st.warning(str(error))
        anterior = st.session_state.get(f'libre_resultados_{tipo}')
        if anterior and anterior[0] == consulta:
            candidatos = anterior[1]
            if not candidatos:
                st.info('Sin coincidencias. Prueba otra dirección, coordenadas o kilómetros manuales.')
            else:
                indice = st.selectbox(f'{tipo}: confirma una coincidencia', range(len(candidatos)),
                                      format_func=lambda i: candidatos[i]['nombre'], key=f'libre_opcion_{tipo}')
                return candidatos[indice]
        return None
    lat_inicial, lon_inicial = st.session_state.get(f'libre_punto_{tipo}', (19.052, -104.315))
    version = st.session_state.get(f'libre_version_{tipo}', 0)
    lat = st.number_input(f'{tipo}: latitud', min_value=-90.0, max_value=90.0, value=float(lat_inicial),
                          format='%.6f', key=f'libre_lat_{tipo}_{version}')
    lon = st.number_input(f'{tipo}: longitud', min_value=-180.0, max_value=180.0, value=float(lon_inicial),
                          format='%.6f', key=f'libre_lon_{tipo}_{version}')
    return {'nombre': f'{tipo} por coordenadas', 'lat': lat, 'lon': lon}


def intercambiar(a, b):
    st.session_state['libre_modo_Origen'] = 'Coordenadas o mapa'
    st.session_state['libre_modo_Destino'] = 'Coordenadas o mapa'
    for tipo, punto in [('Origen', b), ('Destino', a)]:
        st.session_state[f'libre_punto_{tipo}'] = (punto['lat'], punto['lon'])
        st.session_state[f'libre_version_{tipo}'] = st.session_state.get(f'libre_version_{tipo}', 0) + 1


def mostrar_libre(catalogo):
    st.markdown('### Ubicaciones libres')
    st.caption('Busca un lugar, usa coordenadas o selecciónalo en el mapa. La búsqueda envía el texto '
               'a HeiGIT; la ruta envía las coordenadas a HeiGIT. No envíes información personal o confidencial. '
               'El mapa carga teselas de OpenStreetMap y expone tu dirección IP al proveedor de mapas.')
    st.checkbox('Acepto enviar el texto de las búsquedas a HeiGIT', key='libre_envio_busqueda')
    st.caption('Búsqueda y ruta: © openrouteservice.org by HeiGIT | Datos del mapa © colaboradores de OpenStreetMap.')
    a_col, b_col = st.columns(2)
    with a_col:
        a = selector('Origen', catalogo)
    with b_col:
        b = selector('Destino', catalogo)
    modo_distancia = st.radio('Ubicaciones libres: distancia', ['Consultar ruta aproximada', 'Consultar ruta para camión', 'Ingresar kilómetros manualmente'], key='libre_distancia')
    vehiculo = None
    if modo_distancia == 'Consultar ruta para camión':
        st.caption('HERE requiere token OAuth y envía los parámetros del vehículo y las coordenadas. '
                   'No incluye materiales peligrosos ni garantiza restricciones completas. Datos de ruta © HERE; '
                   'la cartografía base procede de OpenStreetMap. Verifica la licencia de tu cuenta.')
        columnas = st.columns(3)
        vehiculo = {}
        for columna, clave, etiqueta, maximo in [
            (columnas[0], 'altura_cm', 'Altura total (cm)', 1000),
            (columnas[1], 'ancho_cm', 'Ancho total (cm)', 1000),
            (columnas[2], 'largo_cm', 'Largo total (cm)', 5000),
            (columnas[0], 'peso_kg', 'Peso actual con carga (kg)', 200000),
            (columnas[1], 'peso_bruto_kg', 'Peso bruto máximo (kg)', 200000),
            (columnas[2], 'ejes', 'Número total de ejes', 20),
        ]:
            vehiculo[clave] = columna.number_input(etiqueta, min_value=1, max_value=maximo, value=None, key=f'here_{clave}')
    mapa_estado = None
    if st.checkbox('Mostrar mapa interactivo (conecta con OpenStreetMap)', key='libre_mostrar_mapa'):
        centro = [a['lat'], a['lon']] if a else [19.052, -104.315]
        mapa = folium.Map(location=centro, zoom_start=11, tiles='OpenStreetMap')
        for punto, color in [(a, 'blue'), (b, 'red')]:
            if punto:
                folium.Marker([punto['lat'], punto['lon']], tooltip=html.escape(punto['nombre']),
                              icon=folium.Icon(color=color)).add_to(mapa)
        actual = st.session_state.get('libre_ruta')
        if modo_distancia != 'Ingresar kilómetros manualmente' and actual and a and b and actual['firma'] == firma(a, b, st.session_state.get('libre_regreso', False), modo_distancia, vehiculo):
            linea = [[lat, lon] for lon, lat in actual['ruta']['coordenadas']]
            folium.PolyLine(linea, color='#2563eb', weight=5).add_to(mapa)
            mapa.fit_bounds([[min(p[0] for p in linea), min(p[1] for p in linea)],
                             [max(p[0] for p in linea), max(p[1] for p in linea)]])
        mapa_estado = st_folium(mapa, height=340, use_container_width=True, key='libre_mapa',
                               returned_objects=['last_clicked'])
    click = mapa_estado.get('last_clicked') if mapa_estado else None
    st.caption('Haz clic en el mapa y asigna el punto a un campo configurado como «Coordenadas o mapa».')
    c1, c2 = st.columns(2)
    for col, tipo in [(c1, 'Origen'), (c2, 'Destino')]:
        with col:
            if st.button(f'Usar punto del mapa como {tipo.lower()}', disabled=not click,
                         key=f'libre_usar_mapa_{tipo}'):
                if st.session_state.get(f'libre_modo_{tipo}') != 'Coordenadas o mapa':
                    st.warning(f'Cambia {tipo.lower()} a «Coordenadas o mapa».')
                else:
                    st.session_state[f'libre_punto_{tipo}'] = validar_coordenada(click['lat'], click['lng'])
                    st.session_state[f'libre_version_{tipo}'] = st.session_state.get(f'libre_version_{tipo}', 0) + 1
                    st.rerun()
    if a and b:
        st.write(f"Origen: {a['nombre']} ({a['lat']:.6f}, {a['lon']:.6f})")
        st.write(f"Destino: {b['nombre']} ({b['lat']:.6f}, {b['lon']:.6f})")
    st.button('Intercambiar origen y destino', disabled=not (a and b),
              on_click=intercambiar, args=(a, b))
    regreso = st.checkbox('Incluir regreso para ubicaciones libres', key='libre_regreso')
    identificador = firma(a, b, regreso, modo_distancia, vehiculo) if a and b else None
    if modo_distancia != 'Ingresar kilómetros manualmente':
        proveedor = 'HERE' if vehiculo is not None else 'HeiGIT'
        verificado = st.checkbox(f'Confirmo los puntos y acepto enviar las coordenadas y, si aplica, el vehículo a {proveedor}',
                                 key=f'libre_confirmado_{identificador}', disabled=not identificador)
        completo = vehiculo is None or all(v is not None for v in vehiculo.values())
        if st.button('Calcular ruta aproximada', disabled=not (a and b and verificado and completo)):
            st.session_state.pop('libre_ruta', None)
            try:
                r = ruta_camion(a, b, vehiculo, regreso) if vehiculo is not None else ruta_libre(a, b, regreso)
                r['fecha_consulta_utc'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                st.session_state['libre_ruta'] = {'firma': identificador, 'ruta': r}
                st.rerun()
            except (ServicioNoDisponible, ValueError) as error:
                st.warning(str(error))
        if vehiculo is None:
            st.caption('Perfil automóvil, no validado para tractocamión. No incluye tráfico en tiempo real, '
                       'casetas, restricciones de carga, acceso autorizado ni tiempo de espera.')
        else:
            st.warning('HERE considera los parámetros enviados según sus datos disponibles; verifica las restricciones, '
                       'avisos y accesos antes de circular. No incluye casetas ni espera. Tráfico no confirmado.')
        actual = st.session_state.get('libre_ruta')
        if not actual or actual['firma'] != identificador:
            return
        ruta = actual['ruta']
        if not st.session_state.get('libre_mostrar_mapa'):
            st.info('Activa el mapa interactivo para ver el recorrido.')
        st.success(f"Distancia aproximada: {ruta['distancia_km']:.2f} km · duración estimada: {ruta['duracion_min']:.0f} min")
        if vehiculo is None:
            st.caption(f"HeiGIT/openrouteservice · automóvil · consulta UTC {ruta['fecha_consulta_utc']}")
        else:
            st.caption(f"HERE · camión con parámetros introducidos · consulta UTC {ruta['fecha_consulta_utc']}")
            if ruta['avisos']:
                st.warning('Avisos del proveedor: ' + ', '.join(ruta['avisos']))
    else:
        km_manual = st.number_input('Ubicaciones libres: kilómetros totales manuales', min_value=0.1, value=None, help='Incluye el regreso en el total si corresponde.')
        if km_manual is None:
            st.info('Ingresa los kilómetros totales del servicio para estimar costos.')
            return
        ruta = {'distancia_km': km_manual}
        st.caption('Distancia ingresada por el usuario; no se ha calculado ni verificado con un proveedor.')
    x, y = st.columns(2)
    costo = x.number_input('Ubicaciones libres: costo por km (MXN, sin espera)', min_value=0.0, value=None)
    extras = y.number_input('Ubicaciones libres: otros costos (MXN)', min_value=0.0, value=0.0)
    incluir_casetas = st.checkbox('Ubicaciones libres: agregar casetas manualmente', key='libre_incluir_casetas')
    casetas = st.number_input('Ubicaciones libres: casetas estimadas manualmente (MXN)', min_value=0.0, value=None,
                             help='No incluyas este importe en otros costos.') if incluir_casetas else 0.0
    if not incluir_casetas:
        st.caption('La estimación no incluye casetas; su importe es desconocido.')
    elif casetas is None:
        st.info('Ingresa el importe manual de casetas para calcular el costo.')
    st.caption('La espera y el ingreso se toman del escenario mensual. Si los ingresas arriba, '
               'el margen los incorpora una vez; los costos son estimados, no costos reales.')
    if costo is not None and casetas is not None:
        res = costear(ruta['distancia_km'], costo, extras + casetas, st.session_state.get('negocio_horas'),
                      st.session_state.get('negocio_costo_hora'), st.session_state.get('negocio_tarifa'))
        st.write(f"Costo estimado sin espera: ${res['costo_sin_esperas']:,.2f} MXN")
        if res['costo_con_espera'] is not None:
            st.write(f"Costo estimado con espera: ${res['costo_con_espera']:,.2f} MXN")
        if res['margen_contribucion'] is not None:
            st.write(f"Margen antes de costos fijos: ${res['margen_contribucion']:,.2f} MXN")
        st.button('Usar costo libre sin esperas en el escenario mensual', on_click=aplicar_costo,
                  args=(res['costo_sin_esperas'],))


def firma(a, b, regreso, modo, vehiculo):
    contenido = json.dumps([[a['lat'], a['lon']], [b['lat'], b['lon']], regreso, modo, vehiculo], sort_keys=True)
    return hashlib.sha256(contenido.encode()).hexdigest()[:16]
