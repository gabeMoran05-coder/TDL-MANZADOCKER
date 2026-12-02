"""Endpoints privados de desarrollo local con membresía y CSRF."""
import json

from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Empresa, Membresia, Servicio


@require_GET
@ensure_csrf_cookie
def csrf(request):
    return JsonResponse({'csrfToken': get_token(request)})


@require_POST
@csrf_protect
def iniciar_sesion(request):
    try:
        datos = json.loads(request.body)
        if not isinstance(datos, dict):
            raise ValueError()
        usuario = datos.get('usuario')
        password = datos.get('password')
        if not isinstance(usuario, str) or not isinstance(password, str):
            raise ValueError()
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'detalle': 'Datos inválidos.'}, status=400)
    usuario = authenticate(request, username=usuario, password=password)
    if usuario is None:
        return JsonResponse({'detalle': 'Credenciales inválidas.'}, status=401)
    login(request, usuario)
    return JsonResponse({'usuario': usuario.get_username()})


@require_POST
@csrf_protect
def cerrar_sesion(request):
    logout(request)
    return JsonResponse({'detalle': 'Sesión cerrada.'})


def membresia(request, empresa_id):
    return Membresia.objects.filter(usuario=request.user, empresa_id=empresa_id, activa=True).first()


class ServicioSerializer(serializers.ModelSerializer):
    margen_mxn = serializers.SerializerMethodField()

    class Meta:
        model = Servicio
        fields = ['id', 'fecha', 'referencia', 'ingreso_mxn', 'costo_mxn', 'margen_mxn']
        read_only_fields = ['id', 'margen_mxn']

    def get_margen_mxn(self, obj):
        return str(obj.ingreso_mxn - obj.costo_mxn)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def empresas(request):
    registros = Empresa.objects.filter(membresias__usuario=request.user, membresias__activa=True).order_by('nombre')
    return Response([{'id': e.id, 'nombre': e.nombre} for e in registros])


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def servicios(request, empresa_id):
    miembro = membresia(request, empresa_id)
    if miembro is None:
        return Response({'detalle': 'No encontrado.'}, status=404)
    if request.method == 'GET':
        datos = Servicio.objects.filter(empresa_id=empresa_id)[:100]
        return Response(ServicioSerializer(datos, many=True).data)
    if miembro.rol not in (Membresia.Rol.ADMIN, Membresia.Rol.EDITOR):
        return Response({'detalle': 'Sin permiso para registrar servicios.'}, status=403)
    serializer = ServicioSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    obj = serializer.save(empresa_id=empresa_id)
    return Response(ServicioSerializer(obj).data, status=201)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def servicio_detalle(request, empresa_id, servicio_id):
    miembro = membresia(request, empresa_id)
    if miembro is None:
        return Response({'detalle': 'No encontrado.'}, status=404)
    servicio = Servicio.objects.filter(empresa_id=empresa_id, id=servicio_id).first()
    if servicio is None:
        return Response({'detalle': 'No encontrado.'}, status=404)
    if request.method == 'GET':
        return Response(ServicioSerializer(servicio).data)
    if miembro.rol not in (Membresia.Rol.ADMIN, Membresia.Rol.EDITOR):
        return Response({'detalle': 'Sin permiso para modificar servicios.'}, status=403)
    if request.method == 'DELETE':
        if miembro.rol != Membresia.Rol.ADMIN:
            return Response({'detalle': 'Solo administradores pueden eliminar servicios.'}, status=403)
        servicio.delete()
        return Response(status=204)
    serializer = ServicioSerializer(servicio, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)
