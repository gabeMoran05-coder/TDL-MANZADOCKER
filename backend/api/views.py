"""API de lectura y cálculos locales; sin almacenamiento de datos empresariales."""
import csv
import math
from pathlib import Path

from django.conf import settings
from rest_framework import serializers, status
from rest_framework.decorators import api_view, authentication_classes
from rest_framework.response import Response

from src.negocio import escenario


class EscenarioSerializer(serializers.Serializer):
    solicitados = serializers.IntegerField(min_value=0, max_value=1000000)
    capacidad = serializers.IntegerField(min_value=0, max_value=1000000)
    tarifa = serializers.FloatField(min_value=0, max_value=100000000)
    costo_variable = serializers.FloatField(min_value=0, max_value=100000000)
    horas_espera = serializers.FloatField(min_value=0, max_value=744)
    costo_hora = serializers.FloatField(min_value=0, max_value=100000000)
    costos_fijos = serializers.FloatField(min_value=0, max_value=1000000000)
    suscripcion = serializers.FloatField(min_value=0, max_value=1000000000)

    def validate(self, attrs):
        if any(not math.isfinite(v) for v in attrs.values()):
            raise serializers.ValidationError('Los valores deben ser finitos.')
        return attrs


@api_view(['POST'])
@authentication_classes([])
def escenario_view(request):
    serializer = EscenarioSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({'tipo': 'escenario_estimado', 'moneda': 'MXN',
                     'resultados': escenario(**serializer.validated_data)})


@api_view(['GET'])
@authentication_classes([])
def indicador(request):
    ruta = Path(settings.BASE_DIR) / 'data/oro/mensual_integrado.csv'
    try:
        with ruta.open(encoding='utf-8', newline='') as archivo:
            filas = list(csv.DictReader(archivo))
        if not filas:
            raise ValueError('sin observaciones')
        ultimo = max(filas, key=lambda f: f['fecha'])
        teu = float(ultimo['teu_total'])
        if not math.isfinite(teu) or teu <= 0:
            raise ValueError('valor inválido')
        return Response({'tipo': 'observado', 'periodo': ultimo['fecha'],
                         'teu': teu, 'unidad': 'TEU',
                         'fuente': 'ASIPONA Manzanillo, Estadística Mensual',
                         'url_fuente': 'https://www.puertomanzanillo.com.mx/esps/0000209/estadisticas.html'})
    except (OSError, ValueError, KeyError, csv.Error):
        return Response({'detalle': 'Datos portuarios temporalmente no disponibles.'},
                        status=status.HTTP_503_SERVICE_UNAVAILABLE)
