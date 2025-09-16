# forms.py
from django import forms
from django.contrib.auth.models import User
from .models import *
from django.utils import timezone
from django.db import transaction
from django.core.exceptions import ValidationError
from django.forms import DateInput


class UserForm(forms.ModelForm):
    PLACEHOLDER = "********"  # Valor que mostramos como “oculto” en el campo contraseña

    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(
            render_value=True,  # Permite que el widget muestre el valor inicial (asteriscos)
            attrs={
                'class': 'form-control',
                'autocomplete': 'new-password',
            }
        ),        
        required=False,  # Hacer que el campo no sea obligatorio
        help_text="Deja los asteriscos si no quieres cambiarla."

    )

    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'first_name', 'last_name', 'is_staff']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'autocomplete': 'new-username',
            }),
            'password': forms.PasswordInput(attrs={
                'class': 'form-control',
                'autocomplete': 'new-password',
            }),
            'is_staff': forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Si estamos editando (instancia ya existe), prellenamos password con asteriscos
        if self.instance and self.instance.pk:
            self.fields['password'].initial = self.PLACEHOLDER


    def clean_email(self):
        email = self.cleaned_data.get('email') or None  # Normaliza a None si está vacío

        # Si no hay email, simplemente lo retornamos
        if not email:
            return email

        # Si no ha cambiado, no validamos duplicados
        if self.instance and email == self.instance.email:
            return email

        # Validar si ya existe en otro usuario
        if User.objects.exclude(pk=self.instance.pk).filter(email=email).exists():
            raise forms.ValidationError("Este email ya está en uso.")

        return email

    def clean_password(self):
        """
        - Si el campo viene vacío o coincide con el PLACEHOLDER, devolvemos la contraseña actual.
        - Si contiene otro valor, asumimos que es la nueva contraseña en texto plano.
        """
        pw = self.cleaned_data.get('password')
        # Si estamos editando y no se ingresó nada o sólo los asteriscos, mantener la contraseña
        if self.instance and self.instance.pk:
            if not pw or pw == self.PLACEHOLDER:
                return self.instance.password
        return pw  # Podría ser texto plano nuevo o, en teoría, el hash si el admin lo hubiera pegado directamente.

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')

        # Comprobamos si la contraseña ingresada está cifrada
        if password and not password.startswith('pbkdf2_sha256$'):
            user.set_password(password)  # Solo cifrar la contraseña si no está ya cifrada
        else:
            # Mantener la contraseña existente si no se ingresó una nueva o si ya está cifrada
            user.password = self.instance.password

        if commit:
            user.save()
        return user
    
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['nivel_usuario', 'tipo_usuario', 'avisos', 'is_master']
        widgets = {
            'nivel_usuario': forms.Select(),
            'avisos': forms.CheckboxInput(),
            'is_master': forms.CheckboxInput()
        }

    def __init__(self, *args, comunidad=None, permitted_types=None, **kwargs):
        super().__init__(*args, **kwargs)

        # Establece las opciones permitidas en el campo 'nivel_usuario'
        if permitted_types:
            self.fields['nivel_usuario'].choices = [
                (x, x) for x, _ in UserProfile.NIVEL_USUARIO_CHOICES if x in permitted_types
            ]
        else:
            self.fields['nivel_usuario'].choices = UserProfile.NIVEL_USUARIO_CHOICES



            
            
# @receiver(post_save, sender=User)
# def create_or_update_user_profile(sender, instance, created, **kwargs):
#     if created:
#         UserProfile.objects.create(user=instance)
#     else:
#         # Actualizar perfil si ya existe
#         UserProfile.objects.update_or_create(user=instance)
    
    

class DispositivosForm(forms.ModelForm):
    class Meta:
        model = Dispositivos
        fields = [
            'comunidad', 
            'dispositivo', 
            'numserie',  # Nuevo campo
            'numentradas',  # Nuevo campo
            'numsalidas',  # Nuevo campo
            'gateway',  # Nuevo campo
            'emergencypassword',  # Nuevo campo
            'protocolo', 
            'ipadress', 
            'puerto', 
            'timeout', 
            'mascara', 
            'numero_puerta', 
            'lectores', 
            'descripcion', 
            'activo',
            'pro',
            'firmversion'
        ]        
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'activo': forms.CheckboxInput(), 
            'pro': forms.CheckboxInput(), 

        }

    def __init__(self, *args, **kwargs):
        comunidades_permitidas = kwargs.pop('comunidades_permitidas', None)
        super().__init__(*args, **kwargs)
        
        if comunidades_permitidas is not None:
            self.fields['comunidad'].queryset = comunidades_permitidas
        else:
            self.fields['comunidad'].queryset = Comunidad.objects.all().order_by('comunidad')
        
        if self.instance and self.instance.pk:
            # Si estamos editando un dispositivo existente, deshabilitamos 'comunidad'
            self.fields['comunidad'].disabled = True

    def clean_timeout(self):
        timeout = self.cleaned_data.get('timeout')
        # Si el usuario no ha rellenado timeout (o vino como None), forzamos 0
        if timeout in (None, ''):
            return 0
        return timeout
    
    def clean_numentradas(self):
        numentradas = self.cleaned_data.get('numentradas')
        if numentradas in (None, ''):
            return 0
        return numentradas

    def clean_numsalidas(self):
        numsalidas = self.cleaned_data.get('numsalidas')
        if numsalidas in (None, ''):
            return 0
        return numsalidas

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.instance and self.instance.pk:
            # Al editar, aseguramos que 'comunidad' no cambie
            instance.comunidad = self.instance.comunidad
        else:
            # Al crear, 'comunidad' viene del formulario
            instance.comunidad = self.cleaned_data['comunidad']
        if commit:
            instance.save()
        return instance



class PuertasForm(forms.ModelForm): 

    instalaciones = forms.ModelChoiceField(
        queryset=Instalaciones.objects.all(),
        required=False       # <-- ¡importante!
    )

    class Meta:
        model = Puertas
        fields = ['dispositivo', 'puerta', 'descripcion', 'instalaciones', 'numpuerta', 'segundos_puerta', 'permitir_link', 'tipo_acceso']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'numpuerta': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'segundos_puerta': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'permitir_link': forms.CheckboxInput(),
            'tipo_acceso': forms.Select(attrs={'class': 'form-control'}),

        }

    def clean_numpuerta(self):
        numpuerta = self.cleaned_data.get('numpuerta')
        if numpuerta is not None and numpuerta < 0:
            raise forms.ValidationError("El número de puerta no puede ser negativo.")
        return numpuerta
    
    def __init__(self, *args, **kwargs):
        comunidades_permitidas = kwargs.pop('comunidades_permitidas', None)
        super().__init__(*args, **kwargs)

        # Hacer que el campo instalaciones no sea obligatorio
        self.fields['instalaciones'].required = False

        if self.instance and self.instance.pk:
            # Estamos editando una instancia existente
            # Deshabilitar los campos 'dispositivo' e 'instalaciones'
            self.fields['dispositivo'].disabled = True
            # En este caso, no tenemos el campo 'comunidad' en el formulario
            # pero podemos manejarlo en la plantilla
        else:
            # Estamos creando una nueva instancia
            comunidad_id = self.data.get('comunidad') or None

            if comunidad_id:
                try:
                    comunidad = Comunidad.objects.get(id=comunidad_id)
                    self.fields['dispositivo'].queryset = Dispositivos.objects.filter(comunidad=comunidad)
                    self.fields['instalaciones'].queryset = Instalaciones.objects.filter(comunidad=comunidad)
                except Comunidad.DoesNotExist:
                    self.fields['dispositivo'].queryset = Dispositivos.objects.none()
                    self.fields['instalaciones'].queryset = Instalaciones.objects.none()
            else:
                self.fields['dispositivo'].queryset = Dispositivos.objects.none()
                self.fields['instalaciones'].queryset = Instalaciones.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        instalaciones = cleaned_data.get('instalaciones')
        nombre_puerta = cleaned_data.get('puerta')  # ← Recuperar el nombre de la puerta

        print("Cleaned Data:", cleaned_data)  # Verifica que 'instalaciones' está presente y es el valor correcto
        print("Valor de instalaciones en cleaned_data:", instalaciones)

        if self.instance and self.instance.pk:
            # Solo sobrescribimos si `instalaciones` en `cleaned_data` está vacío
            if not cleaned_data.get('instalaciones'):
                cleaned_data['dispositivo'] = self.instance.dispositivo
                cleaned_data['instalaciones'] = self.instance.instalaciones
        else:
            # Validaciones al crear
            dispositivo = cleaned_data.get('dispositivo')
            instalaciones = cleaned_data.get('instalaciones')
            comunidad_id = self.data.get('comunidad')

            if comunidad_id:
                try:
                    comunidad = Comunidad.objects.get(id=comunidad_id)
                except Comunidad.DoesNotExist:
                    self.add_error('dispositivo', 'Comunidad inválida.')
                    return cleaned_data
            else:
                self.add_error('dispositivo', 'Debe seleccionar una comunidad.')
                return cleaned_data

            # Validamos que el dispositivo pertenece a la comunidad seleccionada
            if dispositivo and dispositivo.comunidad != comunidad:
                self.add_error('dispositivo', 'El dispositivo no pertenece a la comunidad seleccionada.')

            # Validamos que la instalación pertenece a la comunidad seleccionada
            if instalaciones and instalaciones.comunidad != comunidad:
                self.add_error('instalaciones', 'La instalación no pertenece a la comunidad seleccionada.')

        # Verifica si instalaciones viene en el cleaned_data -_> Esto obliga a Instalaciones a ser obligatorio
        # if not instalaciones:
        #     self.add_error('instalaciones', 'El campo Instalaciones es obligatorio o no se ha recibido correctamente.')

        print("Cleaned Data:", cleaned_data)  # Verifica que 'instalaciones' está presente y es el valor correcto
        print("Valor de instalaciones en cleaned_data:", instalaciones)
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)

        # Asigna explícitamente el valor de `instalaciones` de `cleaned_data`
        if 'instalaciones' in self.cleaned_data:
            instance.instalaciones = self.cleaned_data['instalaciones']
        
        print("Instalaciones en instancia antes de guardar:", instance.instalaciones)

        if commit:
            instance.save()
        return instance
    
    def clean_numpuerta(self):
        numpuerta = self.cleaned_data.get('numpuerta')
        dispositivo = self.cleaned_data.get('dispositivo')

        if dispositivo and numpuerta:
            # Verificar si ya existe una puerta con el mismo número en el mismo dispositivo
            if Puertas.objects.filter(dispositivo=dispositivo, numpuerta=numpuerta).exclude(pk=self.instance.pk).exists():
                raise ValidationError(
                    f"El número de puerta {numpuerta} ya está asignado al dispositivo {dispositivo}."
                )
        return numpuerta

    def clean_puerta(self):
        nombre_puerta = self.cleaned_data.get('puerta')
        dispositivo = self.cleaned_data.get('dispositivo')

        if dispositivo and nombre_puerta:
            instalacion = getattr(dispositivo, 'instalacion', None)
            if instalacion:
                # Verificar si ya existe una puerta con el mismo nombre en la misma instalación
                if Puertas.objects.filter(
                    dispositivo__instalacion=instalacion,
                    puerta=nombre_puerta
                ).exclude(pk=self.instance.pk).exists():
                    raise ValidationError(
                        f"Ya existe una puerta con el nombre '{nombre_puerta}' en la instalación '{instalacion}'."
                    )
        return nombre_puerta



# class PuertasBloquesForm(forms.ModelForm):
#     class Meta:
#         model = PuertasBloques
#         fields = ['puerta', 'comunidad', 'bloque']
#         widgets = {
#             'puerta': forms.Select(attrs={'class': 'form-control'}),
#             'comunidad': forms.Select(attrs={'class': 'form-control'}),
#             'bloque': forms.Select(attrs={'class': 'form-control'}),
#         }

class BloqueForm(forms.ModelForm):
    class Meta:
        model = BloqueZonas
        fields = ['comunidad', 'bloque', 'descripcion']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        comunidades_permitidas = kwargs.pop('comunidades_permitidas', None)
        super().__init__(*args, **kwargs)
        self.fields['comunidad'].queryset = Comunidad.objects.all().order_by('comunidad') # Suponiendo que 'zona' es el campo que deseas ordenar
        if comunidades_permitidas is not None:
            self.fields['comunidad'].queryset = comunidades_permitidas  



class BloqueZonasForm(forms.ModelForm):
    class Meta:
        model = BloqueZonas
        fields = ['bloque', 'descripcion']
        widgets = {
            'bloque': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
        }


            
class ComunidadForm(forms.ModelForm):
    class Meta:
        model = Comunidad
        fields = ['comunidad', 'descripcion', 'zona', 'tipo_usuario_defecto', 'maximo_llaves_usuario', 'maximo_llaves_vivienda']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'tipo_usuario_defecto': forms.Select(),  # Asegúrate de que el widget sea adecuado
            'maximo_llaves_usuario': forms.NumberInput(attrs={'min': 0}),
            'maximo_llaves_vivienda': forms.NumberInput(attrs={'min': 0}),

        }
        
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # siempre cargamos zonas
        self.fields['zona'].queryset = ZonaGeo.objects.all().order_by('zona')

        # preparamos queryset base de tipos de usuario
        if user:
            comunidad_ids = ComunidadUsuarioVer.objects.filter(
                usuario=user
            ).values_list('comunidad_id', flat=True)

            if self.instance.pk:
                # modo edición: la instancia ya tiene PK
                self.fields['tipo_usuario_defecto'].queryset = (
                    TipoUsuario.objects
                    .filter(comunidad_id=self.instance)
                    .order_by('nombre')
                )
            else:
                # modo creación: filtramos por las comunidades del usuario
                self.fields['tipo_usuario_defecto'].queryset = (
                    TipoUsuario.objects
                    .filter(comunidad_id__in=comunidad_ids)
                    .order_by('nombre')
                )
        else:
            self.fields['tipo_usuario_defecto'].queryset = TipoUsuario.objects.none()

        if not self.instance.pk:
            self.fields['tipo_usuario_defecto'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance
    

class ComunidadUsuarioVerForm(forms.ModelForm):
    class Meta:
        model = ComunidadUsuarioVer
        fields = ['comunidad']

    def __init__(self, *args, user=None, **kwargs):
        # extrae initial antes de llamar a super
        initial_comunidad = kwargs.get('initial', {}).get('comunidad')
        super().__init__(*args, **kwargs)

        # 1) queryset base según tu lógica
        if user and (user.is_superuser or user.userprofile.nivel_usuario == 'Administrador'):
            base_qs = Comunidad.objects.all()
        elif user:
            user_coms = ComunidadUsuarioVer.objects.filter(usuario=user) \
                                                  .values_list('comunidad_id', flat=True)
            base_qs = Comunidad.objects.filter(pk__in=user_coms)
        else:
            base_qs = Comunidad.objects.none()

        # 2) si había initial, añádela al queryset
        if initial_comunidad:
            inicial_qs = Comunidad.objects.filter(pk=initial_comunidad)
            base_qs = (base_qs | inicial_qs).distinct()

        self.fields['comunidad'].queryset = base_qs

        # 3) y ponla como valor inicial
        if initial_comunidad:
            self.fields['comunidad'].initial = initial_comunidad

        # ✅ Mostrar como "Nombre - ID"
        self.fields['comunidad'].label_from_instance = lambda obj: f"{obj.comunidad} - {obj.id}"

# class ComunidadUsuarioVerForm(forms.ModelForm):
#     class Meta:
#         model = ComunidadUsuarioVer
#         fields = ['usuario', 'comunidad']


class ZonaForm(forms.ModelForm):
    class Meta:
        model = ZonaGeo
        fields = ['zona', 'descripcion']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

class LlavesForm(forms.ModelForm):
    class Meta:
        model = Llaves
        fields = [
            'llave',
            'descripcion',
            'codigo',
            'codigo_hex',
            'codigo_hex_invertido',
            'activo',
            'usuario',
            'comentario_baja',
            'rota' 

        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'activo': forms.CheckboxInput(),
            'rota': forms.CheckboxInput(),

            'comentario_baja': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Ej: Llave Perdida...'}),

        }


class PermisosForm(forms.ModelForm):
    class Meta:
        model = PermisosPuertas
        fields = [
            'puerta', 'llave','horario'
        ]

class PermisosNoLlaveForm(forms.ModelForm):
    class Meta:
        model = PermisosPuertas
        fields = ['puerta', 'horario']  # Incluye los campos necesarios

    def __init__(self, *args, **kwargs):
        # Obtener el usuario del kwargs para aplicar filtros
        user = kwargs.pop('user', None) 
        super().__init__(*args, **kwargs)

        if user:
            # Filtrar puertas por las comunidades del usuario
            comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
            comunidades_ids = comunidades_usuario.values_list('id', flat=True)

            # Filtrar el queryset de puertas utilizando instalaciones__comunidad
            self.fields['puerta'].queryset = Puertas.objects.filter(instalaciones__comunidad__in=comunidades_ids)

            # Filtrar horarios por las comunidades del usuario
            self.fields['horario'].queryset = Horarios.objects.filter(comunidad_id__in=comunidades_ids, accion__isnull=True)


class ViviendaForm(forms.ModelForm):
    class Meta:
        model = Vivienda
        fields = ['bloque', 'vivienda', 'descripcion', 'tipo']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        comunidades_filtradas = kwargs.pop('comunidades_filtradas', None)
        super().__init__(*args, **kwargs)
        
        if comunidades_filtradas is not None:
            self.fields['comunidad'].queryset = comunidades_filtradas

    def clean_vivienda(self):
        nombre_vivienda = self.cleaned_data.get('vivienda')
        bloque_seleccionado = self.cleaned_data.get('bloque')

        # Empezamos con todos los objetos que tengan el mismo nombre y bloque
        qs = Vivienda.objects.filter(
            vivienda=nombre_vivienda,
            bloque=bloque_seleccionado
        )

        # Si estamos editando (existe self.instance.pk), excluimos esa misma instancia
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise ValidationError(
                "Una vivienda con ese nombre ya existe en el bloque seleccionado."
            )
        return nombre_vivienda

class ViviendaFormSinComunidad(forms.ModelForm):
    class Meta:
        model = Vivienda
        fields = ['bloque', 'vivienda', 'descripcion', 'tipo']
        widgets = {
            'bloque': forms.Select(attrs={'class': 'form-control'}),
            'vivienda': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo': forms.TextInput(attrs={'class': 'form-control'}),
        }
        
    def __init__(self, *args, **kwargs):
        comunidad = kwargs.pop('comunidad', None)
        super().__init__(*args, **kwargs)

        # Filtrar bloques por comunidad si se pasa como argumento
        if comunidad is not None:
            self.fields['bloque'].queryset = BloqueZonas.objects.filter(comunidad=comunidad)
        else:
            self.fields['bloque'].queryset = BloqueZonas.objects.none()  # nada si no se pasa comunidad

    def clean_vivienda(self):
        nombre_vivienda = self.cleaned_data.get('vivienda')
        bloque_seleccionado = self.cleaned_data.get('bloque')

        # Empezamos con todos los objetos que tengan el mismo nombre y bloque
        qs = Vivienda.objects.filter(
            vivienda=nombre_vivienda,
            bloque=bloque_seleccionado
        )

        # Si estamos editando (existe self.instance.pk), excluimos esa misma instancia
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise ValidationError(
                "Una vivienda con ese nombre ya existe en el bloque seleccionado."
            )
        return nombre_vivienda

class ViviendaUsuarioForm(forms.ModelForm):
    class Meta:
        model = ViviendaUsuario
        fields = ['usuario','vivienda', 'master']
        widgets = {
            'master': forms.CheckboxInput(),
        }



class HorariosForm(forms.ModelForm):
    class Meta:
        model = Horarios
        fields = '__all__'

        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),

        }

    def __init__(self, *args, **kwargs):
        comunidades_permitidas = kwargs.pop('comunidades_permitidas', None)
        super().__init__(*args, **kwargs)
        # Filtrar comunidades si se han pasado
        if comunidades_permitidas is not None:
            self.fields['comunidad'].queryset = comunidades_permitidas

class Horarios2Form(forms.ModelForm):
    class Meta:
        model = Horarios2
        exclude = ('horario_padre','comunidad')
        widgets = {
            'fecha_aplicacion': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',  # le metes aquí la clase
                }
            ),
            'fecha_finalizacion': forms.DateInput
                (attrs={  # ← NUEVO
                    'type': 'date',
                    'class': 'form-control',
            }),
            'descripcion': forms.Textarea(
                attrs={
                    'rows': 3,
                    'class': 'form-control',
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_aplicacion')
        fecha_fin = cleaned_data.get('fecha_finalizacion')
        nombre = cleaned_data.get('nombre')

        horario_padre = self.initial.get('horario_padre')

        if not fecha_inicio or not fecha_fin:
            return cleaned_data  # los errores de campo se mostrarán por separado

        if fecha_inicio > fecha_fin:
            raise ValidationError("La fecha de inicio no puede ser posterior a la de finalización.")

        # Verificar solapamiento
        solapados = Horarios2.objects.filter(horario_padre=horario_padre).exclude(pk=self.instance.pk).filter(
            fecha_aplicacion__lte=fecha_fin,
            fecha_finalizacion__gte=fecha_inicio
        )

        if solapados.exists():
            conflicto = solapados.first()
            mensaje = (
                f"Las fechas se solapan con el horario secundario "
                f"'{conflicto.nombre}' del {conflicto.fecha_aplicacion.strftime('%d/%m/%Y')} "
                f"al {conflicto.fecha_finalizacion.strftime('%d/%m/%Y')}. "
                f"Intentaste crear uno del {fecha_inicio.strftime('%d/%m/%Y')} "
                f"al {fecha_fin.strftime('%d/%m/%Y')}."
            )
            raise ValidationError(mensaje)

        # Verificación de duplicado por nombre dentro del mismo padre
        if nombre:
            duplicados = Horarios2.objects.filter(nombre=nombre, horario_padre=horario_padre)
            if self.instance.pk:
                duplicados = duplicados.exclude(pk=self.instance.pk)
            if duplicados.exists():
                self.add_error('nombre', f"Ya existe un horario secundario llamado '{nombre}' para este horario padre.")

        return cleaned_data
    

class AperturaPinHorarioForm(forms.ModelForm):
    class Meta:
        model = AperturaPinHorario
        fields = ['horario', 'pin', 'user']  # Incluimos el campo 'user'
        widgets = {
            'horario': forms.Select(attrs={
                'class': 'form-control',
                'id':    'horario_pin_select',
            }),            
            'pin': forms.TextInput(attrs={'class': 'form-control'}),
            'user': forms.Select(attrs={'class': 'form-control'})  # Widget para 'user'
        
        }

    def get_permitted_user_types(self, tipo_actual):
        jerarquia = {
            'Administrador': ['Administrador', 'Gestor Avanzado', 'Gestor', 'Usuario'],
            'Gestor Avanzado': ['Gestor', 'Usuario'],
            'Gestor': ['Usuario'],
            'Usuario': []
        }
        return jerarquia.get(tipo_actual, [])

    def __init__(self, *args, user=None, puerta=None, comunidad=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.puerta = puerta

        # 1) Horarios por comunidad
        if comunidad:
            self.fields['horario'].queryset = Horarios.objects.filter(
                comunidad=comunidad,
                accion__isnull=True
            )
        else:
            self.fields['horario'].queryset = Horarios.objects.none()

        # 2) Usuarios por comunidad **y** jerarquía
        if comunidad and user:
            # a) niveles permitidos para el user logueado
            nivel_actual = getattr(user.userprofile, 'nivel_usuario', None)
            permitidos = self.get_permitted_user_types(nivel_actual)

            if permitidos:
                # b) usuarios en la comunidad Y con nivel in permitidos
                comunidad_qs = ComunidadUsuarioVer.objects.filter(comunidad=comunidad)
                self.fields['user'].queryset = User.objects.filter(
                    id__in=comunidad_qs.values_list('usuario_id', flat=True),
                    userprofile__nivel_usuario__in=permitidos
                ).distinct()
            else:
                self.fields['user'].queryset = User.objects.none()
        else:
            self.fields['user'].queryset = User.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        horario = cleaned_data.get('horario')
        pin     = cleaned_data.get('pin')
        user    = cleaned_data.get('user')
        puerta  = self.puerta

        if pin and puerta and AperturaPinHorario.objects.filter(pin=pin, puerta=puerta).exists():
            raise forms.ValidationError('No puede existir una puerta con el mismo PIN dos veces.')

        return cleaned_data
    
class AperturaPinHorarioUsuarioForm(forms.ModelForm):
    class Meta:
        model = AperturaPinHorario
        fields = ['puerta', 'horario', 'pin']  # Incluimos los campos 'puerta', 'horario', y 'pin'
        widgets = {
            'puerta': forms.Select(attrs={'class': 'form-control'}),
            'horario': forms.Select(attrs={'class': 'form-control'}),
            'pin': forms.TextInput(attrs={'class': 'form-control'})
        }

    def __init__(self, *args, user=None, comunidad=None, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filtrar las puertas y horarios por la comunidad seleccionada
        if comunidad:
            # Filtrar las puertas por la comunidad seleccionada
            self.fields['puerta'].queryset = Puertas.objects.filter(dispositivo__comunidad=comunidad)

            # Filtrar los horarios por la comunidad seleccionada
            self.fields['horario'].queryset = Horarios.objects.filter(comunidad=comunidad, accion__isnull=True,instalaciones__isnull=True)
        else:
            self.fields['puerta'].queryset = Puertas.objects.none()
            self.fields['horario'].queryset = Horarios.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        puerta = cleaned_data.get('puerta')
        horario = cleaned_data.get('horario')
        pin = cleaned_data.get('pin')
        user = self.initial.get('user')  # Obtenemos el usuario desde los argumentos iniciales

        # Validar si ya existe una combinación de PIN y puerta
        if pin and puerta and AperturaPinHorario.objects.filter(pin=pin, puerta=puerta).exists():
            raise forms.ValidationError('No puede existir una puerta con el mismo PIN dos veces.')
        
        # Validar si ya existe una combinación de PIN y puerta
        if pin and puerta and user and AperturaPinHorario.objects.filter(pin=pin, puerta=puerta, user=user).exists():
            raise forms.ValidationError('No se puede asignar la misma puerta, horario y PIN para el mismo usuario.')

        return cleaned_data


class PeticionesForm(forms.ModelForm):
    class Meta:
        model = Peticiones
        fields = ['comunidad','descripcion', 'estado', 'puerta', 'llave', 'dispositivo', 'horario', 'instalaciones', 'user', 'tipo_usuario', 'vacaciones']
        widgets = {
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
        }

        
class PermisosTiposUsuariosForm(forms.ModelForm):
    class Meta:
        model = PermisosTiposUsuarios
        fields = ['puerta', 'horario', 'tipo_usuario']

    def __init__(self, *args, **kwargs):
        comunidades_usuario = kwargs.pop('comunidades_usuario', None)
        super().__init__(*args, **kwargs)

        if comunidades_usuario:
            # Filtrar las puertas basadas en las comunidades del usuario
            self.fields['puerta'].queryset = Puertas.objects.filter(instalaciones__comunidad__in=comunidades_usuario)

class PermisosTiposUsuariosFormNoPuerta(forms.ModelForm):
    class Meta:
        model = PermisosTiposUsuarios
        fields = ['tipo_usuario', 'horario']

    def __init__(self, *args, **kwargs):
        comunidad = kwargs.pop('comunidad', None)
        super().__init__(*args, **kwargs)
        if comunidad:
            # Filtrar tipo_usuario y horario por comunidad
            self.fields['tipo_usuario'].queryset = TipoUsuario.objects.filter(comunidad=comunidad)
            self.fields['horario'].queryset = Horarios.objects.filter(comunidad=comunidad, accion__isnull=True, instalaciones__isnull=True)


class PermisosTiposUsuariosFormNoTipoUsuario(forms.ModelForm):
    class Meta:
        model = PermisosTiposUsuarios
        fields = ['puerta', 'horario']

    def __init__(self, *args, **kwargs):
        comunidad = kwargs.pop('comunidad', None)
        super().__init__(*args, **kwargs)

        if comunidad:
            # Filtrar las puertas basadas en la comunidad
            self.fields['puerta'].queryset = Puertas.objects.filter(instalaciones__comunidad=comunidad)
            # Filtrar los horarios basados en la comunidad
            self.fields['horario'].queryset = Horarios.objects.filter(comunidad=comunidad, accion__isnull=True, instalaciones__isnull=True)



class TipoUsuarioForm(forms.ModelForm):
    class Meta:
        model = TipoUsuario
        fields = ['nombre', 'comunidad_id', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del Tipo de Usuario'}),
            'comunidad_id': forms.Select(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Descripción', 'rows': 3}),

        }

    def __init__(self, *args, **kwargs):
        comunidades_permitidas = kwargs.pop('comunidades_permitidas', None)
        super().__init__(*args, **kwargs)

        # Filtrar las comunidades si se proporcionaron
        if comunidades_permitidas:
            self.fields['comunidad_id'].queryset = comunidades_permitidas

class InstalacionesForm(forms.ModelForm):
    class Meta:
        model = Instalaciones
        fields = [
            'nombre', 'comunidad', 'conbonocantidad', 'conbonofecha', 'accion', 'max_dias_reserva_usuario',
            'lunes_desde_1', 'lunes_hasta_1',
            'martes_desde_1', 'martes_hasta_1',
            'miercoles_desde_1', 'miercoles_hasta_1',
            'jueves_desde_1', 'jueves_hasta_1',
            'viernes_desde_1', 'viernes_hasta_1',
            'sabado_desde_1', 'sabado_hasta_1',
            'domingo_desde_1', 'domingo_hasta_1',

            'lunes_desde_2', 'lunes_hasta_2',
            'martes_desde_2', 'martes_hasta_2',
            'miercoles_desde_2', 'miercoles_hasta_2',
            'jueves_desde_2', 'jueves_hasta_2',
            'viernes_desde_2', 'viernes_hasta_2',
            'sabado_desde_2', 'sabado_hasta_2',
            'domingo_desde_2', 'domingo_hasta_2',


            'min_antes_aper_entrada', 'min_despues_aper_salida', 'es_reservable_sin_bonos', 'es_reservable_con_bonos'

        ]

        widgets = {
            'conbonocantidad': forms.CheckboxInput(),
            'conbonofecha': forms.CheckboxInput(),
            'es_reservable_sin_bonos': forms.CheckboxInput(),
            'es_reservable_con_bonos': forms.CheckboxInput(),

        }

    def __init__(self, *args, **kwargs):
        comunidades_permitidas = kwargs.pop('comunidades_permitidas', None)
        super().__init__(*args, **kwargs)
        # Filtrar comunidades si se han pasado
        if comunidades_permitidas is not None:
            self.fields['comunidad'].queryset = comunidades_permitidas

        if self.instance and self.instance.pk:
            # Si estamos editando una instancia existente, deshabilitar el campo 'comunidad'
            self.fields['comunidad'].disabled = True

    def clean(self):
        cleaned_data = super().clean()
        if self.instance and self.instance.pk:
            # Al actualizar, aseguramos que el campo 'comunidad' no cambie
            cleaned_data['comunidad'] = self.instance.comunidad
        return cleaned_data
    
    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        comunidad = self.cleaned_data.get('comunidad')

        if not nombre or not comunidad:
            return nombre  # Saltamos validación si faltan datos

        qs = Instalaciones.objects.filter(nombre__iexact=nombre, comunidad=comunidad)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            self.add_error('nombre', "Ya existe una instalación con este nombre en esta comunidad.")
        return nombre


class BonoCantidadForm(forms.ModelForm):
    class Meta:
        model = BonoCantidad
        fields = ['estado', 'cantidad_pedida', 'cantidad_gastada', 'fecha_caducidad', 'instalacion', 'user', 'nocaduca', 'horario', 'activado']

        widgets = {
            'estado': forms.Select(choices=BonoCantidad.ESTADO_CHOICES),
            'cantidad_pedida': forms.NumberInput(attrs={'class': 'form-control'}),
            'cantidad_gastada': forms.NumberInput(attrs={'class': 'form-control'}),
            'fecha_caducidad': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'instalacion': forms.Select(attrs={'class': 'form-control'}),
            'user': forms.Select(attrs={'class': 'form-control'}),
            'nocaduca': forms.CheckboxInput(),  # Usa un Checkbox para el campo de avisos
            'activado': forms.CheckboxInput(),  # Usa un Checkbox para el campo de avisos

        }
        
    def __init__(self, *args, **kwargs):
        usuario = kwargs.pop('usuario', None)
        comunidad_id = kwargs.pop('comunidad_id', None)  # ← interceptamos el argumento extra
        super().__init__(*args, **kwargs)

        if usuario is not None:
            comunidades_usuario_ids = ComunidadUsuarioVer.objects.filter(usuario=usuario).values_list('comunidad_id', flat=True)

            # Si hay comunidad específica, filtramos por ella
            if comunidad_id:
                comunidades_usuario_ids = [comunidad_id]

            # Aplicar filtros
            self.fields['instalacion'].queryset = Instalaciones.objects.filter(comunidad__in=comunidades_usuario_ids)
            usuarios_ids = ComunidadUsuarioVer.objects.filter(comunidad__in=comunidades_usuario_ids).values_list('usuario_id', flat=True)
            self.fields['user'].queryset = User.objects.filter(id__in=usuarios_ids)

        # Deshabilitar los campos al editar
        if self.instance and self.instance.pk:
            self.fields['instalacion'].disabled = True
            self.fields['user'].disabled = True
            self.fields['horario'].disabled = True



class BonoFechaForm(forms.ModelForm):
    class Meta:
        model = BonoFecha
        fields = ['estado', 'fecha_inicio', 'dias', 'fecha_caducidad', 'instalacion', 'user', 'horario', 'activado']
        widgets = {
            'estado': forms.Select(choices=BonoFecha.ESTADO_CHOICES),
            'fecha_inicio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_caducidad': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'instalacion': forms.Select(attrs={'class': 'form-control'}),
            'user': forms.Select(attrs={'class': 'form-control'}),
            'activado': forms.CheckboxInput(),  # Usa un Checkbox para el campo de avisos

        }

    def __init__(self, *args, **kwargs):
        usuario = kwargs.pop('usuario', None)
        comunidad_id = kwargs.pop('comunidad_id', None)  # ← interceptamos el argumento extra
        super().__init__(*args, **kwargs)

        if usuario is not None:
            comunidades_usuario_ids = ComunidadUsuarioVer.objects.filter(usuario=usuario).values_list('comunidad_id', flat=True)

            # Si hay comunidad específica, filtramos por ella
            if comunidad_id:
                comunidades_usuario_ids = [comunidad_id]

            # Aplicar filtros
            self.fields['instalacion'].queryset = Instalaciones.objects.filter(comunidad__in=comunidades_usuario_ids)
            usuarios_ids = ComunidadUsuarioVer.objects.filter(comunidad__in=comunidades_usuario_ids).values_list('usuario_id', flat=True)
            self.fields['user'].queryset = User.objects.filter(id__in=usuarios_ids)

        # Deshabilitar los campos al editar
        if self.instance and self.instance.pk:
            self.fields['instalacion'].disabled = True
            self.fields['user'].disabled = True
            self.fields['horario'].disabled = True




class PermisosIntalacionesLlavesForm(forms.ModelForm):
    class Meta:
        model = PermisosIntalacionesLlaves
        fields = ['instalaciones', 'horario', 'llaves']
        widgets = {
            'instalaciones': forms.Select(attrs={'class': 'form-control'}),
            'horario': forms.Select(attrs={'class': 'form-control'}),
            'llaves': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(PermisosIntalacionesLlavesForm, self).__init__(*args, **kwargs)
        self.fields['llaves'].queryset = Llaves.objects.select_related('usuario').all()
        self.fields['llaves'].label_from_instance = lambda obj: (
            f"{obj.llave} --- ({obj.usuario.get_full_name() or obj.usuario.username})"
        )
        if self.instance and self.instance.pk:
            # Si estamos editando una instancia existente, deshabilitar los campos
            self.fields['instalaciones'].disabled = True
            self.fields['llaves'].disabled = True

        

    def clean(self):
        cleaned_data = super().clean()
        if self.instance and self.instance.pk:
            # Asegurar que los campos no cambien al editar
            cleaned_data['instalaciones'] = self.instance.instalaciones
            cleaned_data['llaves'] = self.instance.llaves
        return cleaned_data

class PermisosIntalacionesTipoUsuariosForm(forms.ModelForm):
    class Meta:
        model = PermisosIntalacionesTipoUsuarios
        fields = ['instalaciones', 'horario', 'tipo_usuario']
        widgets = {
            'instalaciones': forms.Select(attrs={'class': 'form-control'}),
            'horario': forms.Select(attrs={'class': 'form-control'}),
            'tipo_usuario': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        instalaciones = cleaned_data.get('instalaciones')
        tipo_usuario = cleaned_data.get('tipo_usuario')
        horario = cleaned_data.get('horario')

        if instalaciones and tipo_usuario and horario:
            qs = PermisosIntalacionesTipoUsuarios.objects.filter(
                instalaciones=instalaciones,
                tipo_usuario=tipo_usuario,
                horario=horario
            )
            if self.instance.pk:
                # Excluir el registro actual en caso de edición
                qs = qs.exclude(pk=self.instance.pk)

            if qs.exists():
                raise forms.ValidationError(
                    'Ya existe un permiso con esta combinación de instalación, tipo de usuario y horario.'
                )

        return cleaned_data

class PermisoTipoUsuarioForm(forms.ModelForm):
    class Meta:
        model = PermisosIntalacionesTipoUsuarios
        fields = ['horario', 'tipo_usuario']  # Incluye los campos que necesitas

class PermisoTipoUsuarioFormSinTipoUsuario(forms.ModelForm):
    class Meta:
        model = PermisosIntalacionesTipoUsuarios
        fields = ['instalaciones', 'horario']

    def __init__(self, *args, **kwargs):
        comunidad = kwargs.pop('comunidad', None)
        super().__init__(*args, **kwargs)
        if comunidad:
            # Filtrar las puertas basadas en la comunidad
            self.fields['instalaciones'].queryset = Instalaciones.objects.filter(comunidad=comunidad)
            # Filtrar los horarios basados en la comunidad
            self.fields['horario'].queryset = Horarios.objects.filter(comunidad=comunidad, accion__isnull=True)

class AvisoForm(forms.ModelForm):
    class Meta:
        model = Aviso
        fields = ['comunidad', 'tipo', 'titulo', 'mensaje']
        widgets = {
            'mensaje': forms.Textarea(attrs={'rows': 4}),
        }

class VacacionesForm(forms.ModelForm):
    class Meta:
        model = Vacaciones
        fields = '__all__'
        widgets = {
            'dia_anyo_festivo': DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d'  # <-- este formato es esencial para que el input cargue el valor
            ),            
            'tipo_festivo': forms.Select(choices=Vacaciones.TIPO_FESTIVO_CHOICES),
            'solo_anyo_aplicacion': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        comunidades_permitidas = kwargs.pop('comunidades_permitidas', None)
        super().__init__(*args, **kwargs)

        # Establecer formato inicial si ya existe valor
        if self.instance and self.instance.dia_anyo_festivo:
            self.initial['dia_anyo_festivo'] = self.instance.dia_anyo_festivo.strftime('%Y-%m-%d')
            
        # Filtrar comunidades si se han pasado
        if comunidades_permitidas is not None:
            self.fields['comunidad'].queryset = comunidades_permitidas


class HistoricoForm(forms.ModelForm):
    class Meta:
        model = Historico
        fields = ['codigo', 'pin', 'num_puerta', 'usuario', 'llave', 'puerta', 'tipo']

        widgets = {
            'codigo': forms.TextInput(attrs={
                'placeholder': 'Ej. ABC123',
                'class': 'form-control'
            }),            
            'pin': forms.NumberInput(attrs={'placeholder': 'Ej. 5678'}),
            'num_puerta': forms.NumberInput(attrs={'placeholder': 'Ej. 101'}),
            'usuario': forms.Select(),
            'llave': forms.Select(),
            'puerta': forms.Select(),
            'tipo': forms.Select(),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data.get('codigo')
        if codigo is not None and codigo < 0:
            raise forms.ValidationError("El código no puede ser negativo.")
        return codigo

    def clean_pin(self):
        pin = self.cleaned_data.get('pin')
        if pin is not None and pin < 0:
            raise forms.ValidationError("El PIN no puede ser negativo.")
        return pin

    def clean_num_puerta(self):
        num_puerta = self.cleaned_data.get('num_puerta')
        if num_puerta is not None and num_puerta <= 0:
            raise forms.ValidationError("El número de puerta debe ser positivo.")
        return num_puerta
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Para asegurarse de que se envíe el valor de `llave` aunque esté deshabilitado
        if self.instance and self.instance.pk:
            self.fields['llave'].disabled = True
            self.fields['usuario'].disabled = True
            self.fields['codigo'].disabled = True
            self.fields['pin'].disabled = True
            self.fields['puerta'].disabled = True
            self.fields['num_puerta'].disabled = True
            self.fields['tipo'].disabled = True

            


    def clean_llave(self):
        # Forzar a mantener el valor original de la llave si está deshabilitado
        return self.instance.llave
    
    def clean_usuario(self):
        # Forzar a mantener el valor original de la llave si está deshabilitado
        return self.instance.usuario