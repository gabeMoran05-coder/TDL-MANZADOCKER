from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from .models import Empresa, Membresia


class TransferenciaTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='ruta_usuario')
        self.empresa = Empresa.objects.create(nombre='Empresa prueba')
        self.ajena = Empresa.objects.create(nombre='Otra empresa')
        Membresia.objects.create(usuario=self.user, empresa=self.empresa, rol='editor')
        self.client.force_login(self.user)
        self.path = f'/api/v1/empresas/{self.empresa.pk}/consulta-ruta/'
        self.solicitud = {'origen': {'lat': 19.05, 'lon': -104.3}, 'destino': {'lat': 19.1, 'lon': -104.2},
                          'modo': 'automovil', 'regreso': False, 'acepto_envio': True}

    @patch('src.ubicaciones.ruta_libre')
    def test_ruta_a_cotizacion_edicion_duplicado_exportacion_y_aislamiento(self, proveedor):
        proveedor.return_value = {'distancia_km': 10.1234, 'duracion_min': 15.0}
        response = self.client.post(self.path, self.solicitud, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Cache-Control'], 'no-store')
        datos_ruta = response.json()
        self.assertEqual(datos_ruta['distancia_km'], 10.123)
        url = f'/api/v1/empresas/{self.empresa.pk}/cotizaciones/'
        payload = {'fecha':'2026-11-26', 'origen':'Punto A', 'destino':'Punto B',
                   'distancia_km': str(datos_ruta['distancia_km']), 'proveedor': datos_ruta['proveedor'],
                   'perfil_vehiculo': datos_ruta['perfil_vehiculo'], 'fecha_consulta_utc': datos_ruta['fecha_consulta_utc'],
                   'procedencia_distancia': datos_ruta['procedencia_distancia'],
                   'advertencias_ruta': '; '.join(datos_ruta['avisos']), 'costo_km_mxn':'20',
                   'casetas_mxn':'30', 'otros_costos_mxn':'10', 'espera_horas':'2',
                   'costo_hora_mxn':'100', 'precio_mxn':'1000', 'estado':'borrador'}
        guardado = self.client.post(url, payload, content_type='application/json')
        self.assertEqual(guardado.status_code, 201)
        self.assertEqual(guardado.json()['costo_sin_espera'], '242.46')
        self.assertEqual(guardado.json()['costo_total'], '442.46')
        ident = guardado.json()['id']
        self.assertEqual(self.client.patch(url+f'{ident}/', {'precio_mxn':'1200'}, content_type='application/json').status_code, 200)
        self.assertEqual(self.client.post(url+f'{ident}/duplicar/', {}, content_type='application/json').status_code, 201)
        self.assertEqual(self.client.get(url+f'{ident}/exportar/').status_code, 200)
        self.assertEqual(self.client.post(f'/api/v1/empresas/{self.ajena.pk}/consulta-ruta/', self.solicitud, content_type='application/json').status_code, 404)
        self.assertEqual(self.client.get(f'/api/v1/empresas/{self.ajena.pk}/cotizaciones/{ident}/').status_code, 404)
        self.assertEqual(proveedor.call_count, 1)

    @patch('src.ubicaciones.ruta_libre')
    def test_consentimiento_csrf_falta_credencial_y_rol(self, proveedor):
        from src.ubicaciones import ServicioNoDisponible
        self.solicitud['acepto_envio'] = False
        self.assertEqual(self.client.post(self.path, self.solicitud, content_type='application/json').status_code, 400)
        proveedor.assert_not_called()
        self.solicitud['acepto_envio'] = True
        proveedor.side_effect = ServicioNoDisponible('Proveedor no disponible.')
        self.assertEqual(self.client.post(self.path, self.solicitud, content_type='application/json').status_code, 503)
        m = Membresia.objects.get(usuario=self.user, empresa=self.empresa)
        m.rol = 'consulta'
        m.save()
        self.assertEqual(self.client.post(self.path, self.solicitud, content_type='application/json').status_code, 403)
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.user)
        self.assertEqual(cliente.post(self.path, self.solicitud, content_type='application/json').status_code, 403)

    @patch('src.rutas_camion.ruta_camion')
    def test_camion_envia_solo_coordenadas_y_parametros(self, proveedor):
        proveedor.return_value = {'distancia_km': 12, 'duracion_min': 20, 'avisos': ['restriccion']}
        solicitud = {**self.solicitud, 'modo':'camion', 'vehiculo':{'altura_cm':400, 'ancho_cm':250,
                     'largo_cm':1800, 'peso_kg':30000, 'peso_bruto_kg':40000, 'ejes':5},
                     'nombre_cliente':'dato que no debe transmitirse'}
        r = self.client.post(self.path, solicitud, content_type='application/json')
        self.assertEqual(r.status_code, 200)
        self.assertIn('restriccion', r.json()['avisos'])
        llamada = proveedor.call_args.args
        self.assertEqual(len(llamada), 4)
        self.assertNotIn('nombre_cliente', str(llamada))
