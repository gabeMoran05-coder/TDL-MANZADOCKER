"""Consulta explícita de localidades y casetas SAKBÉ en la sesión actual."""
import html

import folium
import streamlit as st
from streamlit_folium import st_folium

from src import sakbe
from src.rutas import costear
from src.ubicaciones import ServicioNoDisponible
from tablero.logistica import aplicar_costo


def _seleccionar(tipo):
    texto = st.text_input(f'{tipo}: localidad o sitio INEGI', key=f'sakbe_texto_{tipo}', max_chars=150)
    if st.button(f'Buscar {tipo.lower()} en INEGI', key=f'sakbe_buscar_{tipo}'):
        st.session_state.pop(f'sakbe_encontrados_{tipo}', None)
        if not st.session_state.get('sakbe_acepto'):
            st.warning('Acepta primero enviar la búsqueda a INEGI.')
        else:
            try:
                with st.spinner('Buscando en INEGI…'):
                    st.session_state[f'sakbe_encontrados_{tipo}'] = (texto, sakbe.buscar_destinos(texto))
            except (ValueError, ServicioNoDisponible) as error:
                st.warning(str(error))
    encontrados = st.session_state.get(f'sakbe_encontrados_{tipo}')
    if not encontrados or encontrados[0] != texto:
        return None
    if not encontrados[1]:
        st.info('INEGI no encontró coincidencias. Prueba otra localidad o usa kilómetros manuales.')
        return None
    i = st.selectbox(f'{tipo}: selecciona la coincidencia correcta', range(len(encontrados[1])),
                     format_func=lambda n: encontrados[1][n]['nombre'], key=f'sakbe_seleccion_{tipo}')
    return encontrados[1][i]


def mostrar_sakbe():
    st.markdown('### Rutas y casetas de INEGI · SAKBÉ')
    st.caption('Busca localidades o sitios registrados en la Red Nacional de Caminos. Se envían a INEGI '
               'los nombres buscados, identificadores de destino y categoría de vehículo. No envíes datos confidenciales.')
    st.checkbox('Acepto compartir estas consultas con INEGI', key='sakbe_acepto')
    izq, der = st.columns(2)
    with izq:
        a = _seleccionar('Origen')
    with der:
        b = _seleccionar('Destino')
    vehiculos = {1: 'Automóvil', **{i + 3: f'Camión de {i} ejes' for i in range(2, 10)}}
    vehiculo = st.selectbox('Categoría vehicular para peajes', list(vehiculos), format_func=vehiculos.get, key='sakbe_vehiculo')
    preferencias = {'optima': 'Sugerida', 'cuota': 'Preferentemente de cuota', 'libre': 'Preferentemente libre'}
    preferencia = st.selectbox('Tipo de recorrido', list(preferencias), format_func=preferencias.get, key='sakbe_preferencia')
    st.caption('Sin ejes excedentes. La categoría sirve para estimar tarifas; no valida peso, dimensiones ni acceso para carga.')
    firma = (a['id'], b['id'], vehiculo, preferencia) if a and b else None
    if a and b:
        st.write(f"Confirma: {a['nombre']} → {b['nombre']}")
    if st.button('Consultar ruta y casetas INEGI', disabled=not (firma and st.session_state.get('sakbe_acepto'))):
        st.session_state.pop('sakbe_resultado', None)
        try:
            with st.spinner('Consultando la ruta y las casetas. INEGI puede tardar hasta un minuto por consulta…'):
                resultado = sakbe.ruta(*firma)
                try:
                    resultado['detalle'] = sakbe.detalle(*firma)
                    resultado['detalle_error'] = False
                except ServicioNoDisponible:
                    resultado['detalle'] = []
                    resultado['detalle_error'] = True
            st.session_state['sakbe_resultado'] = (firma, resultado)
        except (ValueError, ServicioNoDisponible) as error:
            st.warning(str(error))
    guardado = st.session_state.get('sakbe_resultado')
    if not guardado or guardado[0] != firma:
        st.info('Si no tienes acceso a INEGI, usa el comparador de ubicaciones libres o captura kilómetros y casetas manualmente.')
        return
    r = guardado[1]
    st.success(f"Distancia: {r['km']:,.2f} km · duración estimada: {r['minutos']:,.0f} min · casetas: ${r['casetas']:,.2f} MXN")
    st.caption(f"Fuente: INEGI, SAKBÉ · {vehiculos[vehiculo]} · consulta {r['fecha']}. Solo ida.")
    st.warning('Las tarifas pueden estar desactualizadas o diferir del cobro real. No se garantiza cobertura total. '
               'La duración supone condiciones óptimas y no incluye tráfico ni esperas. Verifica la ruta para carga.')
    if r['advertencia']:
        st.warning('Aviso INEGI: ' + r['advertencia'])
    if r['detalle_error']:
        st.info('No se pudo obtener el detalle de casetas; se muestra únicamente el total proporcionado por INEGI.')
    elif r['detalle']:
        st.dataframe(r['detalle'], hide_index=True, width='stretch')
    else:
        st.caption('INEGI no devolvió casetas identificadas en el detalle de este recorrido.')
    if st.checkbox('Mostrar ruta de INEGI en el mapa', key='sakbe_mapa'):
        mapa = folium.Map(location=[a['lat'], a['lon']], zoom_start=6, tiles='OpenStreetMap')
        for punto in (a, b):
            folium.Marker([punto['lat'], punto['lon']], tooltip=html.escape(punto['nombre'])).add_to(mapa)
        for linea in r['lineas']:
            folium.PolyLine([[p[1], p[0]] for p in linea], color='#2563eb', weight=5).add_to(mapa)
        mapa.fit_bounds([[a['lat'], a['lon']], [b['lat'], b['lon']]])
        st_folium(mapa, height=340, use_container_width=True, key='sakbe_mapa_resultado')
    costo = st.number_input('Costo por kilómetro (MXN)', min_value=0.0, value=None, key='sakbe_costo_km')
    otros = st.number_input('Otros costos sin casetas ni esperas (MXN)', min_value=0.0, value=0.0, key='sakbe_otros')
    incluir = st.checkbox('Incluir el peaje estimado por INEGI en el costo', value=True, key='sakbe_incluir')
    if not incluir:
        st.caption('El costo siguiente no incluye casetas.')
    if costo is not None:
        res = costear(r['km'], costo, otros + (r['casetas'] if incluir else 0),
                      st.session_state.get('negocio_horas'), st.session_state.get('negocio_costo_hora'),
                      st.session_state.get('negocio_tarifa'))
        st.write(f"Costo estimado sin espera: ${res['costo_sin_esperas']:,.2f} MXN")
        if res['costo_con_espera'] is not None:
            st.write(f"Costo estimado con espera: ${res['costo_con_espera']:,.2f} MXN")
        st.button('Usar costo INEGI sin espera en escenario mensual', on_click=aplicar_costo,
                  args=(res['costo_sin_esperas'],))
