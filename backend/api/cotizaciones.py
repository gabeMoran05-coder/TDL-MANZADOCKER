"""Ubicaciones y cotizaciones de prueba, aisladas por empresa."""
import csv
from datetime import timezone
from decimal import ROUND_HALF_UP, Decimal

from django.http import HttpResponse
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Cotizacion, Membresia, UbicacionGuardada
from .privado import membresia


class UbicacionSerializer(serializers.ModelSerializer):
    latitud = serializers.DecimalField(max_digits=9, decimal_places=6, min_value=-90, max_value=90)
    longitud = serializers.DecimalField(max_digits=9, decimal_places=6, min_value=-180, max_value=180)

    class Meta:
        model = UbicacionGuardada
        fields = ['id', 'nombre', 'latitud', 'longitud']
        read_only_fields = ['id']


class CotizacionSerializer(serializers.ModelSerializer):
    fecha_consulta_utc = serializers.DateTimeField(default_timezone=timezone.utc, required=False, allow_null=True)
    costo_sin_espera = serializers.SerializerMethodField()
    costo_espera = serializers.SerializerMethodField()
    costo_total = serializers.SerializerMethodField()
    margen_estimado = serializers.SerializerMethodField()

    class Meta:
        model = Cotizacion
        fields = ['id', 'fecha', 'origen', 'destino', 'distancia_km', 'proveedor', 'perfil_vehiculo',
                  'fecha_consulta_utc', 'procedencia_distancia', 'advertencias_ruta',
                  'costo_km_mxn', 'casetas_mxn', 'otros_costos_mxn', 'espera_horas', 'costo_hora_mxn',
                  'precio_mxn', 'supuestos', 'estado', 'costo_sin_espera', 'costo_espera',
                  'costo_total', 'margen_estimado']
        read_only_fields = ['id', 'costo_sin_espera', 'costo_espera', 'costo_total', 'margen_estimado']

    @staticmethod
    def redondear(valor):
        return valor.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def get_costo_sin_espera(self, obj):
        return str(self.redondear(obj.distancia_km * obj.costo_km_mxn + obj.casetas_mxn + obj.otros_costos_mxn))

    def get_costo_espera(self, obj):
        return str(self.redondear(obj.espera_horas * obj.costo_hora_mxn))

    def get_costo_total(self, obj):
        return str(Decimal(self.get_costo_sin_espera(obj)) + Decimal(self.get_costo_espera(obj)))

    def get_margen_estimado(self, obj):
        return str(obj.precio_mxn - Decimal(self.get_costo_total(obj)))


RECURSOS = {'ubicaciones': (UbicacionGuardada, UbicacionSerializer),
            'cotizaciones': (Cotizacion, CotizacionSerializer)}


def preparar(request, empresa_id, recurso, escritura=False):
    if recurso not in RECURSOS:
        return None, Response({'detalle': 'No encontrado.'}, status=404)
    miembro = membresia(request, empresa_id)
    if not miembro:
        return None, Response({'detalle': 'No encontrado.'}, status=404)
    if escritura and miembro.rol not in (Membresia.Rol.ADMIN, Membresia.Rol.EDITOR):
        return None, Response({'detalle': 'Sin permiso de escritura.'}, status=403)
    return RECURSOS[recurso], None


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def lista(request, empresa_id, recurso):
    recurso_def, error = preparar(request, empresa_id, recurso, escritura=request.method == 'POST')
    if error:
        return error
    modelo, serializer = recurso_def
    if request.method == 'GET':
        return Response(serializer(modelo.objects.filter(empresa_id=empresa_id)[:100], many=True).data)
    datos = serializer(data=request.data)
    datos.is_valid(raise_exception=True)
    return Response(serializer(datos.save(empresa_id=empresa_id)).data, status=201)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def detalle(request, empresa_id, recurso, objeto_id):
    recurso_def, error = preparar(request, empresa_id, recurso, escritura=request.method == 'PATCH')
    if error:
        return error
    modelo, serializer = recurso_def
    obj = modelo.objects.filter(empresa_id=empresa_id, pk=objeto_id).first()
    if obj is None:
        return Response({'detalle': 'No encontrado.'}, status=404)
    if request.method == 'GET':
        return Response(serializer(obj).data)
    datos = serializer(obj, data=request.data, partial=True)
    datos.is_valid(raise_exception=True)
    datos.save()
    return Response(datos.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def duplicar(request, empresa_id, objeto_id):
    _, error = preparar(request, empresa_id, 'cotizaciones', escritura=True)
    if error:
        return error
    obj = Cotizacion.objects.filter(empresa_id=empresa_id, pk=objeto_id).first()
    if obj is None:
        return Response({'detalle': 'No encontrado.'}, status=404)
    obj.pk = None
    obj.estado = Cotizacion.Estado.BORRADOR
    obj.save(force_insert=True)
    return Response(CotizacionSerializer(obj).data, status=201)


def csv_seguro(valor):
    """Evita que celdas de texto se interpreten como fórmulas de hoja de cálculo."""
    texto = str(valor)
    if texto.startswith(('\t', '\r', '\n')) or texto.lstrip().startswith(('=', '+', '-', '@')):
        return "'" + texto
    return texto


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def exportar(request, empresa_id, objeto_id):
    _, error = preparar(request, empresa_id, 'cotizaciones')
    if error:
        return error
    obj = Cotizacion.objects.filter(empresa_id=empresa_id, pk=objeto_id).first()
    if obj is None:
        return Response({'detalle': 'No encontrado.'}, status=404)
    datos = CotizacionSerializer(obj).data
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="cotizacion.csv"'
    response['Cache-Control'] = 'no-store'
    writer = csv.writer(response)
    writer.writerow(datos.keys())
    writer.writerow(csv_seguro(x) for x in datos.values())
    return response
