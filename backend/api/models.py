from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Empresa(models.Model):
    nombre = models.CharField(max_length=160)
    creada = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class Membresia(models.Model):
    class Rol(models.TextChoices):
        ADMIN = 'admin', 'Administrador'
        EDITOR = 'editor', 'Editor'
        CONSULTA = 'consulta', 'Consulta'

    empresa = models.ForeignKey(Empresa, on_delete=models.PROTECT, related_name='membresias')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rol = models.CharField(max_length=10, choices=Rol.choices)
    activa = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['empresa', 'usuario'], name='membresia_unica')]


class Servicio(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.PROTECT, related_name='servicios')
    fecha = models.DateField()
    referencia = models.CharField(max_length=120)
    ingreso_mxn = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])
    costo_mxn = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha', '-id']
        constraints = [
            models.CheckConstraint(condition=models.Q(ingreso_mxn__gte=0), name='servicio_ingreso_no_negativo'),
            models.CheckConstraint(condition=models.Q(costo_mxn__gte=0), name='servicio_costo_no_negativo'),
        ]


class UbicacionGuardada(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.PROTECT, related_name='ubicaciones')
    nombre = models.CharField(max_length=120)
    latitud = models.DecimalField(max_digits=9, decimal_places=6)
    longitud = models.DecimalField(max_digits=9, decimal_places=6)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nombre', 'id']
        constraints = [
            models.CheckConstraint(condition=models.Q(latitud__gte=-90, latitud__lte=90), name='ubicacion_lat_valida'),
            models.CheckConstraint(condition=models.Q(longitud__gte=-180, longitud__lte=180), name='ubicacion_lon_valida'),
        ]


class Cotizacion(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = 'borrador', 'Borrador'
        ENVIADA = 'enviada', 'Enviada'
        ACEPTADA = 'aceptada', 'Aceptada'
        RECHAZADA = 'rechazada', 'Rechazada'

    empresa = models.ForeignKey(Empresa, on_delete=models.PROTECT, related_name='cotizaciones')
    fecha = models.DateField()
    origen = models.CharField(max_length=200)
    destino = models.CharField(max_length=200)
    distancia_km = models.DecimalField(max_digits=10, decimal_places=3, validators=[MinValueValidator(0)])
    proveedor = models.CharField(max_length=100)
    perfil_vehiculo = models.CharField(max_length=100)
    fecha_consulta_utc = models.DateTimeField(null=True, blank=True)
    procedencia_distancia = models.CharField(max_length=20, choices=[('manual', 'Manual'), ('proveedor', 'Proveedor')], default='manual')
    advertencias_ruta = models.TextField(max_length=2000, blank=True)
    costo_km_mxn = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    casetas_mxn = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    otros_costos_mxn = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    espera_horas = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    costo_hora_mxn = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    precio_mxn = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    supuestos = models.TextField(max_length=2000, blank=True)
    estado = models.CharField(max_length=12, choices=Estado.choices, default=Estado.BORRADOR)
    creada = models.DateTimeField(auto_now_add=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha', '-id']
        constraints = [models.CheckConstraint(condition=models.Q(**{f'{campo}__gte': 0 for campo in [
            'distancia_km', 'costo_km_mxn', 'casetas_mxn', 'otros_costos_mxn',
            'espera_horas', 'costo_hora_mxn', 'precio_mxn']}), name='cotizacion_importes_no_negativos')]
