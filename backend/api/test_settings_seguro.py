"""Comprueba que la configuración externa no se inicia sin variables obligatorias."""
import os
import subprocess
import sys
from pathlib import Path

from django.test import SimpleTestCase


class ConfiguracionSeguraTests(SimpleTestCase):
    def test_configuracion_externa_exige_secretos_y_hosts(self):
        raiz = Path(__file__).resolve().parents[2]
        env = os.environ.copy()
        for nombre in ('DJANGO_SECRET_KEY', 'DJANGO_ALLOWED_HOSTS', 'DJANGO_CSRF_TRUSTED_ORIGINS', 'DATABASE_URL'):
            env.pop(nombre, None)
        env['DJANGO_SETTINGS_MODULE'] = 'portiq.settings_seguro'
        r = subprocess.run([sys.executable, str(raiz / 'backend/manage.py'), 'check'], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('DJANGO_SECRET_KEY', r.stderr)
