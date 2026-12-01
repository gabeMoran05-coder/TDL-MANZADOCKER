from django.test import SimpleTestCase


class ApiTests(SimpleTestCase):
    def test_indicador_observado(self):
        response = self.client.get('/api/v1/observatorio/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['tipo'], 'observado')
        self.assertEqual(response.json()['unidad'], 'TEU')

    def test_referencia_financiera(self):
        datos = {'solicitados': 250, 'capacidad': 220, 'tarifa': 4500,
                 'costo_variable': 2200, 'horas_espera': 3, 'costo_hora': 350,
                 'costos_fijos': 85000, 'suscripcion': 2500}
        r = self.client.post('/api/v1/escenarios/', datos, content_type='application/json')
        self.assertEqual(r.status_code, 200)
        resultado = r.json()['resultados']
        self.assertEqual(resultado['servicios_atendibles'], 220)
        self.assertEqual(resultado['servicios_sin_capacidad'], 30)
        self.assertEqual(resultado['ingresos_estimados'], 990000)
        self.assertEqual(resultado['costo_esperas_estimado'], 231000)
        self.assertEqual(resultado['resultado_operativo_estimado'], 187500)

    def test_entrada_invalida_no_se_calcula(self):
        r = self.client.post('/api/v1/escenarios/', {'capacidad': -1}, content_type='application/json')
        self.assertEqual(r.status_code, 400)

    def test_cero_y_errores_no_finitos(self):
        datos = {'solicitados': 0, 'capacidad': 0, 'tarifa': 0,
                 'costo_variable': 0, 'horas_espera': 0, 'costo_hora': 0,
                 'costos_fijos': 0, 'suscripcion': 0}
        response = self.client.post('/api/v1/escenarios/', datos, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['resultados']['resultado_operativo_estimado'], 0)
        datos['tarifa'] = 'NaN'
        response = self.client.post('/api/v1/escenarios/', datos, content_type='application/json')
        self.assertEqual(response.status_code, 400)
