from django import forms
from .models import Empleado

class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = ['nombre', 'codigo_acceso', 'puesto']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Juan Pérez López'
            }),
            'codigo_acceso': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 001, 002, 123'
            }),
            'puesto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Desarrollador, Gerente'
            }),
        }
        labels = {
            'nombre': 'Nombre Completo',
            'codigo_acceso': 'Código de Acceso',
            'puesto': 'Puesto/Cargo'
        }