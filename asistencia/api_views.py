from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Avg
import json
from .models import Sensor, Medicion, Empleado, Registro

@csrf_exempt
@require_http_methods(["POST"])
def validar_codigo(request):
    """
    Endpoint para validar el código de acceso desde el ESP8266
    Recibe: codigo (string), sensor (string), tipo_evento (string)
    Retorna: {valido: bool, led_verde: bool, led_rojo: bool, mensaje: string}
    """
    try:
        # Obtener datos del POST
        codigo = request.POST.get('codigo', '').strip()
        id_sensor = request.POST.get('sensor', '1')
        tipo_evento = request.POST.get('tipo_evento', 'entrada')
        
        # Buscar sensor
        try:
            sensor = Sensor.objects.get(id_sensor=id_sensor)
        except Sensor.DoesNotExist:
            # Crear sensor si no existe
            sensor = Sensor.objects.create(
                id_sensor=id_sensor,
                nombre=f'Sensor {id_sensor}',
                ubicacion='ESP8266',
                tipo_sensor='Teclado Matricial'
            )
        
        # Validar código de acceso
        try:
            empleado = Empleado.objects.get(codigo_acceso=codigo, activo=True)
            
            # Crear registro exitoso
            Registro.objects.create(
                empleado=empleado,
                tipo_evento=tipo_evento,
                sensor=sensor,
                codigo_valido=True
            )
            
            # LED verde encendido, rojo apagado
            return JsonResponse({
                'valido': True,
                'led_verde': True,
                'led_rojo': False,
                'mensaje': f'Acceso permitido: {empleado.nombre}',
                'empleado': empleado.nombre,
                'tipo_evento': tipo_evento
            })
            
        except Empleado.DoesNotExist:
            # Código inválido - LED rojo encendido, verde apagado
            return JsonResponse({
                'valido': False,
                'led_verde': False,
                'led_rojo': True,
                'mensaje': 'Código de acceso inválido'
            })
            
    except Exception as e:
        return JsonResponse({
            'valido': False,
            'led_verde': False,
            'led_rojo': True,
            'mensaje': f'Error: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def recibir_medicion(request):
    """
    Endpoint para recibir mediciones desde el ESP8266
    Compatible con el código del profesor
    Recibe: valor (float), sensor (string)
    Retorna: {lampara: bool, promedio: float}
    """
    try:
        valor = float(request.POST.get('valor', 0))
        id_sensor = request.POST.get('sensor', '1')
        
        # Obtener o crear sensor
        sensor, created = Sensor.objects.get_or_create(
            id_sensor=id_sensor,
            defaults={
                'nombre': f'Sensor {id_sensor}',
                'ubicacion': 'ESP8266',
                'tipo_sensor': 'Temperatura/Humedad',
                'umbral': 25.0
            }
        )
        
        # Guardar medición
        Medicion.objects.create(
            sensor=sensor,
            valor=valor
        )
        
        # Calcular promedio de las últimas 3 mediciones
        ultimas_3 = Medicion.objects.filter(sensor=sensor).order_by('-timestamp')[:3]
        promedio = sum([m.valor for m in ultimas_3]) / len(ultimas_3) if ultimas_3 else valor
        
        # Comparar con umbral y actualizar estado del LED
        if valor > sensor.umbral:
            sensor.led_estado = True  # Encender LED
        else:
            sensor.led_estado = False  # Apagar LED
        
        sensor.save()
        
        return JsonResponse({
            'lampara': sensor.led_estado,
            'promedio': round(promedio, 2),
            'umbral': sensor.umbral,
            'valor_actual': valor,
            'mensaje': f'Medición recibida. LED {"ENCENDIDO" if sensor.led_estado else "APAGADO"}'
        })
        
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'lampara': False
        }, status=500)


@require_http_methods(["GET"])
def obtener_promedio(request, id_sensor):
    """
    Endpoint para obtener el promedio de las últimas 3 mediciones
    URL: /api/promedio/<id_sensor>/
    """
    try:
        sensor = Sensor.objects.get(id_sensor=id_sensor)
        ultimas_3 = Medicion.objects.filter(sensor=sensor).order_by('-timestamp')[:3]
        
        if ultimas_3:
            promedio = sum([m.valor for m in ultimas_3]) / len(ultimas_3)
            valores = [m.valor for m in ultimas_3]
        else:
            promedio = 0
            valores = []
        
        return JsonResponse({
            'sensor': id_sensor,
            'promedio': round(promedio, 2),
            'cantidad_mediciones': len(valores),
            'valores': valores,
            'umbral': sensor.umbral,
            'led_estado': sensor.led_estado
        })
        
    except Sensor.DoesNotExist:
        return JsonResponse({
            'error': 'Sensor no encontrado'
        }, status=404)


@require_http_methods(["GET", "POST"])
def configurar_umbral(request, id_sensor):
    """
    Endpoint para configurar el umbral del sensor
    GET: Obtener umbral actual
    POST: Establecer nuevo umbral
    """
    try:
        sensor = Sensor.objects.get(id_sensor=id_sensor)
        
        if request.method == 'POST':
            nuevo_umbral = float(request.POST.get('umbral', sensor.umbral))
            sensor.umbral = nuevo_umbral
            sensor.save()
            
        return JsonResponse({
            'sensor': id_sensor,
            'umbral': sensor.umbral,
            'led_estado': sensor.led_estado
        })
        
    except Sensor.DoesNotExist:
        return JsonResponse({
            'error': 'Sensor no encontrado'
        }, status=404)