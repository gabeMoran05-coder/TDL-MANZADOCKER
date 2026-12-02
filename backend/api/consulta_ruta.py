"""Cálculo efímero de rutas por usuario autenticado y membresía activa."""
from datetime import datetime, timezone

from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .cotizaciones import preparar


class CoordenadaSerializer(serializers.Serializer):
    lat = serializers.FloatField(min_value=-90, max_value=90)
    lon = serializers.FloatField(min_value=-180, max_value=180)


class VehiculoSerializer(serializers.Serializer):
    altura_cm = serializers.IntegerField(min_value=1, max_value=1000)
    ancho_cm = serializers.IntegerField(min_value=1, max_value=1000)
    largo_cm = serializers.IntegerField(min_value=1, max_value=5000)
    peso_kg = serializers.IntegerField(min_value=1, max_value=200000)
    peso_bruto_kg = serializers.IntegerField(min_value=1, max_value=200000)
    ejes = serializers.IntegerField(min_value=1, max_value=20)


class SolicitudRutaSerializer(serializers.Serializer):
    origen = CoordenadaSerializer()
    destino = CoordenadaSerializer()
    modo = serializers.ChoiceField(choices=['automovil', 'camion'])
    regreso = serializers.BooleanField(default=False)
    acepto_envio = serializers.BooleanField()
    vehiculo = VehiculoSerializer(required=False)

    def validate(self, attrs):
        if not attrs['acepto_envio']:
            raise serializers.ValidationError('Confirma el envío al proveedor.')
        if attrs['modo'] == 'camion' and not attrs.get('vehiculo'):
            raise serializers.ValidationError('Faltan los datos del vehículo.')
        return attrs


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def calcular(request, empresa_id):
    _, error = preparar(request, empresa_id, 'cotizaciones', escritura=True)
    if error:
        return error
    datos = SolicitudRutaSerializer(data=request.data)
    datos.is_valid(raise_exception=True)
    d = datos.validated_data
    from src.rutas_camion import ruta_camion
    from src.ubicaciones import ServicioNoDisponible, ruta_libre

    try:
        if d['modo'] == 'camion':
            r = ruta_camion(d['origen'], d['destino'], d['vehiculo'], d['regreso'])
            proveedor, perfil = 'HERE Routing API', 'Camión con parámetros introducidos'
            avisos = ['No garantiza restricciones ni accesos. Tráfico no confirmado.'] + r['avisos']
        else:
            r = ruta_libre(d['origen'], d['destino'], d['regreso'])
            proveedor, perfil = 'HeiGIT/openrouteservice', 'Automóvil'
            avisos = ['Automóvil: no validado para carga. Tráfico y casetas no incluidos.']
    except ValueError as exc:
        return Response({'detalle': str(exc)}, status=400)
    except ServicioNoDisponible as exc:
        return Response({'detalle': str(exc)}, status=503)
    respuesta = Response({'distancia_km': round(r['distancia_km'], 3),
                          'duracion_min': round(r['duracion_min'], 1),
                          'proveedor': proveedor, 'perfil_vehiculo': perfil,
                          'fecha_consulta_utc': datetime.now(timezone.utc).isoformat(),
                          'procedencia_distancia': 'proveedor', 'avisos': avisos,
                          'casetas': 'No incluidas', 'esperas': 'No incluidas'})
    respuesta['Cache-Control'] = 'no-store'
    return respuesta
