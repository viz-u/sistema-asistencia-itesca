from django.contrib import admin
from .models import Empleado, Sensor, Registro

admin.site.register(Empleado)
admin.site.register(Sensor)
admin.site.register(Registro)