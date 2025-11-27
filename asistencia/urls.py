from django.urls import path
from . import views, api_views

urlpatterns = [
    # URLs de la interfaz web
    path('', views.index, name='index'),
    path('registrar/', views.registrar_acceso, name='registrar_acceso'),
    path('alta/', views.alta_empleado, name='alta_empleado'),
    path('registros/', views.ver_registros, name='ver_registros'),
    
    # URLs de la API REST para ESP8266
    path('api/validar/', api_views.validar_codigo, name='api_validar_codigo'),
    path('api/medicion/', api_views.recibir_medicion, name='api_recibir_medicion'),
    path('api/promedio/<str:id_sensor>/', api_views.obtener_promedio, name='api_promedio'),
    path('api/umbral/<str:id_sensor>/', api_views.configurar_umbral, name='api_umbral'),
]