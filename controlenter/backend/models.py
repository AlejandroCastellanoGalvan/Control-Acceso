from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models
from django.contrib.auth.models import User
from django.dispatch import receiver
from django.db.models.signals import post_save
import datetime
from django.utils import timezone

class UserProfile(models.Model):
    NIVEL_USUARIO_CHOICES = [
        ('Administrador', 'Administrador'),
        ('Gestor Avanzado', 'Gestor Avanzado'),
        ('Gestor', 'Gestor'),
        ('Usuario', 'Usuario'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nivel_usuario = models.CharField(max_length=50, choices=NIVEL_USUARIO_CHOICES, default='Usuario')
    avisos = models.BooleanField(default=False)  # Por defecto, los avisos están desactivados
    is_master = models.BooleanField(default=False) 
    tipo_usuario = models.ForeignKey('TipoUsuario', on_delete=models.SET_NULL, db_column='tipo_usuario', blank=True, null=True)
    
    class Meta:
        db_table = 'backend_userprofile'

    def __str__(self):
        return f"{self.user.username} - {self.tipo_usuario}"
    



class TipoUsuario(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)
    comunidad_id = models.ForeignKey('Comunidad', on_delete=models.CASCADE, db_column='comunidad_id')
    descripcion = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        db_table = 'backend_tipousuario_comunidad'

    def __str__(self):
        return f"{self.nombre}"
    


class ZonaGeo(models.Model):
    zona = models.CharField(max_length=50, unique=True)
    descripcion = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.zona

class Comunidad(models.Model):
    comunidad = models.CharField(max_length=50, unique=True)
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    zona = models.ForeignKey(ZonaGeo, on_delete=models.CASCADE)
    tipo_usuario_defecto = models.ForeignKey(TipoUsuario, on_delete=models.SET_NULL, null=True, db_column='tipo_usuario_defecto')
    maximo_llaves_usuario = models.IntegerField(null=True, blank=True)
    maximo_llaves_vivienda = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.comunidad
    
class ComunidadUsuarioVer(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, db_column='usuario_id')
    comunidad = models.ForeignKey(Comunidad, on_delete=models.CASCADE, db_column='comunidad_id')
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'comunidad')
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'comunidad'], name='unique_usuario_comunidad')
        ]

    def __str__(self):
        return f'{self.usuario} - {self.comunidad}'

class BloqueZonas(models.Model):
    comunidad = models.ForeignKey(Comunidad, on_delete=models.CASCADE)
    bloque = models.CharField(max_length=50, unique=True)
    descripcion = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        unique_together = (('comunidad', 'bloque'),)

    def __str__(self):
        return f'{self.bloque}'

class Puertas(models.Model):
    TIPO_ACCESO_CHOICES = [
        ('entrada', 'Solo entrada'),
        ('salida', 'Solo salida'),
        ('ambos', 'Entrada y salida'),
    ]


    puerta = models.CharField(max_length=50)
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    dispositivo = models.ForeignKey('Dispositivos', on_delete=models.CASCADE)
    instalaciones = models.ForeignKey('Instalaciones', on_delete=models.CASCADE,null=True, blank=True,  db_column='instalaciones_id')
    accion = models.CharField(max_length=50, blank=True, null=True, db_column='accion')
    numpuerta = models.IntegerField(db_column='numpuerta')
    segundos_puerta = models.IntegerField(null=True, blank=True)
    permitir_link = models.BooleanField(null=True, blank=True)
    tipo_acceso = models.CharField(max_length=10, choices=TIPO_ACCESO_CHOICES, default='entrada')

    
    def __str__(self):
        return f'{self.puerta}'
    

class Instalaciones(models.Model):
    nombre = models.CharField(max_length=50)
    comunidad = models.ForeignKey(Comunidad, on_delete=models.CASCADE, db_column='comunidad_id')
    conbonocantidad = models.BooleanField(blank=True, null=True)
    conbonofecha = models.BooleanField(blank=True, null=True)
    accion = models.CharField(max_length=50, blank=True, null=True, db_column='accion') 
    max_dias_reserva_usuario = models.IntegerField(blank=True, null=True, db_column='max_dias')
    lunes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))


    lunes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    min_antes_aper_entrada	= models.IntegerField(blank=True, null=True)
    min_despues_aper_salida	= models.IntegerField(blank=True, null=True)
    es_reservable_sin_bonos = models.BooleanField(blank=True, null=True)
    es_reservable_con_bonos = models.BooleanField(blank=True, null=True)


    def __str__(self):
        return f'{self.nombre}'
    
class GruposInstalaciones(models.Model):
    comunidad = models.ForeignKey(Comunidad, on_delete=models.CASCADE, db_column='comunidad')
    nombre = models.CharField(max_length=50)

    class Meta:
        db_table = 'backend_gruposinstalaciones'  # Nombre de la tabla en la base de datos

    def __str__(self):
        return f'{self.nombre}'
    

class GruposInstalacionesLin(models.Model):
    grupo_instalacion = models.ForeignKey(GruposInstalaciones, on_delete=models.CASCADE, db_column='grupo_instalacion')
    instalaciones = models.ForeignKey('Instalaciones', on_delete=models.CASCADE,null=True, blank=True,  db_column='instalacion')
    
    class Meta:
        db_table = 'backend_gruposinstalaciones_lin'  # Nombre de la tabla en la base de datos

    def __str__(self):
        return f'{self.grupo_instalacion}'
    
class TipoHistorico(models.Model):
    tipo = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = 'backend_tipo_historico'  # Nombre de la tabla en la base de datos

    def __str__(self):
        return f'{self.tipo}'

class Historico(models.Model):
    fecha_hora_evento = models.DateTimeField(auto_now_add=True)
    fecha_hora_registro = models.DateTimeField(auto_now_add=True)
    codigo = models.CharField(max_length=100, blank=True, null=True)
    pin = models.IntegerField(blank=True, null=True)
    num_puerta = models.IntegerField(blank=True, null=True)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, db_column='usuario_id') 
    llave = models.ForeignKey('Llaves', models.CASCADE, db_column='llave_id')
    puerta = models.ForeignKey('Puertas', on_delete=models.CASCADE, db_column='puerta_id')
    tipo = models.ForeignKey(TipoHistorico, models.CASCADE, db_column='tipo')
    comunidad = models.ForeignKey(Comunidad, models.CASCADE, db_column='comunidad_id')
    dispositivo = models.ForeignKey('Dispositivos', models.CASCADE, db_column='dispositivo_id')
    lector = models.SmallIntegerField(blank=True, null=True, db_column='inoutstate')

    
# class PuertasBloques(models.Model):
#     puerta = models.ForeignKey('Puertas', on_delete=models.RESTRICT)
#     comunidad = models.ForeignKey('Comunidad', on_delete=models.RESTRICT)
#     bloque = models.ForeignKey('BloqueZonas', on_delete=models.RESTRICT)
#     fecha_creacion = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         unique_together = (('puerta', 'comunidad', 'bloque'),)
#         constraints = [
#             models.UniqueConstraint(fields=['puerta', 'comunidad', 'bloque'], name='unique_puerta_bloque')
#         ]

#     def __str__(self):
#         return f'{self.puerta} - {self.comunidad} - {self.bloque}'


class Llaves(models.Model):
    llave = models.CharField(max_length=50)
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    codigo = models.CharField(max_length=50, blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_baja = models.DateTimeField(blank=True, null=True)
    usuario = models.ForeignKey(User, models.DO_NOTHING)
    accion = models.CharField(max_length=50, blank=True, null=True, db_column='accion')
    codigo_hex = models.CharField(max_length=50, blank=True, null=True, db_column='codigo_hex')
    codigo_hex_invertido = models.CharField(max_length=50, blank=True, null=True, db_column='codigo_hex_invertido')
    comentario_baja = models.CharField(max_length=50, blank=True, null=True)
    rota = models.BooleanField(default=False)


    def __str__(self):
        return f'{self.llave} --- ({self.usuario.get_full_name() or self.usuario.username})'
    
    def get_comunidad(self):
        try:
            # Obtén la comunidad asociada al usuario de esta llave
            comunidad_usuario_ver = ComunidadUsuarioVer.objects.get(usuario=self.usuario)
            return comunidad_usuario_ver.comunidad
        except ComunidadUsuarioVer.DoesNotExist:
            return None

    
class PermisosPuertas(models.Model):
    puerta = models.ForeignKey('Puertas', models.DO_NOTHING, db_column='puerta_id') 
    llave = models.ForeignKey(Llaves, models.DO_NOTHING, db_column='llave_id')
    horario = models.ForeignKey('Horarios', on_delete=models.CASCADE, db_column='horario_id')

    class Meta:
        managed = False
        # Elimina el constraint unique_together
        constraints = [
            models.UniqueConstraint(fields=['puerta', 'llave', 'horario'], name='unique_puerta_llave_horario')
        ]

class Dispositivos(models.Model):
    comunidad = models.ForeignKey(Comunidad, on_delete=models.CASCADE)
    dispositivo = models.CharField(max_length=50, unique=True)
    numserie = models.CharField(max_length=50)
    numentradas = models.IntegerField()
    numsalidas = models.IntegerField()
    gateway = models.CharField(max_length=50)
    emergencypassword = models.IntegerField(blank=True, null=True)
    protocolo = models.CharField(max_length=50)
    firmversion = models.CharField(max_length=50, blank=True, null=True)
    ipadress = models.CharField(max_length=20)
    puerto = models.IntegerField(default=8088)
    timeout = models.IntegerField(default=0)
    mascara = models.CharField(max_length=50)
    numero_puerta = models.IntegerField()
    lectores = models.IntegerField()
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    activo = models.BooleanField(blank=True, null=True, default=False)
    pro = models.BooleanField(blank=True, null=True)

    def __str__(self):
        return f'{self.dispositivo}'


class Vivienda(models.Model):
    bloque = models.ForeignKey(BloqueZonas, on_delete=models.CASCADE)
    vivienda = models.CharField(max_length=50)
    descripcion = models.CharField(max_length=50, blank=True, null=True)
    tipo = models.CharField(max_length=50, blank=True, null=True)
    ordering = ['bloque__bloque', 'vivienda']  # Ordenar por comunidad, luego bloque, luego vivienda

    class Meta:
        unique_together = (('bloque', 'vivienda'),)

    def __str__(self):  
        return f'{self.vivienda}'

class ViviendaUsuario(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    vivienda = models.ForeignKey('Vivienda', on_delete=models.CASCADE)
    master = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('usuario','vivienda'),)
        constraints = [
            models.UniqueConstraint(fields=['usuario','vivienda'], name='unique_vivienda_usuario')
        ]

    def __str__(self):
        return f'{self.usuario} - {self.vivienda} ({self.bloque}'


class Horarios(models.Model):
    nombre = models.CharField(max_length=50)
    comunidad = models.ForeignKey('Comunidad', on_delete=models.CASCADE, db_column='comunidad_id')
    instalaciones = models.ForeignKey(Instalaciones, on_delete=models.CASCADE, db_column='instalacion_id', null=True, blank=True)
    accion = models.CharField(max_length=50, blank=True, null=True, db_column='accion')
    descripcion = models.CharField(max_length=200, blank=True, null=True)

    # Intervalos para cada día de la semana
    lunes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    martes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    miercoles_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    jueves_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    viernes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    sabado_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    domingo_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    # Festivo 1
    festivo1_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    # Festivo 2
    festivo2_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    # Festivo 3
    festivo3_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    def __str__(self):
        return self.nombre

class Horarios2(models.Model):
    nombre = models.CharField(max_length=50)
    comunidad = models.ForeignKey('Comunidad', on_delete=models.CASCADE, db_column='comunidad_id')
    horario_padre = models.ForeignKey(Horarios, on_delete=models.CASCADE, db_column='horario_padre')
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    fecha_aplicacion = models.DateField()
    fecha_finalizacion = models.DateField(blank=True, null=True)  # ← NUEVO
    ultima_modificacion = models.DateTimeField(auto_now=True)

    # Intervalos para cada día de la semana
    lunes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    lunes_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    martes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    martes_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    miercoles_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    miercoles_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    jueves_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    jueves_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    viernes_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    viernes_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    sabado_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    sabado_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    domingo_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    domingo_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    # Festivo 1
    festivo1_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo1_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    # Festivo 2
    festivo2_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo2_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    # Festivo 3
    festivo3_desde_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_hasta_1 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_desde_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_hasta_2 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_desde_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    festivo3_hasta_3 = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))

    def __str__(self):
        return self.nombre
    
class LinkApertura(models.Model):
    token = models.CharField(max_length=100, unique=True)
    puerta = models.ForeignKey(Puertas, on_delete=models.CASCADE)
    hora_inicio = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    hora_fin = models.TimeField(null=True, blank=True, default=datetime.time(0, 0))
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    dia = models.DateField(null=True, blank=True)
    usuario = models.ForeignKey(User, models.DO_NOTHING, db_column="usuario")

    def es_valido_ahora(self):
        ahora = timezone.localtime().time()
        return self.hora_inicio <= ahora <= self.hora_fin
    
    


class AperturaPinHorario(models.Model):
    puerta = models.ForeignKey(Puertas, on_delete=models.CASCADE, db_column='puerta_id')
    horario = models.ForeignKey(Horarios, on_delete=models.CASCADE, db_column='horario_id')
    user = models.ForeignKey(User, on_delete=models.CASCADE, db_column='user_id')
    pin = models.CharField(max_length=30)
    class Meta:
        db_table = 'backend_aperturapinhorario'

    def __str__(self):
        return f'{self.horario}'
    
class Peticiones(models.Model):
    ESTADO_CHOICES = [
        ('Pendiente', 'Pendiente'),
        ('Completada', 'Completada'),
    ]
    comunidad = models.ForeignKey(Comunidad, on_delete=models.CASCADE, db_column='comunidad', null=True, blank=True)

    descripcion = models.TextField()
    hora_inicio_reserva = models.DateTimeField()
    fecha_creacion = models.DateTimeField(default=timezone.now)
    estado = models.CharField(max_length=40, choices=ESTADO_CHOICES, default='Pendiente')
    llave = models.ForeignKey('Llaves', on_delete=models.CASCADE, db_column='llave', null=True, blank=True)
    puerta = models.ForeignKey('Puertas', on_delete=models.CASCADE, db_column='puerta', null=True, blank=True)
    dispositivo = models.ForeignKey(Dispositivos, on_delete=models.CASCADE, db_column='dispositivo', null=True, blank=True)
    permisos_tiposusuarios = models.ForeignKey('PermisosTiposUsuarios', on_delete=models.CASCADE, db_column='permisos_usuario', null=True, blank=True)
    horario = models.ForeignKey('Horarios', on_delete=models.CASCADE, db_column='horario', null=True, blank=True)
    instalaciones = models.ForeignKey(Instalaciones, on_delete=models.CASCADE, db_column='instalaciones', null=True, blank=True)
    tipo_usuario = models.ForeignKey(TipoUsuario, on_delete=models.RESTRICT,db_column='tipo_usuario', null=True, blank=True) 
    user = models.ForeignKey(User, on_delete=models.CASCADE, db_column='user', null=True, blank=True)
    vacaciones = models.ForeignKey('Vacaciones', on_delete=models.CASCADE, db_column='vacaciones', null=True, blank=True)

    def __str__(self):
        return self.descripcion
    

class PermisosTiposUsuarios(models.Model):
    id = models.AutoField(primary_key=True)
    puerta = models.ForeignKey(Puertas, on_delete=models.CASCADE, db_column='puerta_id')
    horario = models.ForeignKey(Horarios, on_delete=models.CASCADE, db_column='horario_id')
    tipo_usuario = models.ForeignKey(TipoUsuario, on_delete=models.RESTRICT, db_column='tipo_usuario_id')

    def __str__(self):
        return f"Permiso: {self.tipo_usuario.nombre} - {self.puerta.puerta} - {self.horario.nombre}"
    

class PermisosIntalacionesLlaves(models.Model):
    instalaciones = models.ForeignKey(Instalaciones, on_delete=models.CASCADE, db_column='instalaciones_id')
    horario = models.ForeignKey(Horarios, on_delete=models.CASCADE, db_column='horario_id')
    llaves = models.ForeignKey(Llaves, on_delete=models.CASCADE, db_column='llaves_id')

    class Meta:
        db_table = 'backend_permisos_instalaciones_llaves'

    def __str__(self):
        return f"Permiso: {self.instalaciones.nombre} - {self.horario.nombre} - {self.llaves.llave}"
    
class PermisosIntalacionesTipoUsuarios(models.Model):
    horario = models.ForeignKey(Horarios, on_delete=models.CASCADE, db_column='horario_id')
    instalaciones = models.ForeignKey(Instalaciones, on_delete=models.CASCADE, db_column='instalaciones_id')
    tipo_usuario = models.ForeignKey(TipoUsuario, on_delete=models.RESTRICT, db_column='tipo_usuario_id')

    class Meta:
        db_table = 'backend_permisos_instalaciones_tiposusuarios'
        unique_together = ('instalaciones', 'horario', 'tipo_usuario')

    def __str__(self):
        return f"Permiso: {self.instalaciones.nombre} - {self.horario.nombre} - {self.tipo_usuario.nombre}"
    
class BonoCantidad(models.Model):
    ESTADO_CHOICES = [
        ('Activo', 'Activo'),
        ('Pedido', 'Pedido'),
        ('Gastado', 'Gastado'),
        ('Cancelado', 'Cancelado'),
    ]

    estado = models.CharField(max_length=100, choices=ESTADO_CHOICES, default='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True)  # Guarda automáticamente la fecha y hora cuando se crea el bono
    cantidad_pedida = models.IntegerField()
    cantidad_gastada = models.IntegerField(null=True, blank=True, default=0)
    fecha_caducidad = models.DateField(null=True, blank=True)  # Campo de fecha de caducidad
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Relación con el modelo User de Django
    instalacion = models.ForeignKey('Instalaciones', on_delete=models.CASCADE)  # Relación con el modelo Instalacione
    nocaduca = models.BooleanField(default=True)
    horario = models.ForeignKey(Horarios, on_delete=models.CASCADE)
    activado = models.BooleanField(default=False)
    fecha_activacion = models.DateTimeField()

    class Meta:
        db_table = 'backend_bono_cantidad'

    def __str__(self):
        return f'Bono {self.id} - Usuario: {self.user.username}'
    

class BonoFecha(models.Model):
    ESTADO_CHOICES = [
        ('Activo', 'Activo'),
        ('Pedido', 'Pedido'),
        ('Gastado', 'Gastado'),
        ('Cancelado', 'Cancelado'),
    ]

    estado = models.CharField(max_length=100, choices=ESTADO_CHOICES, default='Activo')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_inicio = models.DateField(null=True, blank=True)  
    dias = models.IntegerField()
    fecha_caducidad = models.DateField(null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    instalacion = models.ForeignKey('Instalaciones', on_delete=models.CASCADE)
    horario = models.ForeignKey(Horarios, on_delete=models.CASCADE)
    activado = models.BooleanField(default=False)
    fecha_activacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'backend_bono_fecha'

    def __str__(self):
        return f'Bono {self.id} - Usuario: {self.user.username}'

class Aviso(models.Model):
    TIPO_CHOICES = [
        ('Mantenimiento', 'Mantenimiento'),
        ('Información General', 'Información General'),
        ('Evento', 'Evento'),
        ('Urgente', 'Urgente'),
    ]
    comunidad = models.ForeignKey('Comunidad', on_delete=models.CASCADE, db_column='comunidad')

    tipo = models.CharField(max_length=50, choices=TIPO_CHOICES, default='Información General')
    titulo = models.CharField(max_length=100)
    mensaje = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'{self.titulo}'
    

class Vacaciones(models.Model):
    TIPO_FESTIVO_CHOICES = [
        (1, 'Festivo 1'),
        (2, 'Festivo 2'),
        (3, 'Festivo 3'),
    ]

    comunidad = models.ForeignKey('Comunidad', on_delete=models.CASCADE, db_column='comunidad_id')
    dia_anyo_festivo = models.DateField(verbose_name="Día/Año Festivo")
    tipo_festivo = models.IntegerField(verbose_name="Tipo Festivo")
    solo_anyo_aplicacion = models.BooleanField(verbose_name="Solo Año de Aplicación") 
    # anyo_aplicacion = models.CharField(max_length=5, verbose_name="Año de Aplicación")
    nombre = models.CharField(max_length=50)
    accion = models.CharField(max_length=50, blank=True, null=True, db_column='accion')

    def __str__(self):
        return f"Vacaciones - {self.nombre}"
    

class Evento(models.Model):
    titulo = models.CharField(max_length=30)
    fecha_inicio = models.DateTimeField(null=True, blank=True)  
    fecha_fin = models.DateTimeField(null=True, blank=True)  
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, db_column='usuario')
    instalaciones = models.ForeignKey('Instalaciones', on_delete=models.CASCADE,null=True,  db_column='instalaciones_id')
