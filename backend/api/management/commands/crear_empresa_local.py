"""Provisiona una empresa local a un usuario ya creado desde la consola."""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from api.models import Empresa, Membresia


class Command(BaseCommand):
    help = 'Crea una empresa local y asigna un usuario existente como administrador.'

    def add_arguments(self, parser):
        parser.add_argument('--usuario', required=True)
        parser.add_argument('--empresa', required=True)

    @transaction.atomic
    def handle(self, *args, **options):
        nombre = options['empresa'].strip()
        if not nombre or len(nombre) > 160:
            raise CommandError('El nombre debe contener entre 1 y 160 caracteres.')
        try:
            usuario = get_user_model().objects.get(username=options['usuario'], is_active=True)
        except get_user_model().DoesNotExist as error:
            raise CommandError('No existe un usuario activo con ese nombre.') from error
        empresa = Empresa.objects.create(nombre=nombre)
        Membresia.objects.create(empresa=empresa, usuario=usuario, rol=Membresia.Rol.ADMIN)
        self.stdout.write(self.style.SUCCESS(f'Empresa local creada: {empresa.pk}'))
