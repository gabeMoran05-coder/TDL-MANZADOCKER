"""Base para un entorno externo; no equivale a aprobación para producción."""
import os

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F403


def obligatorio(nombre):
    valor = os.environ.get(nombre, '').strip()
    if not valor:
        raise ImproperlyConfigured(f'Falta la variable {nombre}.')
    return valor


SECRET_KEY = obligatorio('DJANGO_SECRET_KEY')
if len(SECRET_KEY) < 50:
    raise ImproperlyConfigured('DJANGO_SECRET_KEY debe tener al menos 50 caracteres.')
DEBUG = False
ALLOWED_HOSTS = [s.strip() for s in obligatorio('DJANGO_ALLOWED_HOSTS').split(',') if s.strip()]
CSRF_TRUSTED_ORIGINS = [s.strip() for s in obligatorio('DJANGO_CSRF_TRUSTED_ORIGINS').split(',') if s.strip()]
if not ALLOWED_HOSTS or '*' in ALLOWED_HOSTS or not CSRF_TRUSTED_ORIGINS or any(not x.startswith('https://') for x in CSRF_TRUSTED_ORIGINS):
    raise ImproperlyConfigured('Hosts y orígenes deben ser explícitos; los orígenes requieren HTTPS.')
DATABASES = {'default': dj_database_url.parse(obligatorio('DATABASE_URL'), conn_max_age=60, ssl_require=True)}
if DATABASES['default']['ENGINE'] != 'django.db.backends.postgresql':
    raise ImproperlyConfigured('El entorno externo requiere PostgreSQL.')
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
