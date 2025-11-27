# Sistema de Control de Asistencia

Sistema de control de asistencia con Django y ESP8266 con teclado matricial 4x4.

## Características
- Registro de empleados
- Control de entrada/salida mediante código de acceso
- API REST para comunicación con ESP8266
- LEDs indicadores (verde/rojo) según validación
- Interfaz web para gestión

## Tecnologías
- Django 5.2.8
- Python 3.14
- ESP8266 WiFi Module
- Teclado Matricial 4x4
- Bootstrap 5.3

## Instalación Local

1. Clonar repositorio:
```bash
git clone https://github.com/tu-usuario/sistema-asistencia.git
cd sistema-asistencia
```

2. Crear entorno virtual:
```bash
python -m venv venv
venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Aplicar migraciones:
```bash
python manage.py migrate
```

5. Crear superusuario:
```bash
python manage.py createsuperuser
```

6. Ejecutar servidor:
```bash
python manage.py runserver
```

## API Endpoints

- `POST /api/validar/` - Validar código de acceso
- `POST /api/medicion/` - Recibir medición del sensor
- `GET /api/promedio/<id_sensor>/` - Obtener promedio
- `GET/POST /api/umbral/<id_sensor>/` - Configurar umbral

## Autores
- José Luis Beltrán Márquez (Profesor)
- David (Alumno)
- Instituto Tecnológico Superior de Cajeme