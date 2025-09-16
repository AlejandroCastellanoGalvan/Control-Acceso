from django.contrib import admin

# Register your models here.
from .models import ZonaGeo, Comunidad, BloqueZonas, Puertas, Llaves, Dispositivos, Vivienda, ViviendaUsuario

admin.site.register(ZonaGeo)
admin.site.register(Comunidad)
admin.site.register(BloqueZonas)
admin.site.register(Puertas)
admin.site.register(Llaves)
admin.site.register(Dispositivos)
admin.site.register(Vivienda)
admin.site.register(ViviendaUsuario)