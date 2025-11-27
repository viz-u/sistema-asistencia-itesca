from django.db import models

class Empleado(models.Model):
    nombre = models.CharField(max_length=100)
    codigo_acceso = models.CharField(max_length=20, unique=True)
    puesto = models.CharField(max_length=100)
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"

    def __str__(self):
        return f"{self.nombre} ({self.codigo_acceso})"

class Sensor(models.Model):
    id_sensor = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)
    ubicacion = models.CharField(
        max_length=100,
        default='Entrada Principal'
    )
    tipo_sensor = models.CharField(
        max_length=50,
        default='Teclado Matricial'
    )
    umbral = models.FloatField(default=25.0)  # Umbral para comparación
    led_estado = models.BooleanField(default=False)  # Estado del LED

    class Meta:
        verbose_name = "Sensor"
        verbose_name_plural = "Sensores"

    def __str__(self):
        return f"{self.nombre} - {self.ubicacion}"

class Medicion(models.Model):
    """Modelo para guardar las mediciones enviadas desde el ESP8266"""
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='mediciones')
    valor = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Medición"
        verbose_name_plural = "Mediciones"
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.sensor.nombre} - {self.valor} - {self.timestamp}"

class Registro(models.Model):
    TIPO_EVENTO_CHOICES = [
        ('alta', 'Alta'),
        ('entrada', 'Entrada'),
        ('salida', 'Salida'),
    ]
    
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='registros')
    tipo_evento = models.CharField(max_length=10, choices=TIPO_EVENTO_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    sensor = models.ForeignKey(Sensor, on_delete=models.SET_NULL, null=True)
    codigo_valido = models.BooleanField(default=True)  # Si el código fue válido o no

    class Meta:
        verbose_name = "Registro"
        verbose_name_plural = "Registros"
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.empleado.nombre} - {self.tipo_evento} - {self.timestamp}"