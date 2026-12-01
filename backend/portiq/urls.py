from api import consulta_ruta, cotizaciones, privado
from api.views import escenario_view, indicador
from django.urls import path

urlpatterns = [
    path('api/v1/observatorio/', indicador),
    path('api/v1/escenarios/', escenario_view),
    path('api/v1/csrf/', privado.csrf),
    path('api/v1/sesion/', privado.iniciar_sesion),
    path('api/v1/sesion/cerrar/', privado.cerrar_sesion),
    path('api/v1/empresas/', privado.empresas),
    path('api/v1/empresas/<int:empresa_id>/servicios/', privado.servicios),
    path('api/v1/empresas/<int:empresa_id>/consulta-ruta/', consulta_ruta.calcular),
    path('api/v1/empresas/<int:empresa_id>/servicios/<int:servicio_id>/', privado.servicio_detalle),
    path('api/v1/empresas/<int:empresa_id>/<str:recurso>/', cotizaciones.lista),
    path('api/v1/empresas/<int:empresa_id>/<str:recurso>/<int:objeto_id>/', cotizaciones.detalle),
    path('api/v1/empresas/<int:empresa_id>/cotizaciones/<int:objeto_id>/duplicar/', cotizaciones.duplicar),
    path('api/v1/empresas/<int:empresa_id>/cotizaciones/<int:objeto_id>/exportar/', cotizaciones.exportar),
]
