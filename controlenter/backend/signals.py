from django.db.models.signals import post_save, post_delete, pre_save, pre_delete
from django.dispatch import receiver
from .models import *
import logging
logger = logging.getLogger(__name__)



@receiver(post_save, sender=Dispositivos)
def crear_peticion_dispositivo(sender, instance, created, **kwargs):
    if created:
        descripcion = f"Creado dispositivo '{instance.dispositivo}"

        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            dispositivo=instance,
            comunidad=instance.comunidad  # ← Añadir la comunidad asociada al dispositivo
        )


@receiver(pre_save, sender=Llaves)
def almacenar_estado_anterior(sender, instance, **kwargs):
    """
    Almacena en atributos temporales el valor anterior de todos los campos relevantes.
    """
    if not instance.pk:
        # Creación - almacenar valores actuales como "anteriores"
        instance._previous_activo = instance.activo
        instance._previous_codigo = instance.codigo
        instance._previous_codigo_hex = instance.codigo_hex
        instance._previous_codigo_hex_invertido = instance.codigo_hex_invertido
        return

    try:
        prev = Llaves.objects.get(pk=instance.pk)
        instance._previous_activo = prev.activo
        instance._previous_codigo = prev.codigo
        instance._previous_codigo_hex = prev.codigo_hex
        instance._previous_codigo_hex_invertido = prev.codigo_hex_invertido
    except Llaves.DoesNotExist:
        instance._previous_activo = instance.activo
        instance._previous_codigo = instance.codigo
        instance._previous_codigo_hex = instance.codigo_hex
        instance._previous_codigo_hex_invertido = instance.codigo_hex_invertido

@receiver(post_save, sender=Llaves)
def manejar_cambio_estado_llave(sender, instance, created, **kwargs):
    """
    Tras cada guardado, crea Peticiones cuando:
      - se activa/desactiva la llave
      - cambia cualquiera de sus códigos (normal, hex, hex invertido)
    """
    # 1) Ignoramos la creación inicial
    if created:
        return

    comunidad_obj = ComunidadUsuarioVer.objects.filter(usuario=instance.usuario).first()
    comunidad = comunidad_obj.comunidad if comunidad_obj else None

    # 2) Cambio de activo/inactivo
    prev_act = getattr(instance, '_previous_activo', None)
    if prev_act is not None and prev_act != instance.activo:
        if instance.activo:
            desc = f"Activada la llave '{instance.llave}' del usuario '{instance.usuario.username}'."
        else:
            desc = f"Desactivada la llave '{instance.llave}' del usuario '{instance.usuario.username}'."
        
        Peticiones.objects.create(
            descripcion=desc,
            estado='Pendiente',
            llave=instance,
            user=instance.usuario,
            comunidad=comunidad,
            fecha_creacion=timezone.now()
        )

    # 3) Cambio de código normal
    prev_cod = getattr(instance, '_previous_codigo', None)
    new_cod = instance.codigo
    if prev_cod is not None and prev_cod != new_cod:
        desc = (
            f"Cambiado el codigo de la llave '{instance.llave}' "
            f"del usuario '{instance.usuario.username}' de '{prev_cod}' a '{new_cod}'."
        )
        Peticiones.objects.create(
            descripcion=desc,
            estado='Pendiente',
            llave=instance,
            user=instance.usuario,
            comunidad=comunidad,
            fecha_creacion=timezone.now()
        )



@receiver(post_save, sender=Puertas)
def crear_peticion_puerta(sender, instance, created, **kwargs):
    if created and instance.instalaciones:
        print("DEBUG post_save Puerta:", instance.puerta)

        comunidad = instance.dispositivo.comunidad if instance.dispositivo and instance.dispositivo.comunidad else None
        
        descripcion = f'Puerta creada "{instance.puerta}" asignada a la instalacion "{instance.instalaciones}"'

        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            puerta=instance,
            instalaciones=instance.instalaciones,
            comunidad=comunidad
        )

@receiver(pre_save, sender=Puertas)
def crear_peticion_modificacion_puerta(sender, instance, **kwargs):
    # Si no tiene pk todavía, es una creación, no nos interesa
    if not instance.pk:
        return

    try:
        anterior = Puertas.objects.get(pk=instance.pk)
    except Puertas.DoesNotExist:
        return

    # Comparamos el antiguo segundos_puerta con el nuevo
    if anterior.segundos_puerta != instance.segundos_puerta:
        Peticiones.objects.create(
            descripcion=(
                f"Puerta modificada: " 
                f"segundos_puerta de {anterior.segundos_puerta} a {instance.segundos_puerta}"
            ),
            estado='Pendiente',
            puerta=instance,
            instalaciones=instance.instalaciones,
            comunidad=instance.instalaciones.comunidad
        )


@receiver(post_save, sender=PermisosPuertas)
def crear_peticion_permiso(sender, instance, created, **kwargs):
    if created:
        comunidad = (
            instance.puerta.dispositivo.comunidad
            if instance.puerta and instance.puerta.dispositivo
            else None
        )

        descripcion = (
            f"Permiso puerta '{instance.puerta}' de la llave '{instance.llave}' "
            f"en el horario '{instance.horario}' creado"
        )

        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            puerta=instance.puerta,
            llave=instance.llave,
            horario=instance.horario,
            comunidad=comunidad
        )

# Peticion para cuando se elimina un permiso
@receiver(post_delete, sender=PermisosPuertas)
def crear_peticion_permiso_eliminado(sender, instance, **kwargs):
    comunidad = (
        instance.puerta.dispositivo.comunidad
        if instance.puerta and instance.puerta.dispositivo
        else None
    )

    descripcion = f"Eliminado el permiso puerta '{instance.puerta}' de la llave '{instance.llave}' en el horario '{instance.horario}'"
    Peticiones.objects.create(
        descripcion=descripcion,
        estado='Pendiente',
        puerta=instance.puerta,
        llave=instance.llave,
        horario=instance.horario,
        comunidad=comunidad
    )


@receiver(post_save, sender=AperturaPinHorario)
def crear_peticion_apertura_pin(sender, instance, created, **kwargs):
    if created:
        comunidad = (
            instance.puerta.dispositivo.comunidad
            if instance.puerta and instance.puerta.dispositivo
            else None
        )

        descripcion = f"Apertura PIN para puerta '{instance.puerta}', horario '{instance.horario}' y usuario '{instance.user}' creado"
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            puerta=instance.puerta,
            horario=instance.horario,
            user=instance.user,
            comunidad=comunidad
        )


@receiver(post_delete, sender=AperturaPinHorario)
def crear_peticion_apertura_pin_eliminado(sender, instance, **kwargs):
    comunidad = instance.puerta.dispositivo.comunidad if instance.puerta and instance.puerta.dispositivo else None

    descripcion = f"Apertura PIN para puerta '{instance.puerta}' y horario '{instance.horario}' y usuario '{instance.user}' eliminado"
    Peticiones.objects.create(
        descripcion=descripcion,
        estado='Pendiente',
        puerta=instance.puerta,
        horario=instance.horario,
        user=instance.user,
        comunidad=comunidad
    )



@receiver(post_save, sender=Llaves)
def crear_peticion_añadir_llave(sender, instance, created, **kwargs):
    if created:
        descripcion = f"Creada la llave '{instance.llave}' del usuario '{instance.usuario.username}'"

        # Buscar la comunidad asociada al usuario
        comunidad_usuario = ComunidadUsuarioVer.objects.filter(usuario=instance.usuario).first()
        comunidad = comunidad_usuario.comunidad if comunidad_usuario else None

        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            llave=instance,
            user=instance.usuario,
            comunidad=comunidad
        )


#Esta funcion está en LlavesDelete


# @receiver(pre_delete, sender=Llaves)
# def crear_peticion_eliminar_llave(sender, instance, **kwargs):
#     descripcion = f"Eliminada la llave '{instance.llave}' del usuario '{instance.usuario.username}'."

#     Peticiones.objects.create(
#         descripcion=descripcion,
#         estado='Pendiente',
#         llave=instance,  
#         user=instance.usuario 
#     )

@receiver(pre_save, sender=Llaves)
def crear_peticion_cambio_usuario_llave(sender, instance, **kwargs):
    try:
        llave_anterior = Llaves.objects.get(pk=instance.pk)
    except Llaves.DoesNotExist:
        return

    if llave_anterior.usuario != instance.usuario:
        from django.utils import timezone
        now = timezone.now()
        
        # Obtener nombres completos
        nombre_completo_anterior = f"{llave_anterior.usuario.first_name} {llave_anterior.usuario.last_name}"
        nombre_completo_nuevo = f"{instance.usuario.first_name} {instance.usuario.last_name}"

        # Obtener comunidad del usuario anterior
        comunidad_usuario_anterior = ComunidadUsuarioVer.objects.filter(usuario=llave_anterior.usuario).first()
        comunidad_anterior = comunidad_usuario_anterior.comunidad if comunidad_usuario_anterior else None

        # Obtener comunidad del usuario nuevo
        comunidad_usuario_nuevo = ComunidadUsuarioVer.objects.filter(usuario=instance.usuario).first()
        comunidad_nueva = comunidad_usuario_nuevo.comunidad if comunidad_usuario_nuevo else None

        # PETICIÓN 1: Eliminación de la llave del usuario anterior
        descripcion_eliminacion = (
            f"Eliminar permisos de la llave '{instance.llave}' del usuario "
            f"'{nombre_completo_anterior}' ({llave_anterior.usuario.username})."
        )

        Peticiones.objects.create(
            descripcion=descripcion_eliminacion,
            estado='Pendiente',
            fecha_creacion=now,
            llave=instance,
            user=llave_anterior.usuario,  # Usuario anterior
            comunidad=comunidad_anterior
        )

        # PETICIÓN 2: Creación de la llave para el usuario nuevo
        descripcion_creacion = (
            f"Creada la llave '{instance.llave}' para el usuario "
            f"'{nombre_completo_nuevo}' ({instance.usuario.username})."
        )

        Peticiones.objects.create(
            descripcion=descripcion_creacion,
            estado='Pendiente',
            fecha_creacion=now,
            llave=instance,
            user=instance.usuario,  # Usuario nuevo
            comunidad=comunidad_nueva
        )

@receiver(pre_save, sender=UserProfile)
def crear_peticion_cambio_tipo_usuario(sender, instance, **kwargs):
    try:
        perfil_anterior = UserProfile.objects.get(pk=instance.pk)
    except UserProfile.DoesNotExist:
        return

    if perfil_anterior.tipo_usuario != instance.tipo_usuario:
        usuario = instance.user
        nombre_completo_usuario = f"{usuario.first_name} {usuario.last_name}"

        descripcion = (
            f"Cambio de tipo de usuario para '{nombre_completo_usuario}', "
            f"de '{perfil_anterior.tipo_usuario}' a '{instance.tipo_usuario}'."
        )

        # Obtener la comunidad asociada al usuario
        comunidad_usuario = ComunidadUsuarioVer.objects.filter(usuario=usuario).first()
        comunidad = comunidad_usuario.comunidad if comunidad_usuario else None

        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            user=usuario,
            comunidad=comunidad,
            fecha_creacion=timezone.now()
        )




        
@receiver(post_save, sender=PermisosTiposUsuarios)
def crear_peticion_permisos(sender, instance, created, **kwargs):
    if created:
        descripcion = (
            f"Permiso creado para la puerta '{instance.puerta}' y horario '{instance.horario}' "
            f"para el tipo de usuario '{instance.tipo_usuario}'."
        )

        # Obtener la comunidad a través del dispositivo de la puerta
        comunidad = instance.puerta.dispositivo.comunidad if instance.puerta and instance.puerta.dispositivo else None

        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            puerta=instance.puerta,
            horario=instance.horario,
            tipo_usuario=instance.tipo_usuario,
            comunidad=comunidad
        )

@receiver(post_delete, sender=PermisosTiposUsuarios)
def crear_peticion_permiso_tipo_usuarios_eliminado(sender, instance, **kwargs):
    descripcion = (
        f"Permiso eliminado para la puerta: '{instance.puerta}' y horario '{instance.horario}' "
            f"para el tipo de usuario '{instance.tipo_usuario}'."
    )

    comunidad = instance.puerta.dispositivo.comunidad if instance.puerta and instance.puerta.dispositivo else None

    Peticiones.objects.create(
        descripcion=descripcion,
        estado='Pendiente',
        puerta=instance.puerta,
        horario=instance.horario,
        tipo_usuario=instance.tipo_usuario,
        comunidad=comunidad
    )



@receiver(post_save, sender=PermisosIntalacionesLlaves)
def crear_peticion_permiso_llaves_creado(sender, instance, created, **kwargs):
    if created:
        descripcion = (
            f"Permiso de llave creado: Instalacion '{instance.instalaciones}', "
            f"Horario '{instance.horario}', Llave '{instance.llaves}'"
        )

        comunidad = instance.instalaciones.comunidad


        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            instalaciones=instance.instalaciones,
            horario=instance.horario,
            llave=instance.llaves,
            comunidad=comunidad
        )

@receiver(post_delete, sender=PermisosIntalacionesLlaves)
def crear_peticion_permiso_llaves_eliminado(sender, instance, **kwargs):
    descripcion = (
        f"Permiso de llave eliminado: Instalacion '{instance.instalaciones}', "
        f"Horario '{instance.horario}', Llave '{instance.llaves}'"
    )

    comunidad = instance.instalaciones.comunidad

    Peticiones.objects.create(
        descripcion=descripcion,
        estado='Pendiente',
        instalaciones=instance.instalaciones,
        horario=instance.horario,
        llave=instance.llaves,
        comunidad=comunidad
    )

# Signals for PermisosIntalacionesTipoUsuarios

@receiver(post_save, sender=PermisosIntalacionesTipoUsuarios)
def crear_peticion_permiso_tipo_usuarios_creado(sender, instance, created, **kwargs):
    if created:
        descripcion = (
            f"Permiso de tipo de usuario creado: Instalacion '{instance.instalaciones.nombre}', "
            f"Horario '{instance.horario.nombre}', Tipo de Usuario '{instance.tipo_usuario.nombre}'"
        )

        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            instalaciones=instance.instalaciones,
            horario=instance.horario,
            tipo_usuario=instance.tipo_usuario,
            comunidad=instance.instalaciones.comunidad
        )

@receiver(post_delete, sender=PermisosIntalacionesTipoUsuarios)
def crear_peticion_permiso_tipo_usuarios_eliminado(sender, instance, **kwargs):
    descripcion = (
        f"Permiso de tipo de usuario eliminado: Instalacion '{instance.instalaciones.nombre}', "
        f"Horario '{instance.horario.nombre}', Tipo de Usuario '{instance.tipo_usuario.nombre}'"
    )
    Peticiones.objects.create(
        descripcion=descripcion,
        estado='Pendiente',
        horario=instance.horario,
        instalaciones=instance.instalaciones,
        tipo_usuario=instance.tipo_usuario,
        comunidad=instance.instalaciones.comunidad
    )


@receiver(pre_delete, sender=Llaves)
def crear_peticion_llave_eliminada(sender, instance, **kwargs):
    usuario = instance.usuario
    descripcion = f"Llave '{instance.llave}' del usuario '{usuario.username}' ha sido eliminada."

    # Si el usuario puede pertenecer a varias comunidades, eliges una o creas varias:
    cuv = ComunidadUsuarioVer.objects.filter(usuario=usuario).first()
    if not cuv:
        return

    Peticiones.objects.create(
        descripcion=descripcion,
        estado='Pendiente',
        fecha_creacion=timezone.now(),
        user=usuario,
        llave=instance,            # aún existe en pre_delete
        comunidad=cuv.comunidad
    )


@receiver(post_save, sender=Horarios)
def crear_peticion_horario(sender, instance, created, **kwargs):
    """
    Crea una peticion cuando se crea un nuevo horario.
    """
    if created:  # Verifica que el horario ha sido creado (no actualizado)
        Peticiones.objects.create(
            descripcion=f"Creacion de Horario: {instance.nombre}",
            estado='Pendiente',
            horario=instance,
            comunidad=instance.comunidad  # ← Añadir la comunidad asociada al horario
        )

@receiver(post_save, sender=Vacaciones)
def crear_peticion_vacaciones(sender, instance, created, **kwargs):
    """
    Crea una peticion cuando se crea una nueva vacacion.
    """
    if created:
        Peticiones.objects.create(
            descripcion=f"Creacion de Vacacion: {instance.nombre}",
            estado='Pendiente',
            vacaciones=instance,
            comunidad=instance.comunidad  # ← Aquí asociamos la comunidad
        )




@receiver(pre_save, sender=BonoCantidad)
def crear_peticion_activacion_bono_cantidad(sender, instance, **kwargs):
    try:
        # Obtén el estado anterior del bono
        bono_anterior = BonoCantidad.objects.get(pk=instance.pk)
    except BonoCantidad.DoesNotExist:
        # Si no existe el bono (es una creacion), no hacemos nada
        return

    # Comprobar si el estado cambia de "Pedido" a "Activo"
    if bono_anterior.estado == "Pedido" and instance.estado == "Activo":

        Peticiones.objects.create(
            descripcion=f"Activado el BonoCantidad para la instalacion {instance.instalacion} usuario {instance.user.username} y horario {instance.horario.nombre}",
            estado='Pendiente',
            instalaciones=instance.instalacion,
            user=instance.user,
            horario=instance.horario,
            comunidad=instance.instalacion.comunidad  # ← Aquí asociamos la comunidad
        )

@receiver(pre_save, sender=BonoFecha)
def crear_peticion_activacion_bono_fecha(sender, instance, **kwargs):
    try:
        # Obtén el estado anterior del bono
        bono_anterior = BonoFecha.objects.get(pk=instance.pk)
    except BonoFecha.DoesNotExist:
        # Si no existe el bono (es una creacion), no hacemos nada
        return

    # Comprobar si el estado cambia de "Pedido" a "Activo"
    if bono_anterior.estado == "Pedido" and instance.estado == "Activo":
        # Crear una nueva peticion para registrar la activacion del bono
        Peticiones.objects.create(
            descripcion=f"Activado el BonoFecha para la instalacion {instance.instalacion.nombre}, usuario {instance.user.username} y horario {instance.horario.nombre}",
            estado='Pendiente',
            instalaciones=instance.instalacion,
            user=instance.user,
            horario=instance.horario,
            comunidad=instance.instalacion.comunidad

        )

@receiver(post_save, sender=Instalaciones)
def crear_peticion_horario_si_reservable(sender, instance, created, **kwargs):
    es_reservable = instance.es_reservable_con_bonos or instance.es_reservable_sin_bonos

    if created and es_reservable:
        descripcion = f"Crear Horario Instalacion '{instance.nombre}'"
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            instalaciones=instance,
            comunidad=instance.comunidad
        )

@receiver(pre_save, sender=Instalaciones)
def crear_peticion_borrar_horario_si_deja_de_ser_reservable(sender, instance, **kwargs):
    if not instance.pk:
        return  # Solo para ediciones, no para creaciones

    try:
        anterior = Instalaciones.objects.get(pk=instance.pk)
    except Instalaciones.DoesNotExist:
        return

    # Detectar cambio en campos de reservabilidad
    era_reservable = anterior.es_reservable_con_bonos or anterior.es_reservable_sin_bonos
    es_reservable_ahora = instance.es_reservable_con_bonos or instance.es_reservable_sin_bonos

    if era_reservable and not es_reservable_ahora:
        descripcion = f"Borrar Horario Instalacion '{instance.nombre}'"
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            instalaciones=instance,
            comunidad=instance.comunidad
        )

@receiver(pre_save, sender=Instalaciones)
def crear_peticion_modificacion_horario_instalacion(sender, instance, **kwargs):
    if not instance.pk:
        return  # No aplica si es creacion

    try:
        anterior = Instalaciones.objects.get(pk=instance.pk)
    except Instalaciones.DoesNotExist:
        return

    campos_a_comprobar = [
        'lunes_desde_1', 'lunes_hasta_1',
        'martes_desde_1', 'martes_hasta_1',
        'miercoles_desde_1', 'miercoles_hasta_1',
        'jueves_desde_1', 'jueves_hasta_1',
        'viernes_desde_1', 'viernes_hasta_1',
        'sabado_desde_1', 'sabado_hasta_1',
        'domingo_desde_1', 'domingo_hasta_1',
    ]

    for campo in campos_a_comprobar:
        if getattr(instance, campo) != getattr(anterior, campo):
            Peticiones.objects.create(
                descripcion=f"Modificar Horario Instalacion '{instance.nombre}'",
                estado='Pendiente',
                instalaciones=instance,
                comunidad=instance.comunidad
            )
            break