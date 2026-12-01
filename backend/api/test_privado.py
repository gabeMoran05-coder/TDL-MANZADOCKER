from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from .models import Empresa, Membresia, Servicio


class AislamientoTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='ana', password='password-test')
        self.otra = get_user_model().objects.create_user(username='beto', password='password-test')
        self.a = Empresa.objects.create(nombre='Empresa A')
        self.b = Empresa.objects.create(nombre='Empresa B')
        Membresia.objects.create(usuario=self.user, empresa=self.a, rol='editor')
        Membresia.objects.create(usuario=self.otra, empresa=self.b, rol='admin')
        self.servicio_b = Servicio.objects.create(empresa=self.b, fecha='2026-11-25',
                                                  referencia='privado B', ingreso_mxn=500, costo_mxn=100)
        self.datos = {'fecha': '2026-11-25', 'referencia': 'propio', 'ingreso_mxn': '100.00',
                      'costo_mxn': '40.00', 'empresa': self.b.id}

    def test_anonimo_no_accede(self):
        self.assertIn(self.client.get('/api/v1/empresas/').status_code, (401, 403))

    def test_aislamiento_en_lista_escritura_y_objeto(self):
        self.client.force_login(self.user)
        self.assertEqual([x['id'] for x in self.client.get('/api/v1/empresas/').json()], [self.a.id])
        self.assertEqual(self.client.get(f'/api/v1/empresas/{self.b.id}/servicios/').status_code, 404)
        self.assertEqual(self.client.post(f'/api/v1/empresas/{self.b.id}/servicios/', self.datos,
                                          content_type='application/json').status_code, 404)
        r = self.client.post(f'/api/v1/empresas/{self.a.id}/servicios/', self.datos,
                             content_type='application/json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Servicio.objects.get(pk=r.json()['id']).empresa_id, self.a.id)
        self.assertEqual(r.json()['margen_mxn'], '60.00')
        for method in ('get', 'patch', 'delete'):
            response = getattr(self.client, method)(f'/api/v1/empresas/{self.a.id}/servicios/{self.servicio_b.id}/',
                                                    content_type='application/json')
            self.assertEqual(response.status_code, 404)
        self.assertTrue(Servicio.objects.filter(pk=self.servicio_b.pk).exists())

    def test_consulta_no_escribe_y_membresia_inactiva(self):
        m = Membresia.objects.get(usuario=self.user, empresa=self.a)
        m.rol = 'consulta'
        m.save()
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(f'/api/v1/empresas/{self.a.id}/servicios/', self.datos,
                                          content_type='application/json').status_code, 403)
        m.activa = False
        m.save()
        self.assertEqual(self.client.get(f'/api/v1/empresas/{self.a.id}/servicios/').status_code, 404)

    def test_csrf_en_login_y_post_autenticado(self):
        cliente = Client(enforce_csrf_checks=True)
        payload = {'usuario': 'ana', 'password': 'password-test'}
        self.assertEqual(cliente.post('/api/v1/sesion/', payload, content_type='application/json').status_code, 403)
        token = cliente.get('/api/v1/csrf/').json()['csrfToken']
        self.assertEqual(cliente.post('/api/v1/sesion/', payload, content_type='application/json',
                                      HTTP_X_CSRFTOKEN=token, HTTP_ORIGIN='http://127.0.0.1:3001').status_code, 200)
        self.assertEqual(cliente.post(f'/api/v1/empresas/{self.a.id}/servicios/', self.datos,
                                      content_type='application/json').status_code, 403)
        token = cliente.get('/api/v1/csrf/').json()['csrfToken']
        self.assertEqual(cliente.post(f'/api/v1/empresas/{self.a.id}/servicios/', self.datos,
                                      content_type='application/json', HTTP_X_CSRFTOKEN=token).status_code, 201)

    def test_simulador_publico_funciona_con_sesion_sin_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.user)
        datos = {'solicitados': 1, 'capacidad': 1, 'tarifa': 100, 'costo_variable': 20,
                 'horas_espera': 0, 'costo_hora': 0, 'costos_fijos': 0, 'suscripcion': 0}
        respuesta = cliente.post('/api/v1/escenarios/', datos, content_type='application/json')
        self.assertEqual(respuesta.status_code, 200)
