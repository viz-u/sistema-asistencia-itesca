from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from datetime import datetime
import json
from .models import Empleado, Registro, Sensor

def get_context_data():
    """Función auxiliar para obtener todos los datos necesarios"""
    empleados = Empleado.objects.all()
    sensores = Sensor.objects.all()
    registros = Registro.objects.select_related('empleado', 'sensor').order_by('-timestamp')
    
    # Contar accesos/salidas por empleado
    estadisticas = []
    for empleado in empleados:
        estadisticas.append({
            'empleado': empleado,
            'altas': empleado.registros.filter(tipo_evento='alta').count(),
            'entradas': empleado.registros.filter(tipo_evento='entrada').count(),
            'salidas': empleado.registros.filter(tipo_evento='salida').count(),
        })
    
    # Estadísticas por sensor
    sensor_1_count = registros.filter(sensor__id_sensor='1').count()
    sensor_2_count = registros.filter(sensor__id_sensor='2').count()
    
    return {
        'empleados': empleados,
        'sensores': sensores,
        'registros': registros,
        'estadisticas': estadisticas,
        'sensor_1_count': sensor_1_count,
        'sensor_2_count': sensor_2_count,
    }

def index(request):
    """Página principal con registro de acceso"""
    context = get_context_data()
    return render(request, 'asistencia/index.html', context)

def registrar_acceso(request):
    """Registrar entrada/salida por código de acceso"""
    if request.method == 'POST':
        codigo = request.POST.get('codigo_acceso', '').strip()
        tipo_evento = request.POST.get('tipo_evento')
        
        try:
            empleado = Empleado.objects.get(codigo_acceso=codigo, activo=True)
            
            # Determinar sensor según el tipo de evento
            if tipo_evento == 'entrada':
                sensor = Sensor.objects.get(id_sensor='1')
            else:
                sensor = Sensor.objects.get(id_sensor='2')
            
            # Crear registro
            registro = Registro.objects.create(
                empleado=empleado,
                tipo_evento=tipo_evento,
                sensor=sensor
            )
            
            messages.success(request, f"✓ {empleado.nombre} - {tipo_evento.upper()} registrada correctamente")
            
        except Empleado.DoesNotExist:
            messages.error(request, "❌ Código de acceso no encontrado")
        except Sensor.DoesNotExist:
            messages.error(request, "❌ Sensor no configurado. Creando sensores por defecto...")
            # Crear sensores si no existen
            Sensor.objects.get_or_create(
                id_sensor='1',
                defaults={
                    'nombre': 'Sensor Entrada',
                    'ubicacion': 'Puerta Principal',
                    'tipo_sensor': 'RFID'
                }
            )
            Sensor.objects.get_or_create(
                id_sensor='2',
                defaults={
                    'nombre': 'Sensor Salida',
                    'ubicacion': 'Puerta Principal',
                    'tipo_sensor': 'RFID'
                }
            )
            messages.info(request, "Sensores creados. Intenta registrar nuevamente.")
        
        return redirect('index')
    
    return redirect('index')

def alta_empleado(request):
    """Dar de alta un nuevo empleado"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        codigo_acceso = request.POST.get('codigo_acceso', '').strip()
        puesto = request.POST.get('puesto', '').strip()
        
        if not all([nombre, codigo_acceso, puesto]):
            messages.error(request, "Por favor completa todos los campos")
            return redirect('index')
        
        try:
            # Verificar si el código ya existe
            if Empleado.objects.filter(codigo_acceso=codigo_acceso).exists():
                messages.error(request, f"El código de acceso ya está registrado")
            else:
                empleado = Empleado.objects.create(
                    nombre=nombre,
                    codigo_acceso=codigo_acceso,
                    puesto=puesto
                )
                
                # Registrar el alta del empleado
                try:
                    sensor = Sensor.objects.get(id_sensor='1')
                except Sensor.DoesNotExist:
                    # Crear sensor si no existe
                    sensor = Sensor.objects.create(
                        id_sensor='1',
                        nombre='Sensor Entrada',
                        ubicacion='Puerta Principal',
                        tipo_sensor='RFID'
                    )
                
                Registro.objects.create(
                    empleado=empleado,
                    tipo_evento='alta',
                    sensor=sensor
                )
                
                messages.success(request, f"✓ Empleado {nombre} registrado correctamente")
        except Exception as e:
            messages.error(request, f"Error al registrar empleado: {str(e)}")
        
        return redirect('index')
    
    return redirect('index')

def ver_registros(request):
    """Ver registros de accesos y salidas"""
    context = get_context_data()
    return render(request, 'asistencia/index.html', context)