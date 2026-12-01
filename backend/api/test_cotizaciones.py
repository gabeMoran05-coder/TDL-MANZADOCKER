from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Empresa, Membresia


class CotizacionesTests(TestCase):
    def setUp(self):
        self.ana = get_user_model().objects.create_user(username='ana')
        self.lectora = get_user_model().objects.create_user(username='lectora')
        self.a = Empresa.objects.create(nombre='A')
        self.b = Empresa.objects.create(nombre='B')
        Membresia.objects.create(usuario=self.ana, empresa=self.a, rol='editor')
        Membresia.objects.create(usuario=self.lectora, empresa=self.a, rol='consulta')
        self.datos = {'fecha':'2026-11-26', 'origen':'=PUE', 'destino':'Manzanillo',
                      'distancia_km':'10', 'proveedor':'Manual', 'perfil_vehiculo':'Sin validar',
                      'costo_km_mxn':'20', 'casetas_mxn':'50', 'otros_costos_mxn':'10',
                      'espera_horas':'2', 'costo_hora_mxn':'100', 'precio_mxn':'1000',
                      'supuestos':'Escenario de prueba', 'estado':'enviada', 'empresa':self.b.id}
        self.url = f'/api/v1/empresas/{self.a.id}/cotizaciones/'

    def test_guardar_calcular_copiar_exportar_y_aislar(self):
        self.assertIn(self.client.get(self.url).status_code, (401,403))
        self.client.force_login(self.ana)
        response = self.client.post(self.url, self.datos, content_type='application/json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['costo_sin_espera'], '260.00')
        self.assertEqual(response.json()['costo_espera'], '200.00')
        self.assertEqual(response.json()['margen_estimado'], '540.00')
        pk = response.json()['id']
        self.assertEqual(self.client.get(f'/api/v1/empresas/{self.b.id}/cotizaciones/{pk}/').status_code, 404)
        response = self.client.patch(self.url+f'{pk}/', {'precio_mxn':'1100'}, content_type='application/json')
        self.assertEqual(response.json()['margen_estimado'], '640.00')
        copia = self.client.post(self.url+f'{pk}/duplicar/', {}, content_type='application/json')
        self.assertEqual(copia.status_code, 201)
        self.assertEqual(copia.json()['estado'], 'borrador')
        self.assertNotEqual(copia.json()['id'], pk)
        export = self.client.get(self.url+f'{pk}/exportar/')
        self.assertEqual(export.status_code, 200)
        self.assertIn("'=PUE", export.content.decode())
        self.assertEqual(self.client.get(f'/api/v1/empresas/{self.b.id}/cotizaciones/{pk}/exportar/').status_code, 404)
        self.client.force_login(self.lectora)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(self.client.post(self.url, self.datos, content_type='application/json').status_code, 403)
        self.assertEqual(self.client.post(self.url+f'{pk}/duplicar/', {}, content_type='application/json').status_code, 403)
        self.assertEqual(self.client.patch(self.url+f'{pk}/', {'precio_mxn':'1'}, content_type='application/json').status_code, 403)

    def test_ubicaciones_y_datos_invalidos(self):
        self.client.force_login(self.ana)
        url = f'/api/v1/empresas/{self.a.id}/ubicaciones/'
        response = self.client.post(url, {'nombre':'Patio', 'latitud':'19.1', 'longitud':'-104.3', 'empresa':self.b.id}, content_type='application/json')
        self.assertEqual(response.status_code, 201)
        pk = response.json()['id']
        self.assertEqual(self.client.get(f'/api/v1/empresas/{self.b.id}/ubicaciones/{pk}/').status_code, 404)
        self.assertEqual(self.client.post(url, {'nombre':'Mal', 'latitud':'99', 'longitud':'0'}, content_type='application/json').status_code, 400)
        self.datos['casetas_mxn'] = '-1'
        self.assertEqual(self.client.post(self.url, self.datos, content_type='application/json').status_code, 400)

    def test_escrituras_requieren_csrf_y_membresia_activa(self):
        from django.test import Client
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.ana)
        self.assertEqual(cliente.post(self.url, self.datos, content_type='application/json').status_code, 403)
        token = cliente.get('/api/v1/csrf/').json()['csrfToken']
        r = cliente.post(self.url, self.datos, content_type='application/json', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(r.status_code, 201)
        miembro = Membresia.objects.get(usuario=self.ana, empresa=self.a)
        miembro.activa = False
        miembro.save()
        self.assertEqual(cliente.get(self.url).status_code, 404)
        self.assertEqual(cliente.get(self.url + str(r.json()['id']) + '/exportar/').status_code, 404)
