# forms.py
from django import forms
from django.contrib.auth.models import User
from backend.models import *
from django.utils import timezone
from django.db import transaction
from django.core.exceptions import ValidationError
from datetime import date


class BonoRequestForm(forms.ModelForm):
    class Meta:
        model = BonoCantidad
        fields = ['cantidad_pedida', 'instalacion', 'horario']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            # Obtén las comunidades del usuario usando el modelo ComunidadUsuarioVer
            comunidades = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad', flat=True)
            # Filtra las instalaciones que permiten bonos de cantidad
            instalaciones = Instalaciones.objects.filter(
                comunidad__in=comunidades,
                conbonocantidad=True
            )
            # Filtra los horarios pertenecientes a las comunidades del usuario y con 'accion' diferente a 'Pendiente borrado'
            horarios = Horarios.objects.filter(
                comunidad__in=comunidades, instalaciones__isnull=True
            ).exclude(accion="Pendiente borrado")



            self.fields['instalacion'].queryset = instalaciones
            self.fields['horario'].queryset = horarios

        else:
            # Si no hay usuario, no se muestran instalaciones
            self.fields['instalacion'].queryset = Instalaciones.objects.none()
            self.fields['horario'].queryset = Horarios.objects.none()


class BonoFechaRequestForm(forms.ModelForm):
    class Meta:
        model = BonoFecha
        fields = ['fecha_inicio', 'dias', 'fecha_caducidad', 'instalacion', 'horario']

        widgets = {
            'fecha_inicio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_caducidad': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'instalacion': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            comunidades = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad', flat=True)
            instalaciones = Instalaciones.objects.filter(
                comunidad__in=comunidades,
                conbonofecha=True
            )
            # Filtra los horarios pertenecientes a las comunidades del usuario y con 'accion' diferente a 'Pendiente borrado'
            horarios = Horarios.objects.filter(
                comunidad__in=comunidades, instalaciones__isnull=True
            ).exclude(accion="Pendiente borrado")
            
            self.fields['instalacion'].queryset = instalaciones
            self.fields['horario'].queryset = horarios

        else:
            self.fields['instalacion'].queryset = Instalaciones.objects.none()
            self.fields['horario'].queryset = Horarios.objects.none()

class LinkAperturaForm(forms.Form):
    # Usar un widget de selección de fecha
    dia = forms.DateField(
        initial=date.today,  # <-- Esto pone la fecha actual
        label="Fecha de validación", 
        widget=forms.SelectDateWidget(years=range(2025, 2100))  # Puedes limitar los años si lo deseas
    )
    
    # Asegurarnos de que los campos de hora usen un formato adecuado
    hora_inicio = forms.TimeField(
        label="Hora de inicio", 
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'})
    )
    hora_fin = forms.TimeField(
        label="Hora de fin", 
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'})
    )