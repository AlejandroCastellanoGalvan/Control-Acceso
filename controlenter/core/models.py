# models.py
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

TIPO_USUARIO_CHOICES = [
    ('user', 'Usuario'),
    ('staff', 'Staff'),
    ('superuser', 'Superusuario'),
]

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    codigo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100, null=True)
    email = models.EmailField(max_length=200, unique=True)
    tipousuario = models.CharField(max_length=20, choices=TIPO_USUARIO_CHOICES, default='user')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    def __str__(self):
        return self.nombre if self.nombre else "Perfil sin nombre"

    def set_password(self, raw_password):
        self.user.set_password(raw_password)
    
    def check_password(self, raw_password):
        return self.user.check_password(raw_password)
