from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test, login_required
from django.urls import reverse_lazy
from .models import Dispositivos
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View, DetailView
from .models import ZonaGeo, Comunidad, BloqueZonas, Puertas, Llaves, Dispositivos, Vivienda, ViviendaUsuario
from .forms import *
from django.utils.decorators import method_decorator
from django.contrib import messages
from core .models import Perfil
from django.db import transaction
from django.db.utils import IntegrityError
from django.db.models.deletion import RestrictedError
from django.urls import reverse_lazy, reverse
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
import logging
from django.db.models import Case, When, Value, CharField
from django.db.models import Q
from django.utils.dateparse import parse_datetime
from django.core.paginator import Paginator
from django.db.models import F, Value
from django.db.models.functions import Coalesce
from django.db.models import Count, OuterRef, Subquery, IntegerField
from django.core.mail import send_mail
from .mixins import *
from django.db.models import Prefetch
import logging
from datetime import timedelta
from django.db.models.functions import Concat
from django.utils.timezone import make_aware
from frontend .forms import *
from django.utils.timezone import localdate
import time
import random
logger = logging.getLogger(__name__)
from django.views.generic import TemplateView
from django.views.decorators.csrf import csrf_exempt
import json
from django.utils.dateparse import parse_datetime
from django.utils.timezone import make_naive, get_current_timezone
from django.views.decorators.http import require_POST
from django.utils.timezone import is_naive
from django.views.decorators.http import require_http_methods
from django.db import connection
from django.views.decorators.http import require_GET
import re
from urllib.parse import urlencode
from django.http import HttpResponseRedirect


# Create your views here.


# Función que verifica si el usuario es staff, administrador, Gestor Avanzado o gestor finca




def acceso_staff_administrador(user):
    return user.is_superuser or (
        hasattr(user, 'userprofile') and 
        user.userprofile.nivel_usuario in ['Administrador']
    )


def is_staff(user):
    return user.is_authenticated and user.is_staff and hasattr(user, 'userprofile')


def is_gestor_fincas_avanzado(user):
    return user.is_authenticated and (
        user.is_staff or (
            hasattr(user, 'userprofile') and user.userprofile.nivel_usuario == 'Gestor Avanzado'
        )
    )

def is_gestor_fincas(user):
    return user.is_authenticated and hasattr(user, 'userprofile') and user.userprofile.nivel_usuario == 'Gestor'



def is_usuario(user):
    return user.is_authenticated and hasattr(user, 'userprofile') and user.userprofile.nivel_usuario == 'Usuario'

# Revisa si el usuario es admin o avanzado
def is_admin_or_avanzado(user):
    # Verifica si el usuario está autenticado
    if not user.is_authenticated:
        return False
    # Verifica si el usuario es admin o Gestor Avanzado
    return user.is_superuser or (
        hasattr(user, 'userprofile') and 
        user.userprofile.nivel_usuario == 'Gestor Avanzado' or 'Administrador'
    )

# Revisa si el usuario es admin o avanzado
def is_admin_or_gestorfincas_gestorfincasavanzado(user):
    # Verifica si el usuario está autenticado
    if not user.is_authenticated:
        return False
    # Verifica si el usuario es admin o Gestor Avanzado
    return user.is_superuser or (
        hasattr(user, 'userprofile') and 
        user.userprofile.nivel_usuario == 'Gestor Avanzado' or 'Gestor'
    )

def acceso_staff_administrador_gestor_avanzado(user):
    return user.is_staff or user.is_superuser or (
        hasattr(user, 'userprofile') and 
        user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado', 'Gestor']
    )


@login_required(login_url=reverse_lazy('home'))
@user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home'))
def panel(request):
    user = request.user
    # Obtener comunidades asociadas al usuario
    comunidades = Comunidad.objects.filter(
        comunidadusuariover__usuario=user
    ).distinct()

    return render(request, "panel.html", {
        'comunidades': comunidades
    })

# @method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin, login_url=reverse_lazy('home'))], name='dispatch')
# class UsuarioListView(ListView):
#     model = Perfil
#     template_name = 'usuario_list.html'
#     context_object_name = 'usuarios'

# class UsuarioCreateView(View):
#     template_name = 'usuario_form.html'
#     success_url = reverse_lazy('usuario_list')

#     def get(self, request, *args, **kwargs):
#         user_form = UserForm()
#         perfil_form = PerfilForm()
#         return self.render_to_response(self.get_context_data(user_form=user_form, perfil_form=perfil_form))

#     def post(self, request, *args, **kwargs):
#         user_form = UserForm(request.POST)
#         perfil_form = PerfilForm(request.POST)
#         if user_form.is_valid() and perfil_form.is_valid():
#             try:
#                 with transaction.atomic():
#                     user = user_form.save()
#                     perfil = perfil_form.save(commit=False)
#                     perfil.user = user
#                     perfil.save()
#                 messages.success(self.request, "¡El usuario y el perfil se han creado exitosamente!")
#                 return redirect(self.success_url)
#             except IntegrityError:
#                 user_form.add_error(None, "El email ya está en uso. Por favor, elige otro.")
#         return self.render_to_response(self.get_context_data(user_form=user_form, perfil_form=perfil_form))

#     def render_to_response(self, context):
#         return render(self.request, self.template_name, context)

#     def get_context_data(self, **kwargs):
#         context = {}
#         if 'user_form' not in kwargs:
#             context['user_form'] = UserForm()
#         if 'perfil_form' not in kwargs:
#             context['perfil_form'] = PerfilForm()
#         context.update(kwargs)
#         return context

# @method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin, login_url=reverse_lazy('home'))], name='dispatch')
# class UsuarioUpdateView(UpdateView):
#     model = Perfil
#     template_name = 'usuario_form.html'
#     success_url = reverse_lazy('usuario_list')
#     form_class = PerfilForm  # Asegúrate de que 'form_class' esté definido

#     def get_form_class(self):
#         # En caso de que quieras usar formularios personalizados para el usuario y el perfil
#         if 'user_form' in self.kwargs:
#             return UserForm
#         return super().get_form_class()

#     def get_form_kwargs(self):
#         kwargs = super().get_form_kwargs()
#         # Pasar el objeto actual para actualizar el perfil
#         kwargs['instance'] = self.get_object()
#         return kwargs

#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)
#         # Asegúrate de que el objeto esté disponible en el contexto
#         if 'user_form' not in kwargs:
#             context['user_form'] = UserForm(instance=self.get_object().user)
#         if 'perfil_form' not in kwargs:
#             context['perfil_form'] = PerfilForm(instance=self.get_object())
#         return context
    
# @method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin, login_url=reverse_lazy('home'))], name='dispatch')
# class UsuarioDeleteView(DeleteView):
#     model = Perfil
#     template_name = 'base_confirm_delete.html'
#     success_url = reverse_lazy('usuario_list')

#     def delete(self, request, *args, **kwargs):
#         messages.success(self.request, "¡El perfil se ha eliminado exitosamente!")
#         return super().delete(request, *args, **kwargs)




@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home'))], name='dispatch')
class DispositivosListView(ComunidadFiltroMixin, ListView):
    model = Dispositivos
    template_name = 'dispositivo/dispositivo_list.html'
    context_object_name = 'dispositivos'
    paginate_by = 10
         
    def get_queryset(self):
        user = self.request.user
        # 1) Comunidades del usuario
        com_qs  = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()
        com_ids = list(com_qs.values_list('pk', flat=True))
         
        # 2) Comunidad "seleccionada" (GET o única)
        sel = self.request.GET.get('comunidad')
        if not sel and len(com_ids) == 1:
            sel = com_ids[0]
         
        # 3) Base queryset: sólo sus dispositivos
        qs = Dispositivos.objects.filter(comunidad_id__in=com_ids)
         
        # 4) Activos / inactivos
        if self.request.GET.get('mostrar_inactivos') == 'true':
            qs = qs.filter(activo=False)
        else:
            qs = qs.filter(activo=True)
         
        # 5) Filtrar por comunidad si hay sel
        if sel:
            qs = qs.filter(comunidad_id=sel)
         
        # 6) Búsqueda libre
        search = self.request.GET.get('search', '')
        if search:
            qs = qs.filter(
                Q(dispositivo__icontains=search) |
                Q(protocolo__icontains=search)  |
                Q(ipadress__icontains=search)   |
                Q(puerto__icontains=search)     |
                Q(timeout__icontains=search)    |
                Q(mascara__icontains=search)    |
                Q(numero_puerta__icontains=search) |
                Q(lectores__icontains=search)   |
                Q(descripcion__icontains=search)
            )
         
        # 7) Anotar peticiones pendientes
        pet_pend = Peticiones.objects.filter(
            dispositivo=OuterRef('pk'),
            estado='Pendiente'
        ).values('dispositivo').annotate(
            count=Count('id')
        ).values('count')
         
        qs = qs.annotate(
            pendientes=Coalesce(
                Subquery(pet_pend, output_field=IntegerField()),
                Value(0, output_field=IntegerField())
            )
        ).order_by('comunidad__comunidad', 'dispositivo')
         
        return qs
     
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
         
        # Comunidades y selección
        com_qs = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()
        ctx['comunidades_usuario'] = com_qs
         
        sel = self.request.GET.get('comunidad')
        if not sel and com_qs.count() == 1:
            sel = com_qs.first().pk
        ctx['comunidad_seleccionada'] = str(sel) if sel else ''
         
        # Mostrar inactivos para la vista
        ctx['mostrar_inactivos'] = self.request.GET.get('mostrar_inactivos') == 'true'
        return ctx

@require_POST
@login_required(login_url=reverse_lazy('home'))
@user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home'))
def crear_peticion_historico_lista(request, dispositivo_id):
    """
    Crea una petición de histórico desde la lista de dispositivos
    """
    dispositivo = get_object_or_404(Dispositivos, id=dispositivo_id)
    
    # Verificar si ya existe una petición pendiente para histórico
    peticion_existente = Peticiones.objects.filter(
        dispositivo=dispositivo,
        estado='Pendiente',
        descripcion__icontains='Leer historico'
    ).exists()
    
    if peticion_existente:
        messages.warning(
            request, 
            f"Ya hay una petición pendiente para histórico del dispositivo {dispositivo.dispositivo}"
        )
    else:
        # Crear la nueva petición
        Peticiones.objects.create(
            dispositivo=dispositivo,
            descripcion=f'Leer historico inmediatamente para el dispositivo: {dispositivo.dispositivo}',
            estado='Pendiente',
            fecha_creacion=timezone.now(),
            comunidad=dispositivo.comunidad
        )
        messages.success(
            request, 
            f"Petición de histórico creada exitosamente para el dispositivo {dispositivo.dispositivo}"
        )
    
    # Construir la URL de redirección manteniendo los parámetros
    redirect_url = reverse_lazy('dispositivo_list')
    params = []
    
    if request.GET.get('comunidad'):
        params.append(f"comunidad={request.GET.get('comunidad')}")
    if request.GET.get('mostrar_inactivos'):
        params.append(f"mostrar_inactivos={request.GET.get('mostrar_inactivos')}")
    if request.GET.get('search'):
        params.append(f"search={request.GET.get('search')}")
    if request.GET.get('page'):
        params.append(f"page={request.GET.get('page')}")
    
    if params:
        redirect_url = f"{redirect_url}?{'&'.join(params)}"
    
    return HttpResponseRedirect(redirect_url)



@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home'))], name='dispatch')
class DispositivosCreateView(ComunidadFiltroMixin, CreateView):
    model = Dispositivos
    form_class = DispositivosForm
    template_name = 'dispositivo/dispositivo_form.html'
    success_url = reverse_lazy('dispositivo_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # sólo las comunidades del usuario
        user = self.request.user
        kwargs['comunidades_permitidas'] = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        user = self.request.user
        com_qs = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()

        sel = self.request.GET.get('comunidad')
        if not sel and com_qs.count() == 1:
            sel = com_qs.first().pk

        # sólo si viene y es válida
        if sel and str(sel) in [str(pk) for pk in com_qs.values_list('pk', flat=True)]:
            initial['comunidad'] = sel

        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        com_qs = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        ctx['comunidades_usuario'] = com_qs

        sel = self.request.GET.get('comunidad')
        if not sel and com_qs.count() == 1:
            sel = com_qs.first().pk
        ctx['comunidad_seleccionada'] = str(sel) if sel else ''
        ctx['comunidad_actual'] = self.request.GET.get('comunidad', '')

        return ctx

    def form_valid(self, form):
        return super().form_valid(form)


from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.utils import timezone
from django.views.generic import UpdateView
from datetime import timedelta

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home'))], name='dispatch')
class DispositivosUpdateView(ComunidadFiltroMixin, UpdateView):
    model = Dispositivos
    form_class = DispositivosForm
    template_name = 'dispositivo/dispositivo_form.html'
    success_url = reverse_lazy('dispositivo_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        dispositivo = self.get_object()
        # Obtener todas las peticiones pendientes, ordenadas por fecha de creación descendente
        peticiones_pendientes = Peticiones.objects.filter(
            dispositivo=dispositivo
        ).exclude(estado='Completada').order_by('-fecha_creacion')
                
        # Obtener las peticiones completadas en los últimos 7 días, también ordenadas por fecha de creación descendente
        fecha_hace_7_dias = timezone.now() - timedelta(days=7)
        peticiones_completadas = Peticiones.objects.filter(
            dispositivo=dispositivo,
            estado='Completada',
            fecha_creacion__gte=fecha_hace_7_dias
        ).order_by('-fecha_creacion')
        
        # Concatenar las peticiones pendientes y completadas
        context['peticiones'] = list(peticiones_pendientes) + list(peticiones_completadas)
        context['puertas'] = Puertas.objects.filter(dispositivo=dispositivo)
        return context

    def _verificar_peticion_existente(self, dispositivo, descripcion_contiene):
        """
        Verifica si ya existe una petición pendiente que contenga cierta descripción
        """
        return Peticiones.objects.filter(
            dispositivo=dispositivo,
            estado='Pendiente',
            descripcion__icontains=descripcion_contiene
        ).exists()

    def _crear_peticion(self, dispositivo, descripcion, tipo_accion):
        """
        Crea una petición si no existe una pendiente del mismo tipo
        """
        # Mapeo de tipos de acción a palabras clave para buscar
        palabras_clave = {
            'configuracion': 'Actualizar Configuracion',
            'reprogramar': 'Reprogramar dispositivo',
            'reboot': 'reboot'
        }
        
        palabra_clave = palabras_clave.get(tipo_accion, '')
        
        # Verificar si ya existe una petición pendiente
        if self._verificar_peticion_existente(dispositivo, palabra_clave):
            return False, f"Ya hay una petición pendiente para {tipo_accion} del dispositivo {dispositivo.dispositivo}"
        
        # Crear la nueva petición
        Peticiones.objects.create(
            dispositivo=dispositivo,
            descripcion=descripcion,
            estado='Pendiente',
            fecha_creacion=timezone.now(),
            comunidad=dispositivo.comunidad
        )
        
        return True, f"Petición de {tipo_accion} creada exitosamente para el dispositivo {dispositivo.dispositivo}"

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        
        # Verificar si se hizo clic en "Actualizar Configuración"
        if 'actualizar_configuracion' in request.POST:
            descripcion = f'Actualizar Configuracion del dispositivo: {self.object.dispositivo}'
            creada, mensaje = self._crear_peticion(self.object, descripcion, 'configuracion')
            
            if creada:
                messages.success(request, mensaje)
            else:
                messages.warning(request, mensaje)
            
            return redirect('dispositivo_update', pk=self.object.pk)
        
        # Verificar si se hizo clic en "Reiniciar Dispositivo"
        if 'reiniciar_dispositivo' in request.POST:
            descripcion = f'Reprogramar dispositivo: {self.object.dispositivo}'
            creada, mensaje = self._crear_peticion(self.object, descripcion, 'reprogramar')
            
            if creada:
                messages.success(request, mensaje)
            else:
                messages.warning(request, mensaje)
            
            return redirect('dispositivo_update', pk=self.object.pk)
        
        # Verificar si se hizo clic en "Reboot Dispositivo"
        if 'reboot_dispositivo' in request.POST:
            descripcion = f'Creado reboot para el dispositivo: {self.object.dispositivo}'
            creada, mensaje = self._crear_peticion(self.object, descripcion, 'reboot')
            
            if creada:
                messages.success(request, mensaje)
            else:
                messages.warning(request, mensaje)
            
            return redirect('dispositivo_update', pk=self.object.pk)

        # Verificar si se hizo clic en "Traer Histórico"
        if 'traer_historico' in request.POST:
            descripcion = f'Leer historico inmediatamente para el dispositivo: {self.object.dispositivo}'
            creada, mensaje = self._crear_peticion(self.object, descripcion, 'historico')
            
            if creada:
                messages.success(request, mensaje)
            else:
                messages.warning(request, mensaje)
            
            return redirect('dispositivo_update', pk=self.object.pk)
        
        # Procesar eliminación de puertas, si se ha solicitado
        if 'delete_puerta' in request.POST:
            puerta_id = request.POST.get('delete_puerta')
            Puertas.objects.filter(pk=puerta_id).delete()
            messages.success(request, "Puerta eliminada exitosamente")
            return redirect('dispositivo_update', pk=self.object.pk)
        
        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('dispositivo_list')}?comunidad={comunidad}"
        return reverse_lazy('dispositivo_list')


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home'))], name='dispatch')
class DispositivosDeleteView(ComunidadFiltroMixin, DeleteView):
    model = Dispositivos
    template_name = 'base_confirm_delete.html'

    def get_success_url(self):
        base_url = reverse('dispositivo_list')
        params = self.request.GET.urlencode()
        return f"{base_url}?{params}" if params else base_url

@method_decorator(user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class PuertasListView(ComunidadFiltroMixin, ListView):
    model = Puertas
    template_name = 'puertas/puertas_list.html'
    context_object_name = 'puertas'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        # 1. todas las comunidades del usuario
        com_qs = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        com_ids = list(com_qs.values_list('pk', flat=True))

        # 2. detecto comunidad seleccionada: GET o, si no viene y solo hay 1, esa
        sel = self.request.GET.get('comunidad')
        if not sel and len(com_ids) == 1:
            sel = com_ids[0]

        # 3. filtro puertas por todas sus com_ids
        qs = super().get_queryset().filter(
            dispositivo__comunidad__in=com_qs
        )

        # 4. si tengo sel, filtro por ella
        if sel:
            qs = qs.filter(dispositivo__comunidad__pk=sel)

        # Contar peticiones pendientes asociadas a cada puerta
        peticiones_pendientes = Peticiones.objects.filter(
            puerta=OuterRef('pk'),
            estado='Pendiente'
        ).values('puerta').annotate(
            count=Count('id')
        ).values('count')

        qs = qs.annotate(
            pendientes=Coalesce(Subquery(peticiones_pendientes, output_field=IntegerField()), Value(0))
        )

        return qs
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        com_qs = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        ctx['comunidades_usuario'] = com_qs

        # idéntica lógica para el contexto
        sel = self.request.GET.get('comunidad')
        if not sel and com_qs.count() == 1:
            sel = com_qs.first().pk
        ctx['comunidad_seleccionada'] = str(sel) if sel else ''

        # permisos…
        ctx['can_create_delete_update'] = (
            user.is_superuser or
            user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        )
        ctx['can_edit_only'] = user.userprofile.nivel_usuario == 'Gestor'
        return ctx

# Ver el Historico de todas las puertas
@method_decorator(user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class PuertaHistoricoListView(ComunidadFiltroMixin, ListView):
    model = Historico
    template_name = 'puertas/puerta_historico_global_list.html'
    context_object_name = 'historicos'
    paginate_by = 20

    def get_queryset(self):
        queryset = Historico.objects.select_related('puerta').order_by('-fecha_hora_evento')

        # Filtrar por comunidad si está seleccionado
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            queryset = queryset.filter(puerta__comunidad__id=comunidad_id)

        # Filtrar por fechas
        fecha_inicio = self.request.GET.get('fecha_inicio')
        fecha_fin = self.request.GET.get('fecha_fin')
        if fecha_inicio and fecha_fin:
            fecha_inicio = parse_datetime(fecha_inicio)
            fecha_fin = parse_datetime(fecha_fin)
            if fecha_inicio and fecha_fin:
                queryset = queryset.filter(fecha_hora_evento__range=(fecha_inicio, fecha_fin))

        # Filtrar por tipo
        tipo_filtro = self.request.GET.get('tipo_filtro', 'todos')
        if tipo_filtro == 'llave':
            queryset = queryset.filter(llave__isnull=False)
        elif tipo_filtro == 'pin':
            queryset = queryset.filter(apertura_pin__isnull=False)

        # Añadir nombre de usuario si está filtrando por tipo específico
        if tipo_filtro != 'todos':
            queryset = queryset.annotate(
                nombre_usuario=Case(
                    When(llave__isnull=False, then=F('llave__usuario__username')),
                    default=Value(''),
                    output_field=CharField(),
                )
            )
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comunidades_usuario'] = ComunidadUsuarioVer.objects.filter(usuario=self.request.user).select_related('comunidad')
        context['tipo_filtro'] = self.request.GET.get('tipo_filtro', 'todos')  # Retener selección de filtro
        return context

@method_decorator(user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class PuertaHistoricoDetailView(ComunidadFiltroMixin, DetailView):
    model = Puertas
    template_name = 'puertas/puerta_historico_list.html'
    context_object_name = 'puerta'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        puerta = self.object

        # Obtener los parámetros de fecha, hora y tipo del request
        fecha_inicio = self.request.GET.get('fecha_inicio')
        fecha_fin = self.request.GET.get('fecha_fin')
        tipo_filtro = self.request.GET.get('tipo_filtro', 'todos')

        # Filtrar los históricos por fecha y hora si se proporcionan
        historicos = Historico.objects.filter(puerta=puerta).order_by('-fecha_hora_evento')

        if fecha_inicio and fecha_fin:
            fecha_inicio = parse_datetime(fecha_inicio)
            fecha_fin = parse_datetime(fecha_fin)
            if fecha_inicio and fecha_fin:
                historicos = historicos.filter(fecha_hora_evento__range=(fecha_inicio, fecha_fin))

        # Filtrar por tipo de apertura
        if tipo_filtro == 'llave':
            historicos = historicos.filter(llave__isnull=False)
        elif tipo_filtro == 'pin':
            #REVISAR PORQUE DEBERIA DE MIRAR QUE TIPO SEA = "PIN", PERO NO VA
            historicos = historicos.filter(apertura_pin__isnull=False)

        # Añadir el nombre de usuario relacionado con la llave utilizada
        if tipo_filtro != 'todos':
            historicos = historicos.annotate(
                nombre_usuario=Case(
                    When(llave__isnull=False, then=F('llave__usuario__username')),
                    default=Value(''),
                    output_field=CharField(),
                )
            )

        # Paginar los resultados, mostrando 20 elementos por página
        paginator = Paginator(historicos, 20)
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        user = self.request.user
        context['see_historico'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado', 'Gestor']

        context['historicos'] = page_obj
        context['page_obj'] = page_obj
        context['tipo_filtro'] = tipo_filtro  # Para recordar la selección en el formulario

        return context
    
@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PuertasCreateView(ComunidadFiltroMixin, CreateView):
    model = Puertas
    form_class = PuertasForm
    template_name = 'puertas/puertas_form_creacion.html'
    success_url = reverse_lazy('puertas_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        # Filtrar comunidades del usuario
        comunidades_permitidas = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        user = self.request.user
        com_qs = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        sel = self.request.GET.get('comunidad')
        if not sel and com_qs.count() == 1:
            sel = com_qs.first().pk
        # si viene y es válida…
        if sel and str(sel) in [str(pk) for pk in com_qs.values_list('pk', flat=True)]:
            initial['comunidad'] = sel
        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        com_qs = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        ctx['comunidades_usuario'] = com_qs
        # igual que en ListView
        sel = self.request.GET.get('comunidad')
        if not sel and com_qs.count() == 1:
            sel = com_qs.first().pk
        # Extraer comunidad y search desde los parámetros GET
        sel = self.request.GET.get('comunidad')
        search = self.request.GET.get('search', '')
        ctx['comunidad_seleccionada'] = str(sel) if sel else ''

        ctx['back_params'] = {
        'comunidad': sel,
        'search': search,
        }

        return ctx

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except IntegrityError as e:
            if '1062' in str(e):  # Error por duplicado
                form.add_error('puerta', "Ya existe una puerta con ese nombre en esta instalación.")
            else:
                form.add_error(None, "Ocurrió un error al guardar la puerta.")
            return self.form_invalid(form)


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_gestorfincas_gestorfincasavanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PuertasUpdateView(ComunidadFiltroMixin, UpdateView):
    model = Puertas
    form_class = PuertasForm
    template_name = 'puertas/puertas_form_edicion.html'
    success_url = reverse_lazy('puertas_list')


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        puerta = self.object

        def ejecutar_query(sql, params):
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                columnas = [col[0] for col in cursor.description]
                return [dict(zip(columnas, fila)) for fila in cursor.fetchall()]

        # 1. Llaves por tipo de usuario con permisos en la puerta
        query1 = """
        SELECT auth_user.first_name, auth_user.last_name, backend_llaves.llave, backend_tipousuario_comunidad.nombre AS tipo_usuario
        FROM backend_puertas
        INNER JOIN backend_permisostiposusuarios ON backend_puertas.id = backend_permisostiposusuarios.puerta_id
        INNER JOIN backend_userprofile ON backend_permisostiposusuarios.tipo_usuario_id = backend_userprofile.tipo_usuario
        INNER JOIN backend_llaves ON backend_userprofile.user_id = backend_llaves.usuario_id
        INNER JOIN auth_user ON backend_userprofile.user_id = auth_user.id
        INNER JOIN backend_tipousuario_comunidad ON backend_userprofile.tipo_usuario = backend_tipousuario_comunidad.id
        WHERE backend_puertas.id = %s
        """

        context['permisos_tipos_usuarios_puerta'] = ejecutar_query(query1, [puerta.id])

        # 2. Llaves por tipo de usuario con permisos en la instalación
        query2 = """
        SELECT auth_user.first_name, auth_user.last_name, backend_llaves.llave, backend_tipousuario_comunidad.nombre AS tipo_usuario
        FROM backend_puertas
        INNER JOIN backend_permisos_instalaciones_tiposusuarios ON backend_puertas.instalaciones_id = backend_permisos_instalaciones_tiposusuarios.instalaciones_id
        INNER JOIN backend_userprofile ON backend_permisos_instalaciones_tiposusuarios.tipo_usuario_id = backend_userprofile.tipo_usuario
        INNER JOIN backend_llaves ON backend_userprofile.user_id = backend_llaves.usuario_id
        INNER JOIN auth_user ON backend_userprofile.user_id = auth_user.id
        INNER JOIN backend_tipousuario_comunidad ON backend_userprofile.tipo_usuario = backend_tipousuario_comunidad.id
        INNER JOIN backend_instalaciones ON backend_puertas.instalaciones_id = backend_instalaciones.id
        WHERE backend_puertas.id = %s
        """

        context['permisos_instalacion_tipos_usuarios'] = ejecutar_query(query2, [puerta.id])

        # 3. Llaves directamente asociadas a la instalación
        query3 = """
        SELECT 
            backend_llaves.llave, 
            auth_user.first_name, 
            auth_user.last_name,
            backend_instalaciones.nombre AS instalacion_nombre
        FROM backend_puertas
        INNER JOIN backend_permisos_instalaciones_llaves 
            ON backend_puertas.instalaciones_id = backend_permisos_instalaciones_llaves.instalaciones_id
        INNER JOIN backend_llaves 
            ON backend_permisos_instalaciones_llaves.llaves_id = backend_llaves.id
        INNER JOIN backend_userprofile 
            ON backend_llaves.usuario_id = backend_userprofile.user_id
        INNER JOIN auth_user 
            ON backend_userprofile.user_id = auth_user.id
        INNER JOIN backend_instalaciones 
            ON backend_puertas.instalaciones_id = backend_instalaciones.id
        WHERE backend_puertas.id = %s
        """

        context['permisos_llaves_instalacion'] = ejecutar_query(query3, [puerta.id])

        # Sólo enlaces hoy con hora_fin >= ahora, o cualquier enlace en días futuros
        hoy   = timezone.now().date()
        ahora = timezone.now().time()

        # Comunidades disponibles para el usuario
        context['comunidades_usuario'] = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()

        # Llaves asociadas
        context['llaves_asociadas'] = PermisosPuertas.objects.filter(puerta=puerta).select_related('llave')

        # Aperturas PIN existentes
        context['aperturas_pin'] = AperturaPinHorario.objects.filter(puerta=puerta)
        
        # Formulario para agregar nuevas aperturas PIN
        context['form_apertura_pin'] = AperturaPinHorarioForm(
            user=user,
            puerta=puerta,
            comunidad=puerta.dispositivo.comunidad 
        )
        context['permisos_tipos_usuarios'] = PermisosTiposUsuarios.objects.filter(puerta=puerta).select_related('tipo_usuario', 'horario')

    # Formulario para agregar nuevos PermisosTiposUsuarios
        if 'form_permisos_tipos_usuarios' not in context:
            # ✅ TAMBIÉN NECESITAS PASAR LA COMUNIDAD AL FORMULARIO:
            context['form_permisos_tipos_usuarios'] = PermisosTiposUsuariosFormNoPuerta(
                comunidad=puerta.dispositivo.comunidad   # o puerta.instalaciones.comunidad según tu modelo
            )

        links_apertura = LinkApertura.objects.filter(
            puerta=puerta
        ).filter(
            Q(dia__gt=hoy) |
            Q(dia=hoy, hora_fin__gte=ahora)
        ).order_by('-dia', '-hora_inicio')

        # Construir el enlace completo en cada objeto
        path = reverse('usar_link_apertura')
        host = f"{self.request.scheme}://{self.request.get_host()}"
        for link in links_apertura:
            link.enlace_completo = f"{host}{path}?token={link.token}"

        context['links_apertura']      = links_apertura
        context['link_apertura_form']  = LinkAperturaForm(initial={'puerta': puerta})
        # Solo los pasamos si vinieron en la URL
        comunidad = self.request.GET.get('comunidad')
        search = self.request.GET.get('search')
        if comunidad or search:
            context['back_params'] = {
                'comunidad': comunidad,
                'search': search,
            }

            
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        puerta = self.object

        # Procesar la creación de AperturaPinHorario
        if 'add_apertura_pin' in request.POST:
            comunidad = puerta.dispositivo.comunidad if puerta and puerta.dispositivo else None
            form = AperturaPinHorarioForm(request.POST, user=request.user, puerta=puerta, comunidad=comunidad)

            if form.is_valid():
                apertura_pin = form.save(commit=False)
                apertura_pin.puerta = puerta  # Asignar la puerta actual
                
                # Comprobar todas las puertas del mismo dispositivo
                dispositivo = puerta.dispositivo
                horario = form.cleaned_data['horario']
                nuevo_pin = form.cleaned_data['pin']

                # Obtener todas las puertas que pertenecen al mismo dispositivo
                puertas_mismo_dispositivo = Puertas.objects.filter(dispositivo=dispositivo)

                # Buscar aperturas en las puertas del mismo dispositivo para el mismo horario
                aperturas_existentes = AperturaPinHorario.objects.filter(
                    puerta__in=puertas_mismo_dispositivo,
                    horario=horario
                )

                # Comprobar si hay un conflicto con el PIN en el mismo horario
                for apertura in aperturas_existentes:
                    if apertura.pin != nuevo_pin:
                        messages.warning(request, "Error: Existe un PIN diferente configurado para este horario en otra puerta del mismo dispositivo.")
                        context = self.get_context_data()
                        context['form_apertura_pin'] = form
                        return self.render_to_response(context)

                # Si no hay conflicto, guardar la apertura
                apertura_pin.save()
                return redirect('puertas_update', pk=puerta.pk)
            else:
                context = self.get_context_data()
                context['form_apertura_pin'] = form
                return self.render_to_response(context)

        # Procesar la eliminación de AperturaPinHorario
        if 'remove_apertura_pin' in request.POST:
            pin_id = request.POST.get('remove_apertura_pin')
            if pin_id:
                apertura_pin = get_object_or_404(AperturaPinHorario, pk=pin_id)
                apertura_pin.delete()
            return redirect('puertas_update', pk=puerta.pk)
        
        # Manejar el formulario para agregar un nuevo PermisosTiposUsuarios
        if 'add_permiso_tipo_usuario' in request.POST:
            form = PermisosTiposUsuariosFormNoPuerta(request.POST)
            if form.is_valid():
                permiso = form.save(commit=False)
                permiso.puerta = puerta  # Asignar la puerta actual
                permiso.save()
                return redirect('puertas_update', pk=puerta.pk)
            else:
                context = self.get_context_data()
                context['form_permisos_tipos_usuarios'] = form
                return self.render_to_response(context)
            
        # **Nuevo Código para Manejar la Eliminación de Llaves**
        if 'remove_llave' in request.POST:
            llave_pk = request.POST.get('remove_llave')
            if llave_pk:
                try:
                    # Obtener la asociación PermisosPuertas correspondiente
                    permiso_puerta = PermisosPuertas.objects.get(puerta=puerta, llave__pk=llave_pk)
                    permiso_puerta.delete()
                except PermisosPuertas.DoesNotExist:
                    messages.error(request, "Llave no encontrada o ya ha sido eliminada.")
            else:
                messages.error(request, "No se proporcionó el ID de la llave para eliminar.")
            return redirect('puertas_update', pk=puerta.pk)
        
        if 'crear_link_apertura' in request.POST:
            form = LinkAperturaForm(request.POST)
            if form.is_valid():
                dia = form.cleaned_data['dia']
                hora_inicio = form.cleaned_data['hora_inicio']
                hora_fin = form.cleaned_data['hora_fin']
                token = f"{int(time.time() * 1000)}{random.randint(1000, 9999)}"

                LinkApertura.objects.create(
                    token=token,
                    puerta=puerta,
                    dia=dia,
                    hora_inicio=hora_inicio,
                    hora_fin=hora_fin,
                    usuario=request.user
                )
            return redirect('puertas_update', pk=puerta.pk)

        print("Datos POST:", request.POST)

        return super().post(request, *args, **kwargs)
    



# @login_required(login_url=reverse_lazy('home'))
# @user_passes_test(is_admin_or_gestorfincas_gestorfincasavanzado, login_url=reverse_lazy('home'))
# def eliminar_permiso_tipo_usuario(request, permiso_id):
#     permiso = get_object_or_404(PermisosTiposUsuarios, id=permiso_id)
#     puerta = permiso.puerta
#     comunidad = puerta.dispositivo.comunidad if puerta.dispositivo else None

#     if request.method == 'POST':
#         # Descripción de la petición de borrado
#         descripcion = (
#             f"Borrar permiso tipo de usuario para la puerta"
#         )

#         # Crear la petición de borrado
#         Peticiones.objects.create(
#             descripcion=descripcion,
#             estado='Pendiente',
#             puerta=puerta,
#             comunidad=comunidad
#         )

#         # Finalmente borramos el permiso
#         permiso.delete()

#         return redirect('puertas_update', pk=puerta.id)
#     else:
#         messages.error(request, 'Método no permitido.')
#         return redirect('puertas_update', pk=puerta.id)
    
    
@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PuertasDeleteView(ComunidadFiltroMixin, DeleteView):
    model = Puertas
    template_name = 'base_confirm_delete.html'

    def get_success_url(self):
        # Determinar redirección base
        redirect_to = self.request.GET.get('redirect_to', 'puertas_list')
        if redirect_to == 'dispositivo_update':
            base_url = reverse('dispositivo_update', kwargs={'pk': self.object.dispositivo.pk})
        else:
            base_url = reverse('puertas_list')

        # Añadir parámetros GET como comunidad, search, etc.
        params = self.get_filtro_params()
        if params:
            return f"{base_url}?{urlencode(params)}"
        return base_url

    def post(self, request, *args, **kwargs):
        # En lugar de eliminar la puerta, actualizamos el campo 'accion' a "Pendiente borrado"
        puerta = self.get_object()
        puerta.accion = 'Pendiente borrado'  # Actualizamos el estado
        puerta.save()

        # Crear la petición para notificar que la puerta fue marcada como "Pendiente borrado"
        descripcion = f"La puerta '{puerta}' ha sido marcada como 'Pendiente borrado'."
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            puerta=puerta,  # Relacionamos la petición con la puerta
            fecha_creacion=timezone.now(),
            comunidad=puerta.dispositivo.comunidad  # ← Aquí se pasa la comunidad

        )
        return redirect(self.get_success_url())
    
# @method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
# class PuertasBloquesListView(ListView):
#     model = PuertasBloques
#     template_name = 'puertasbloques/puertasbloques_list.html'
#     context_object_name = 'puertasbloques'

# @method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
# class PuertasBloquesCreateView(CreateView):
#     model = PuertasBloques
#     form_class = PuertasBloquesForm
#     template_name = 'puertasbloques/puertasbloques_form.html'
#     success_url = reverse_lazy('puertasbloques_list')

# @method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
# class PuertasBloquesUpdateView(UpdateView):
#     model = PuertasBloques
#     form_class = PuertasBloquesForm
#     template_name = 'puertasbloques/puertasbloques_form.html'
#     success_url = reverse_lazy('puertasbloques_list')

# @method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
# class PuertasBloquesDeleteView(DeleteView):
#     model = PuertasBloques
#     template_name = 'base_confirm_delete.html'
#     success_url = reverse_lazy('puertasbloques_list')

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class BloqueListView(ComunidadFiltroMixin, ListView):
    model = BloqueZonas
    template_name = 'bloques/bloque_list.html'
    context_object_name = 'bloques'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        comunidad_id = self.request.GET.get('comunidad')

        # Obtener comunidades asociadas al usuario
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad_id', flat=True)
        
        queryset = BloqueZonas.objects.filter(comunidad__in=comunidades_usuario)

        if comunidad_id:
            queryset = queryset.filter(comunidad_id=comunidad_id)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Obtener comunidades asociadas al usuario
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad', flat=True)
        
        context['comunidades_usuario'] = Comunidad.objects.filter(pk__in=comunidades_usuario)

        # Agregar al contexto si el usuario tiene permisos para editar
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        return context

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class BloqueCreateView(ComunidadFiltroMixin, LoginRequiredMixin, CreateView):
    model = BloqueZonas
    form_class = BloqueForm
    template_name = 'bloques/bloque_form.html'
    success_url = reverse_lazy('bloque_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Filtrar comunidades para que solo se muestren las del usuario logueado
        user = self.request.user
        comunidades_permitidas = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_gestorfincas_gestorfincasavanzado, login_url=reverse_lazy('home'))], name='dispatch')
class BloqueUpdateView(ComunidadFiltroMixin, LoginRequiredMixin, UpdateView):
    model = BloqueZonas
    form_class = BloqueForm
    template_name = 'bloques/bloque_form.html'
    success_url = reverse_lazy('bloque_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Filtrar comunidades para que solo se muestren las del usuario logueado
        user = self.request.user
        comunidades_permitidas = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        bloque = self.object
        comunidad = bloque.comunidad
        context['viviendas'] = Vivienda.objects.filter(bloque=bloque).order_by('vivienda')

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        # Manejo de eliminación de viviendas
        if 'delete_vivienda' in request.POST:
            vivienda_id = request.POST.get('delete_vivienda')
            Vivienda.objects.filter(pk=vivienda_id).delete()
            return redirect('bloque_update', pk=self.object.pk)

        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        comunidad_id = self.request.GET.get('comunidad_id') or self.request.POST.get('comunidad_id')
        if comunidad_id:
            return reverse_lazy('comunidad_update', args=[comunidad_id])
        return super().get_success_url()

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class BloqueDeleteView(ComunidadFiltroMixin, DeleteView):
    model = BloqueZonas
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('bloque_list')

    def get_success_url(self):
        """
        Si en la URL hay ?comunidad_id=XX, redirige a comunidad_update.
        Sino, al listado genérico de Bloques.
        """
        comunidad_id = self.request.GET.get('comunidad_id')
        if comunidad_id:
            return reverse('comunidad_update', args=[comunidad_id])
        return super().get_success_url()


@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class ComunidadListView(ComunidadFiltroMixin, LoginRequiredMixin, ListView):
    model = Comunidad
    template_name = 'comunidades/comunidad_list.html'
    context_object_name = 'comunidades'


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades relacionadas con el usuario
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        context['comunidades_usuario'] = comunidades_usuario



        # Agregar permisos al contexto
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        return context

    def get_queryset(self):
        user = self.request.user

        # 1) Partimos de las comunidades que puede ver el usuario
        qs = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()

        # 2) Si hay filtro en GET, aplicarlo
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            qs = qs.filter(pk=comunidad_id)

        return qs
    
    def get_success_url(self):
        return reverse('comunidad_list') + f'?comunidad={self.object.pk}'


@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('no_permisos')), name='dispatch')
class ComunidadCreateView(ComunidadFiltroMixin, CreateView):
    model = Comunidad
    form_class = ComunidadForm
    template_name = 'comunidades/comunidad_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user  # Pasamos el usuario al formulario
        return kwargs

    def form_valid(self, form):
        # Guardar la nueva comunidad
        comunidad = form.save()
        # Buscar usuarios que sean staff, superuser o administradores
        staff_users = User.objects.filter(is_staff=True)
        superuser_users = User.objects.filter(is_superuser=True)
        admin_users = User.objects.filter(userprofile__nivel_usuario='Administrador')
        # Combinar los usuarios en un queryset (evitar duplicados usando distinct)
        usuarios_a_agregar = staff_users | superuser_users | admin_users
        usuarios_a_agregar = usuarios_a_agregar.distinct()

        # Crear las entradas en la tabla ComunidadUsuarioVer para los usuarios correspondientes
        for usuario in usuarios_a_agregar:
            ComunidadUsuarioVer.objects.create(
                usuario=usuario,
                comunidad=comunidad,
                fecha_creacion=timezone.now()
            )

        # Redirigir a la URL de éxito
        return super().form_valid(form)
    
    def get_success_url(self):
        # Redirige a la vista de actualización de la comunidad recién creada
        return reverse('comunidad_update', kwargs={'pk': self.object.pk})

    def form_invalid(self, form):
        # Opcional: Puedes agregar lógica adicional aquí si deseas manejar formularios inválidos de manera específica
        return super().form_invalid(form)
    


@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class ComunidadUpdateView(ComunidadFiltroMixin, UpdateView):
    model = Comunidad
    form_class = ComunidadForm
    template_name = 'comunidades/comunidad_form.html'
    success_url = reverse_lazy('comunidad_list')

    def get_permitted_user_types(self, tipo_actual):
        jerarquia = {
            'Administrador': ['Administrador', 'Gestor Avanzado', 'Gestor', 'Usuario'],
            'Gestor Avanzado': ['Gestor', 'Usuario'],
            'Gestor': ['Usuario'],
            'Usuario': []
        }
        return jerarquia.get(tipo_actual, [])

    def get_context_data(self, **kwargs):
        # Asegura que self.object esté disponible
        if not hasattr(self, 'object'):
            self.object = self.get_object()

        context = super().get_context_data(**kwargs)
        comunidad = self.object
        user = self.request.user

        # 1) Filtrar usuarios asociados según jerarquía
        tipo_actual = getattr(user.userprofile, 'nivel_usuario', None)
        permitidos = self.get_permitted_user_types(tipo_actual)

        comunidad_usuarios = ComunidadUsuarioVer.objects.filter(comunidad=comunidad)
        if permitidos:
            comunidad_usuarios = comunidad_usuarios.filter(
                usuario__userprofile__nivel_usuario__in=permitidos
            )
        else:
            comunidad_usuarios = comunidad_usuarios.none()
        context['comunidad_usuarios'] = comunidad_usuarios

        # Obtener los tipos de usuario asociados a la comunidad
        tipos_usuario = TipoUsuario.objects.filter(comunidad_id=self.object.id)
        context['tipos_usuario'] = tipos_usuario

        # Obtener los horarios asociados a la comunidad
        horarios = Horarios.objects.filter(comunidad=comunidad, instalaciones__isnull=True)
        context['horarios'] = horarios

        # Obtener los bloques asociados a la comunidad
        bloques = BloqueZonas.objects.filter(comunidad=comunidad)
        context['bloques'] = bloques

        # Obtener las viviendas asociadas a los bloques de la comunidad
        viviendas = Vivienda.objects.filter(bloque__comunidad=comunidad)
        context['viviendas'] = viviendas

        # Obtener las instalaciones asociadas a la comunidad
        instalaciones = Instalaciones.objects.filter(comunidad=comunidad)
        context['instalaciones'] = instalaciones

        # Si no hay tipos de usuario ni horarios, listar las comunidades en las que está el usuario
        if not tipos_usuario.exists():
            user = self.request.user
            comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=user).exclude(comunidad=comunidad)
            context['comunidades_usuario'] = comunidades_usuario

        if not horarios.exists():
            user = self.request.user
            comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=user).exclude(comunidad=comunidad)
            context['comunidades_usuario'] = comunidades_usuario

        context['bloque_form'] = BloqueZonasForm()
        context['vivienda_form'] = ViviendaFormSinComunidad(comunidad=self.object)

        return context


    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user  # Pasar el usuario logueado al formulario
        return kwargs

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()  # Asegura que self.object esté disponible
        form = self.get_form()

        # Manejar la creación de una nueva vivienda
        if 'vivienda' in request.POST and 'bloque' in request.POST:
            vivienda_form = ViviendaFormSinComunidad(request.POST, comunidad=self.object)
            if vivienda_form.is_valid():
                vivienda_form.save()
                return redirect(request.path_info)
            
        # Manejar la creación de un nuevo bloque
        if 'bloque' in request.POST:
            bloque_form = BloqueZonasForm(request.POST)
            if bloque_form.is_valid():
                bloque = bloque_form.save(commit=False)
                bloque.comunidad = self.object
                bloque.save()
                return redirect(request.path_info)

        # Manejar la copia de tipos de usuario
        if 'copy_from_comunidad' in request.POST:
            comunidad_id = request.POST.get('copy_from_comunidad')
            if comunidad_id:
                comunidad_origen = get_object_or_404(Comunidad, pk=comunidad_id)
                tipos_usuario_origen = TipoUsuario.objects.filter(comunidad_id=comunidad_origen)

                # Copiar los tipos de usuario desde la comunidad de origen a la comunidad de destino
                for tipo in tipos_usuario_origen:
                    TipoUsuario.objects.create(
                        nombre=tipo.nombre,
                        comunidad_id=self.object
                    )

                # Redirige a la misma página para evitar la pérdida de los datos del formulario
                return redirect(request.path_info)

        # Manejar la copia de horarios
        if 'copy_from_comunidad_horarios' in request.POST:
            comunidad_id = request.POST.get('copy_from_comunidad_horarios')
            if comunidad_id:
                comunidad_origen = get_object_or_404(Comunidad, pk=comunidad_id)
                horarios_origen = Horarios.objects.filter(comunidad=comunidad_origen, instalaciones__isnull=True)

                # Copiar los horarios desde la comunidad de origen a la comunidad de destino
                for horario in horarios_origen:
                    Horarios.objects.create(
                        nombre=horario.nombre,
                        comunidad=self.object
                    )
                # Redirige a la misma página para evitar la pérdida de los datos del formulario
                return redirect(request.path_info)

        # Manejar la creación de un nuevo tipo de usuario
        tipo_usuario_form = TipoUsuarioForm(request.POST)
        if tipo_usuario_form.is_valid():
            tipo_usuario_form.save()
            # Redirige a la misma página para evitar la pérdida de los datos del formulario
            return redirect(request.path_info)
        
        # Si no se está copiando, proceder con la actualización normal del formulario
        if form.is_valid():
            return self.form_valid(form)
        else:
            return self.form_invalid(form)

    def form_valid(self, form):
        # Sobreescribir form_valid para manejar cualquier lógica adicional si es necesario
        return super().form_valid(form)

    def form_invalid(self, form):
        # Sobreescribir form_invalid para manejar cualquier lógica adicional si es necesario
        return self.render_to_response(self.get_context_data(form=form))

    def get_success_url(self):
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            return reverse('comunidad_list') + f'?comunidad={comunidad_id}'
        return reverse('comunidad_list')



@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')

class ComunidadDeleteView(ComunidadFiltroMixin, DeleteView):
    model = Comunidad
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('comunidad_list')

    def get_success_url(self):
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            return reverse('comunidad_list') + f'?comunidad={comunidad_id}'
        return reverse('comunidad_list')

class ComunidadUsuarioVerListView(ListView):
    model = ComunidadUsuarioVer
    template_name = 'comunidad_usuariosver/comunidadusuariov_list.html'
    context_object_name = 'comunidadusuariov_list'  # Asegura que este es el nombre usado en la plantilla

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Añade cualquier dato adicional que necesites en el contexto
        return context

@method_decorator(login_required(login_url=reverse_lazy('home')), name='dispatch')
class ComunidadUsuarioVerCreateView(CreateView):
    model = ComunidadUsuarioVer
    form_class = ComunidadUsuarioVerForm
    template_name = 'comunidad_usuariosver/comunidadusuariov_form.html'
    success_url = reverse_lazy('comunidadusuariov_list')

    def form_valid(self, form):
        form.instance.fecha_creacion = timezone.now()
        return super().form_valid(form)
    
    def form_invalid(self, form):
        print(form.errors)  # Añade esta línea para imprimir los errores del formulario en la consola
        return super().form_invalid(form)
    

@method_decorator(login_required(login_url=reverse_lazy('home')), name='dispatch')
class ComunidadUsuarioVerUpdateView(UpdateView):
    model = ComunidadUsuarioVer
    form_class = ComunidadUsuarioVerForm
    template_name = 'comunidad_usuariosver/comunidadusuariov_form.html'
    success_url = reverse_lazy('comunidadusuariov_list')

@method_decorator(login_required(login_url=reverse_lazy('home')), name='dispatch')
class ComunidadUsuarioVerDeleteView(DeleteView):
    model = ComunidadUsuarioVer
    template_name = 'base_confirm_delete.html'

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        comunidad = self.object.comunidad
        usuario = self.object.usuario

        # Crear la Petición antes de eliminar la asociación
        descripcion = f"El usuario '{usuario.username}' ha sido eliminado de la comunidad '{comunidad.comunidad}'."
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            comunidad=comunidad,  # ← Añadimos la comunidad
            user=usuario          # ← Añadimos el usuario
        )
        return super().delete(request, *args, **kwargs)

    def get_success_url(self):
        # Redirige a la página de edición del usuario utilizando self.object
        return reverse('user_update', kwargs={'pk': self.object.usuario.id})
    
@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class ZonaListView(ListView):
    model = ZonaGeo
    template_name = 'zonasgeo/zona_list.html'
    context_object_name = 'zonas'
    paginate_by = 10


@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('no_permisos')), name='dispatch')
class ZonaCreateView(CreateView):
    model = ZonaGeo
    form_class = ZonaForm
    template_name = 'zonasgeo/zona_form.html'
    success_url = reverse_lazy('zona_list')

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('no_permisos')), name='dispatch')
class ZonaUpdateView(UpdateView):
    model = ZonaGeo
    form_class = ZonaForm
    template_name = 'zonasgeo/zona_form.html'
    success_url = reverse_lazy('zona_list')

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        return obj

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('no_permisos')), name='dispatch')
class ZonaDeleteView(DeleteView):
    model = ZonaGeo
    template_name = 'base_confirm_delete.html'  # Template para confirmar la eliminación
    success_url = reverse_lazy('zona_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            self.object.delete()
            return redirect(self.success_url)
        except RestrictedError:
            # Si hay comunidades asociadas, mostrar el aviso
            return render(request, 'templates_avisos/zona_cannot_delete.html', {'zona': self.object})

@method_decorator(user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class LlavesUsuarioListView(ComunidadFiltroMixin, ListView):
    model = Llaves
    template_name = 'llaves/llaves_usuario_list.html'
    context_object_name = 'llaves'
    paginate_by = 10

    search_fields = [
        'llave',
        'descripcion',
        'codigo',
        'codigo_hex',
        'codigo_hex_invertido',
        'comentario_baja',
    ]

    def get_queryset(self):
        qs = Llaves.objects.filter(usuario_id=self.kwargs['user_id'])

        # Filtro activo/inactivo
        if self.request.GET.get('mostrar_inactivas') == 'true':
            qs = qs.filter(activo=False)
        else:
            qs = qs.filter(activo=True)

        # Búsqueda compleja
        search_query = self.request.GET.get('search', '').strip()
        if search_query:
            search_upper = search_query.upper()
            search_lower = search_query.lower()

            q_codigos = (
                Q(codigo__iexact=search_query) |
                Q(codigo_hex__iexact=search_query) |
                Q(codigo_hex_invertido__iexact=search_query) |
                Q(codigo_hex__iexact=search_upper) |
                Q(codigo_hex_invertido__iexact=search_upper) |
                Q(codigo_hex__iexact=search_lower) |
                Q(codigo_hex_invertido__iexact=search_lower)
            )

            q_campos = Q()
            for f in self.search_fields:
                q_campos |= Q(**{f'{f}__icontains': search_query})

            qs = qs.filter(q_codigos | q_campos)

        return qs.order_by('-fecha_creacion').distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['usuario'] = get_object_or_404(User, pk=self.kwargs['user_id'])
        context['mostrar_inactivas'] = self.request.GET.get('mostrar_inactivas') == 'true'
        context['search'] = self.request.GET.get('search', '')
        return context

def activar_llave_backend(request, pk, user_id):
    llave = get_object_or_404(Llaves, pk=pk)
    usuario = llave.usuario

    # 1) Comunidades del usuario
    vinculos = ComunidadUsuarioVer.objects.filter(usuario=usuario).select_related('comunidad')
    if not vinculos.exists():
        messages.error(request, "El usuario no está asignado a ninguna comunidad.")
        return redirect('llaves_usuario', user_id=user_id)

    comunidades = [v.comunidad for v in vinculos]

    # 2) Límite más bajo por usuario
    usr_limits = [
        (c, c.maximo_llaves_usuario)
        for c in comunidades
        if c.maximo_llaves_usuario and c.maximo_llaves_usuario > 0
    ]
    comunidad_usr, min_usr = (min(usr_limits, key=lambda x: x[1]) if usr_limits else (None, None))

    # 3) Límite más bajo por vivienda
    viv_limits = [
        (c, c.maximo_llaves_vivienda)
        for c in comunidades
        if c.maximo_llaves_vivienda and c.maximo_llaves_vivienda > 0
    ]
    comunidad_viv, min_viv = (min(viv_limits, key=lambda x: x[1]) if viv_limits else (None, None))

    # 4) Validación por usuario
    if min_usr is not None:
        cnt_usr = Llaves.objects.filter(
            usuario=usuario,
            activo=True,
            usuario__in=ComunidadUsuarioVer.objects
                .filter(comunidad=comunidad_usr)
                .values_list('usuario_id', flat=True)
        ).count()

        if cnt_usr >= min_usr:
            messages.error(
                request,
                f"En la comunidad '{comunidad_usr.comunidad}', el usuario "
                f"'{usuario.get_full_name()}' ya tiene {cnt_usr} llaves activas; "
                f"el máximo permitido es {min_usr}."
            )
            return redirect('llaves_usuario', user_id=user_id)

    # 5) Validación por vivienda
    if min_viv is not None:
        viv_ids = ViviendaUsuario.objects.filter(
            usuario=usuario,
            vivienda__bloque__comunidad=comunidad_viv
        ).values_list('vivienda_id', flat=True)

        if viv_ids.exists():
            usr_ids_en_vivienda = ViviendaUsuario.objects.filter(
                vivienda_id__in=viv_ids
            ).values_list('usuario_id', flat=True)

            cnt_viv = Llaves.objects.filter(
                usuario_id__in=usr_ids_en_vivienda,
                activo=True,
                usuario__in=ComunidadUsuarioVer.objects
                    .filter(comunidad=comunidad_viv)
                    .values_list('usuario_id', flat=True)
            ).count()

            if cnt_viv >= min_viv:
                messages.error(
                    request,
                    f"En la comunidad '{comunidad_viv.comunidad}' el máximo de "
                    f"{min_viv} llaves activas por vivienda ya se ha alcanzado "
                    f"({cnt_viv} llaves activas)."
                )
                return redirect('llaves_usuario', user_id=user_id)

    # 6) Activar llave
    llave.activo = True
    llave.save()
    return redirect('llaves_usuario', user_id=user_id)


def desactivar_llave_backend(request, pk, user_id):
    llave = get_object_or_404(Llaves, pk=pk)
    llave.activo = False
    llave.save()
    return redirect('llaves_usuario', user_id=user_id)

def activar_llave_sin_usuario(request, pk):
    llave = get_object_or_404(Llaves, pk=pk)
    usuario = llave.usuario

    # Comunidades del usuario
    vinculos = ComunidadUsuarioVer.objects.filter(usuario=usuario).select_related('comunidad')
    if not vinculos.exists():
        messages.error(request, "El usuario no está asignado a ninguna comunidad.")
        return redirect(request.META.get('HTTP_REFERER', reverse('llaves_list')))

    comunidades = [v.comunidad for v in vinculos]

    # Límite por usuario
    usr_limits = [
        (c, c.maximo_llaves_usuario)
        for c in comunidades
        if c.maximo_llaves_usuario and c.maximo_llaves_usuario > 0
    ]
    comunidad_usr, min_usr = (min(usr_limits, key=lambda x: x[1]) if usr_limits else (None, None))

    # Límite por vivienda
    viv_limits = [
        (c, c.maximo_llaves_vivienda)
        for c in comunidades
        if c.maximo_llaves_vivienda and c.maximo_llaves_vivienda > 0
    ]
    comunidad_viv, min_viv = (min(viv_limits, key=lambda x: x[1]) if viv_limits else (None, None))

    # Validación por usuario
    if min_usr is not None:
        cnt_usr = Llaves.objects.filter(
            usuario=usuario,
            activo=True,
            usuario__in=ComunidadUsuarioVer.objects
                .filter(comunidad=comunidad_usr)
                .values_list('usuario_id', flat=True)
        ).count()

        if cnt_usr >= min_usr:
            messages.error(
                request,
                f"En la comunidad '{comunidad_usr.comunidad}', el usuario "
                f"'{usuario.get_full_name()}' ya tiene {cnt_usr} llaves activas; "
                f"el máximo permitido es {min_usr}."
            )
            return redirect(request.META.get('HTTP_REFERER', reverse('llaves_list')))

    # Validación por vivienda
    if min_viv is not None:
        viv_ids = ViviendaUsuario.objects.filter(
            usuario=usuario,
            vivienda__bloque__comunidad=comunidad_viv
        ).values_list('vivienda_id', flat=True)

        if viv_ids.exists():
            usr_ids_en_vivienda = ViviendaUsuario.objects.filter(
                vivienda_id__in=viv_ids
            ).values_list('usuario_id', flat=True)

            cnt_viv = Llaves.objects.filter(
                usuario_id__in=usr_ids_en_vivienda,
                activo=True,
                usuario__in=ComunidadUsuarioVer.objects
                    .filter(comunidad=comunidad_viv)
                    .values_list('usuario_id', flat=True)
            ).count()

            if cnt_viv >= min_viv:
                messages.error(
                    request,
                    f"En la comunidad '{comunidad_viv.comunidad}' el máximo de "
                    f"{min_viv} llaves activas por vivienda ya se ha alcanzado "
                    f"({cnt_viv} llaves activas)."
                )
                return redirect(request.META.get('HTTP_REFERER', reverse('llaves_list')))

    # Activar llave
    llave.activo = True
    llave.save()
    return redirect(request.META.get('HTTP_REFERER', reverse('llaves_list')))


def desactivar_llave_sin_usuario(request, pk):
    llave = get_object_or_404(Llaves, pk=pk)
    llave.activo = False
    llave.save()
    return redirect(request.META.get('HTTP_REFERER', reverse('llaves_list')))


@method_decorator(user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class LlavesListView(ComunidadFiltroMixin, ListView):
    model = Llaves
    template_name = 'llaves/llaves_list.html'
    context_object_name = 'llaves'
    paginate_by = 10

    search_fields = [
        'llave',
        'descripcion',
        'codigo',
        'usuario__username',
        'codigo_hex',
        'codigo_hex_invertido',
        'comentario_baja',
    ]

    def get_queryset(self):
        qs = super().get_queryset().filter(accion__isnull=True)
        user = self.request.user
        nivel = getattr(user.userprofile, 'nivel_usuario', None)

        # Filtrado por jerarquía
        if not (user.is_superuser or nivel == 'Administrador'):
            permitidos = get_permitted_user_types(nivel)
            if permitidos:
                qs = qs.filter(usuario__userprofile__nivel_usuario__in=permitidos)
            else:
                return qs.none()
            # Filtrar por comunidades
            coms = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad_id', flat=True)
            usuarios = User.objects.filter(comunidadusuariover__comunidad_id__in=coms)
            qs = qs.filter(usuario__in=usuarios)

        mostrar_inactivas = self.request.GET.get('mostrar_inactivas') == 'true'
        mostrar_rotas     = self.request.GET.get('mostrar_rotas') == 'true'

        if mostrar_inactivas and mostrar_rotas:
            # Mostrar inactivas no rotas + inactivas rotas
            qs = qs.filter(activo=False)
        elif mostrar_inactivas:
            qs = qs.filter(activo=False, rota=False)
        elif mostrar_rotas:
            qs = qs.filter(activo=False, rota=True)
        else:
            qs = qs.filter(activo=True).filter(Q(rota=False) | Q(rota__isnull=True))

        # Anotar peticiones pendientes
        pet_pend = Peticiones.objects.filter(
            llave=OuterRef('pk'),
            estado='Pendiente'
        ).values('llave').annotate(
            count=Count('id')
        ).values('count')

        qs = qs.annotate(
            pendientes=Coalesce(
                Subquery(pet_pend, output_field=IntegerField()),
                Value(0, output_field=IntegerField())
            )
        )

        comunidad_sel = self.request.GET.get('comunidad')

        if comunidad_sel:
            qs = qs.filter(usuario__comunidadusuariover__comunidad_id=comunidad_sel)
        else:
            coms_ids = ComunidadUsuarioVer.objects.filter(
                usuario=user
            ).values_list('comunidad_id', flat=True)
            qs = qs.filter(usuario__comunidadusuariover__comunidad_id__in=coms_ids)

        # Búsqueda libre con lógica avanzada
        search_query = self.request.GET.get('search', '').strip()
        if search_query:
            # DEBUG: Agregar logging temporal para debuggear
            import logging
            logger = logging.getLogger(__name__)
            
            # Búsqueda avanzada por códigos (coincidencia exacta, insensible a mayúsculas)
            search_upper = search_query.upper()
            search_lower = search_query.lower()
            
            q_codigos = (
                Q(codigo__iexact=search_query) | 
                Q(codigo_hex__iexact=search_query) | 
                Q(codigo_hex_invertido__iexact=search_query) |
                # También probamos con mayúsculas y minúsculas por si acaso
                Q(codigo_hex__iexact=search_upper) | 
                Q(codigo_hex_invertido__iexact=search_upper) |
                Q(codigo_hex__iexact=search_lower) | 
                Q(codigo_hex_invertido__iexact=search_lower)
            )
            
            # Búsqueda tradicional por campos (coincidencia parcial)
            q_campos = Q()
            for f in self.search_fields:
                q_campos |= Q(**{f'{f}__icontains': search_query})
            
            # DEBUG: Contar resultados antes de aplicar filtros adicionales
            qs_debug = Llaves.objects.filter(q_codigos)
            logger.info(f"Búsqueda '{search_query}': {qs_debug.count()} llaves encontradas por código")
            
            # Combinamos ambas búsquedas con OR
            qs = qs.filter(q_codigos | q_campos)

        qs = qs.distinct()

        return qs.order_by('-pendientes', 'fecha_creacion')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        nivel = getattr(user.userprofile, 'nivel_usuario', None)

        querydict = self.request.GET.copy()
        querydict.pop('page', None)  # Elimina solo 'page'
        ctx['querystring_sin_page'] = querydict.urlencode()

        # Mostrar filtros
        ctx['mostrar_inactivas'] = self.request.GET.get('mostrar_inactivas')
        coms = ComunidadUsuarioVer.objects.filter(usuario=user).select_related('comunidad')
        ctx['comunidades_usuario'] = [c.comunidad for c in coms]

        sel = self.request.GET.get('comunidad', '')
        if not sel and len(ctx['comunidades_usuario']) == 1:
            sel = ctx['comunidades_usuario'][0].pk
        ctx['comunidad_seleccionada'] = str(sel)

        ctx['can_create_delete_update'] = (
            user.is_superuser or nivel in ['Administrador', 'Gestor Avanzado']
        )
        ctx['can_edit_only'] = nivel == 'Gestor'
        ctx['mostrar_rotas'] = self.request.GET.get('mostrar_rotas') == 'true'

        ctx['search_query'] = self.request.GET.get('search', '')
        return ctx
    
@require_POST
def llaves_bulk_delete(request):
    selected_llaves = request.POST.getlist('selected_llaves')
    
    if selected_llaves:
        llaves_to_mark = Llaves.objects.filter(pk__in=selected_llaves)
        now = timezone.now()
        
        # Lista para almacenar todas las peticiones a crear
        peticiones_to_create = []
        
        for llave in llaves_to_mark:
            usuario = llave.usuario
            
            for com in ComunidadUsuarioVer.objects.filter(usuario=usuario):
                peticiones_to_create.append(
                    Peticiones(
                        descripcion=f"Eliminada la llave '{llave.llave}' de '{usuario.username}'.",
                        estado='Pendiente',
                        fecha_creacion=now,
                        user=usuario,
                        llave=llave,
                        comunidad=com.comunidad
                    )
                )
        
        # Crear todas las peticiones de una vez
        Peticiones.objects.bulk_create(peticiones_to_create)
    
        
        # Marcar las llaves como "Pendiente borrado"
        llaves_to_mark.update(accion='Pendiente borrado')

    
    return redirect('llaves_list')
    
@method_decorator(user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class LlaveHistoricoDetailView(ComunidadFiltroMixin, DetailView):
    model = Llaves
    template_name = 'llaves/llave_historico_list.html'
    context_object_name = 'llave'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        llave = self.object
        context['historicos'] = Historico.objects.filter(llave=llave).order_by('-fecha_hora_evento')
        return context


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class LlavesCreateView(ComunidadFiltroMixin, CreateView):
    model = Llaves
    form_class = LlavesForm
    template_name = 'llaves/llaves_form.html'
    success_url = reverse_lazy('llaves_list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades disponibles
        comunidades = Comunidad.objects.filter(
            id__in=ComunidadUsuarioVer.objects
                        .filter(usuario=user)
                        .values_list('comunidad_id', flat=True)
        )
        ctx['comunidades_disponibles'] = comunidades

        # Preselección de comunidad desde GET o POST
        comunidad_id = self.request.GET.get('comunidad') or self.request.POST.get('comunidad')
        if comunidad_id:
            ctx['comunidad_preseleccionada'] = comunidades.filter(pk=comunidad_id).first()

        # Parámetros para el botón "Volver"
        ctx['back_params'] = {
            'comunidad': self.request.GET.get('comunidad', ''),
            'search': self.request.GET.get('search', ''),
        }

        return ctx

    def form_valid(self, form):
        usuario       = form.cleaned_data['usuario']
        comunidad_pk  = self.request.POST.get('comunidad')
        # Si no llegó comunidad en POST...
        if not comunidad_pk:
            user = self.request.user
            dispo = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad_id', flat=True)
            if dispo.count() == 1:
                # Si solo pertenece a una, la asignamos automáticamente
                comunidad_pk = dispo.first()
            else:
                # Si pertenece a varias, impedimos creación de llave
                messages.error(
                    self.request,
                    "Este usuario pertenece a varias comunidades, no se puede crear la llave."
                )
                return self.form_invalid(form)


        comunidad = get_object_or_404(Comunidad, pk=comunidad_pk)

        # --- 1) Límite por usuario (solo activas) ---
        max_usr = comunidad.maximo_llaves_usuario
        if max_usr is not None and max_usr > 0:
            cnt_usr = Llaves.objects.filter(
                usuario=usuario,
                activo=True
            ).count()
            if cnt_usr >= max_usr:
                messages.error(
                    self.request,
                    f"El usuario ya tiene {cnt_usr} llaves activas; el máximo permitido es {max_usr}."
                )
                return self.form_invalid(form)

        # --- 2) Límite por vivienda (solo activas) ---
        max_viv = comunidad.maximo_llaves_vivienda
        if max_viv is not None and max_viv > 0:
            # IDs de las viviendas de este usuario en la comunidad
            viv_ids = ViviendaUsuario.objects.filter(
                usuario=usuario,
                vivienda__bloque__comunidad=comunidad
            ).values_list('vivienda_id', flat=True)

            if viv_ids:
                # Todos los usuarios de esas viviendas
                usr_ids = ViviendaUsuario.objects.filter(
                    vivienda_id__in=viv_ids
                ).values_list('usuario_id', flat=True)

                cnt_viv = Llaves.objects.filter(
                    usuario_id__in=usr_ids,
                    activo=True
                ).count()
                if cnt_viv >= max_viv:
                    messages.error(
                        self.request,
                        f"Esta comunidad permite un máximo de {max_viv} llaves activas por vivienda "
                        f"y ya hay {cnt_viv} creadas."
                    )
                    return self.form_invalid(form)

        # --- 3) Asignar la comunidad y guardar con control de unique ---
        form.instance.comunidad = comunidad
        try:
            return super().form_valid(form)
        except IntegrityError:
            messages.error(
                self.request,
                "Ya existe otra llave con ese nombre en esta comunidad."
            )
            return self.form_invalid(form)

    def get_success_url(self):
        base_url = reverse('llaves_list')
        comunidad = self.request.GET.get('comunidad', '')
        search = self.request.GET.get('search', '')

        query_params = {}
        if comunidad:
            query_params['comunidad'] = comunidad
        if search:
            query_params['search'] = search

        return f"{base_url}?{urlencode(query_params)}" if query_params else base_url

def dispositivos_por_comunidad(request, comunidad_id):
    dispositivos = Dispositivos.objects.filter(comunidad_id=comunidad_id)
    return render(request, 'dispositivo/tabla_dispositivos.html', {
        'dispositivos': dispositivos
    })

def ver_historico_dispositivo(request, dispositivo_id):
    historico = Historico.objects.filter(
        puerta__dispositivo_id=dispositivo_id
    ).order_by('-fecha_hora_evento')[:10]

    return render(request, 'dispositivo/historico_dispositivo.html', {
        'historico': historico
    })

@require_GET
def verificar_comunidades_usuario(request, usuario_id):
    """
    Vista que verifica a cuántas comunidades pertenece un usuario.
    Devuelve un JSON con el conteo de comunidades.
    """
    try:
        # Contar las comunidades del usuario
        comunidades_count = ComunidadUsuarioVer.objects.filter(usuario_id=usuario_id).count()
        
        return JsonResponse({
            'success': True,
            'comunidades_count': comunidades_count
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@require_POST
def crear_peticion_historico(request, dispositivo_id):
    dispositivo = get_object_or_404(Dispositivos, id=dispositivo_id)
    comunidad = dispositivo.comunidad

    descripcion = f"Leer historico inmediatamente para el dispositivo '{dispositivo}'"
    Peticiones.objects.create(
        descripcion=descripcion,
        estado='Pendiente',
        dispositivo=dispositivo,
        comunidad=comunidad
    )

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class LlavesUpdateView(ComunidadFiltroMixin, UpdateView):
    model = Llaves
    form_class = LlavesForm
    template_name = 'llaves/llaves_form.html'
    success_url = reverse_lazy('llaves_list')

    # — Las 4 SQL queries para puertas por llave —
    _q1 = """
        SELECT p.id, p.puerta, p.numpuerta, pil.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_permisos_instalaciones_llaves pil ON l.id = pil.llaves_id
    INNER JOIN backend_puertas p                   ON pil.instalaciones_id = p.instalaciones_id
         WHERE l.id = %s
    """
    _q2 = """
        SELECT p.id, p.puerta, p.numpuerta, pit.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_userprofile up                         ON l.usuario_id = up.user_id
    INNER JOIN backend_permisos_instalaciones_tiposusuarios pit ON up.tipo_usuario = pit.tipo_usuario_id
    INNER JOIN backend_puertas p                             ON pit.instalaciones_id = p.instalaciones_id
         WHERE l.id = %s
    """
    _q3 = """
        SELECT p.id, p.puerta, p.numpuerta, pp.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_permisospuertas pp ON l.id = pp.llave_id
    INNER JOIN backend_puertas p          ON pp.puerta_id = p.id
         WHERE l.id = %s
    """
    _q4 = """
        SELECT p.id, p.puerta, p.numpuerta, pt.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_userprofile up                ON l.usuario_id = up.user_id
    INNER JOIN backend_permisostiposusuarios pt     ON up.tipo_usuario = pt.tipo_usuario_id
    INNER JOIN backend_puertas p                    ON pt.puerta_id = p.puerta
         WHERE l.id = %s
    """

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        llave      = self.get_object()
        propietario= llave.usuario
        user       = self.request.user

        if self.object:  # Modo edición
                # Obtener la comunidad de la llave actual
                llave_comunidad = self.object.get_comunidad()
                if llave_comunidad:
                    context['comunidad_fija'] = llave_comunidad
                    # Cargar usuarios de la comunidad fija
                    usuarios_comunidad = ComunidadUsuarioVer.objects.filter(
                        comunidad=llave_comunidad
                    ).select_related('usuario')
                    context['usuarios_comunidad'] = usuarios_comunidad
                else:  # Modo creación
                    context['comunidades_disponibles'] = Comunidad.objects.filter(
                        id__in=ComunidadUsuarioVer.objects
                                    .filter(usuario=user)
                                    .values_list('comunidad_id', flat=True)
                    )
                    # Para mantener la selección tras un POST inválido
                    post_c = self.request.POST.get('comunidad')
                    if post_c:
                        context['comunidad_preseleccionada'] = context['comunidades_disponibles'].filter(pk=post_c).first()

        # — Comunidades del propietario —
        comuni_Log = ComunidadUsuarioVer.objects.filter(usuario=propietario).distinct()
        context['comunidades_disponibles']     = [c.comunidad for c in comuni_Log]
        context['comunidad_preseleccionada']   = comuni_Log.first().comunidad if comuni_Log.exists() else None

        # — Permisos de PUERTA y de INSTALACIÓN sobre esta llave —
        context['permisos']    = PermisosPuertas.objects.filter(llave=llave)
        context['permisosllaves']= PermisosIntalacionesLlaves.objects.filter(llaves=llave)
        permisos_qs = PermisosIntalacionesLlaves.objects.filter(llaves=self.object).select_related('instalaciones', 'horario')

        # — PERMISOS POR TIPO DE USUARIO (igual que en BuscarLlaveView) —
        perfil_propietario = UserProfile.objects.filter(user=propietario).first()
        tipo_usuario = perfil_propietario.tipo_usuario if perfil_propietario else None
            
        context['permisos_tiposusuarios'] = []
        context['permisos_instalaciones_tipo_usuarios'] = []

                
        if tipo_usuario:
            context['permisos_tiposusuarios'] = PermisosTiposUsuarios.objects.filter(tipo_usuario=tipo_usuario)
            context['permisos_instalaciones_tipo_usuarios'] = PermisosIntalacionesTipoUsuarios.objects.filter(tipo_usuario=tipo_usuario)

        # 2) Paginar de 4 en 4
        paginator = Paginator(permisos_qs, 4)
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        # — Formulario “Añadir Puerta” —
        propias_ids = context['permisos'].values_list('puerta_id', flat=True)
        pd = Puertas.objects.filter(
            dispositivo__comunidad__in=context['comunidades_disponibles']
        ).exclude(id__in=propias_ids)
        form_puerta = PermisosNoLlaveForm(self.request.POST or None, user=propietario)
        form_puerta.fields['puerta'].queryset = pd
        context['add_puerta_form'] = form_puerta

        # — Datos para “Añadir Permiso de Instalación” —
        context['instalaciones'] = Instalaciones.objects.filter(
            comunidad__in=context['comunidades_disponibles']
        )
        context['horarios']      = Horarios.objects.filter(
            comunidad__in=context['comunidades_disponibles'],
            accion__isnull=True,
            instalaciones__isnull=True
        )

        context['can_create_delete_update'] = (
            user.is_superuser
            or user.userprofile.nivel_usuario in ['Administrador','Gestor Avanzado']
        )

        # — Estado de la última petición para cada permiso de instalación —
        pet = Peticiones.objects.filter(
            llave=llave,
            instalaciones__in=context['instalaciones'],
            horario__in=context['horarios']
        )
        estado = {}
        for permiso in context['permisosllaves']:
            p = pet.filter(
                llave=permiso.llaves,
                instalaciones=permiso.instalaciones,
                horario=permiso.horario
            ).order_by('-fecha_creacion').first()
            estado[permiso.id] = p.estado if p else 'No existe'
        context['estado_permisos'] = estado

        permisos_ordenados = sorted(
            context['permisosllaves'],
            key=lambda perm: estado.get(perm.id) != 'Pendiente'
        )

        context['permisosllaves'] = permisos_ordenados

        # — TODAS las puertas que puede abrir el PROPIETARIO (dedupe + instalación) —
        llaves_prop = Llaves.objects.filter(usuario=propietario, accion__isnull=True)
        user_llaves_y_puertas = []
        for l in llaves_prop:
            # ejecutar y acumular los 4 SQL
            raw = []
            for sql in (self._q1, self._q2, self._q3, self._q4):
                with connection.cursor() as cursor:
                    cursor.execute(sql, [l.id])
                    raw.extend(cursor.fetchall())

            # dedupe por ID
            pm = {}
            for pid, nm, num, hid, did in raw:
                if pid not in pm:
                    pm[pid] = {
                        'id': pid,
                        'puerta': nm,
                        'numpuerta': num,
                        'horario_id': hid,
                        'dispositivo_id': did
                    }

            # recuperar NOMBRE de la instalación para cada puerta
            instalaciones_map = dict(
                Puertas.objects
                    .filter(pk__in=pm.keys())
                    .values_list('pk', 'instalaciones__nombre')
            )

            # construir lista final
            puertas_list = []
            for data in pm.values():
                data['instalacion'] = instalaciones_map.get(data['id'], '—')
                puertas_list.append(data)

            user_llaves_y_puertas.append({
                'llave':   l,
                'puertas': puertas_list
            })

        context['user_llaves_y_puertas'] = user_llaves_y_puertas
        context['permisosllaves'] = page_obj      # en el template itera sobre permisosllaves
        context['page_obj'] = page_obj       # para controles de paginación

        # Solo los pasamos si vinieron en la URL
        comunidad = self.request.GET.get('comunidad')
        search = self.request.GET.get('search')
        if comunidad or search:
            context['back_params'] = {
                'comunidad': comunidad,
                'search': search,
            }
            
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data()
        add_puerta_form = context['add_puerta_form']

        # Verificar si se ha enviado el formulario para agregar una puerta
        if 'submit_add_puerta' in request.POST:
            if add_puerta_form.is_valid():
                self.add_puerta_to_llave(add_puerta_form)
            # Redirigir de nuevo a la misma página después de añadir la puerta
            return redirect('llaves_update', pk=self.object.pk)

        # Verificar si se ha enviado el formulario para agregar un permiso de instalación a llave
        if 'add_permiso_llave' in request.POST:
            instalacion_id = request.POST.get('instalacion')
            horario_id = request.POST.get('horario')
            if instalacion_id and horario_id:
                instalacion = get_object_or_404(Instalaciones, id=instalacion_id)
                horario = get_object_or_404(Horarios, id=horario_id)
                    # Si no existe, crear el permiso
                permiso_llave = PermisosIntalacionesLlaves(
                    llaves=self.object,
                    instalaciones=instalacion,
                    horario=horario
                )
                permiso_llave.save()
            # Redirigir de nuevo a la misma página después de añadir el permiso
            return redirect('llaves_update', pk=self.object.pk)

        if 'bulk_add_permisos' in request.POST:
            inst_name = request.POST.get('bulk_instalacion_name', '').strip()
            hor_name  = request.POST.get('bulk_horario_name', '').strip()
            if inst_name and hor_name:
                # 1) todas las instalaciones llamadas como el usuario indicó
                insts = Instalaciones.objects.filter(nombre__iexact=inst_name)
                # 2) todos los horarios con ese nombre, sin filtrar aún por comunidad
                hors = Horarios.objects.filter(nombre__iexact=hor_name)

                created = 0
                for inst in insts:
                    # 3) aquí sólo los horarios de la MISMA comunidad que la instalación
                    matching_hors = hors.filter(comunidad=inst.comunidad)
                    for hor in matching_hors:
                        permiso, was_created = PermisosIntalacionesLlaves.objects.get_or_create(
                            llaves=self.object,
                            instalaciones=inst,
                            horario=hor
                        )
                        if was_created:
                            created += 1
                            

            return redirect('llaves_update', pk=self.object.pk)

        # Procesar el borrado de permisos de llaves
        if 'delete_permiso_llave' in request.POST:
            permiso_id = request.POST.get('permiso_llave_id')
            if permiso_id:
                permiso_llave = get_object_or_404(PermisosIntalacionesLlaves, id=permiso_id)
                permiso_llave.delete()
                return redirect('llaves_update', pk=self.object.pk)

        if 'activar_llave' in request.POST:
            form = self.get_form()
            if form.is_valid():
                form.instance.activo = True
                return self.form_valid(form)
            else:
                return self.form_invalid(form)

        if 'desactivar_llave' in request.POST:
            form = self.get_form()
            if form.is_valid():
                form.instance.activo = False
                return self.form_valid(form)
            else:
                return self.form_invalid(form)

        if 'marcar_rota' in request.POST:
            form = self.get_form()
            if form.is_valid():
                form.instance.rota = True
                form.instance.activo = False
                return self.form_valid(form)
            else:
                return self.form_invalid(form)

        if 'desmarcar_rota' in request.POST:
            form = self.get_form()
            if form.is_valid():
                form.instance.rota = False
                form.instance.activo = True
                return self.form_valid(form)
            else:
                return self.form_invalid(form)


        # Manejo del formulario principal de actualización de llaves
        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        else:
            return self.form_invalid(form)



    def add_puerta_to_llave(self, add_puerta_form):
        # Crear una nueva instancia de PermisosPuertas con los datos del formulario
        permiso = add_puerta_form.save(commit=False)
        # Asegurarse de que la llave sea la correcta del contexto actual
        permiso.llave = self.get_object()
        permiso.save()

 
    def form_valid(self, form):
        instancia      = self.get_object()
        antiguo_activo = instancia.activo
        nuevo_activo   = form.cleaned_data['activo']

        # Si estamos reactivando (de inactivo a activo), comprobamos límites basados en la comunidad más restrictiva
        if antiguo_activo is False and nuevo_activo is True:
            usuario = instancia.usuario

            # 1) Obtenemos todas las comunidades del usuario
            vinculos = ComunidadUsuarioVer.objects.filter(usuario=usuario).select_related('comunidad')
            if not vinculos.exists():
                messages.error(self.request, "El usuario no pertenece a ninguna comunidad.")
                return self.form_invalid(form)

            comunidades = [v.comunidad for v in vinculos]

            # 2) Encontrar la comunidad con LÍMITE DE USUARIO más bajo (mayor que 0)
            usr_limits = [
                (c, c.maximo_llaves_usuario)
                for c in comunidades
                if c.maximo_llaves_usuario is not None and c.maximo_llaves_usuario > 0
            ]
            if usr_limits:
                comunidad_usr, min_usr = min(usr_limits, key=lambda item: item[1])
            else:
                comunidad_usr = None
                min_usr = None

            # 3) Encontrar la comunidad con LÍMITE DE VIVIENDA más bajo (mayor que 0)
            viv_limits = [
                (c, c.maximo_llaves_vivienda)
                for c in comunidades
                if c.maximo_llaves_vivienda is not None and c.maximo_llaves_vivienda > 0
            ]
            if viv_limits:
                comunidad_viv, min_viv = min(viv_limits, key=lambda item: item[1])
            else:
                comunidad_viv = None
                min_viv = None

            # — Chequeo límite por usuario en la comunidad más restrictiva —
            if min_usr is not None:
                cnt_usr = Llaves.objects.filter(
                    usuario=usuario,
                    activo=True,
                    usuario__in=ComunidadUsuarioVer.objects
                                      .filter(comunidad=comunidad_usr)
                                      .values_list('usuario_id', flat=True)
                ).exclude(pk=instancia.pk).count()

                if cnt_usr + 1 > min_usr:
                    messages.error(
                        self.request,
                        f"Reactivar esta llave superaría el límite de {min_usr} llaves activas para el usuario "
                        f"en la comunidad '{comunidad_usr.comunidad}' (ya tiene {cnt_usr})."
                    )
                    return self.form_invalid(form)

            # — Chequeo límite por vivienda en la comunidad más restrictiva —
            if min_viv is not None:
                viv_ids = ViviendaUsuario.objects.filter(
                    usuario=usuario,
                    vivienda__bloque__comunidad=comunidad_viv
                ).values_list('vivienda_id', flat=True)

                if viv_ids:
                    usr_ids = ViviendaUsuario.objects.filter(
                        vivienda_id__in=viv_ids
                    ).values_list('usuario_id', flat=True)

                    cnt_viv = Llaves.objects.filter(
                        usuario_id__in=usr_ids,
                        activo=True,
                        usuario__in=ComunidadUsuarioVer.objects
                                          .filter(comunidad=comunidad_viv)
                                          .values_list('usuario_id', flat=True)
                    ).exclude(pk=instancia.pk).count()

                    if cnt_viv + 1 > min_viv:
                        messages.error(
                            self.request,
                            f"Reactivar esta llave superaría el límite de {min_viv} llaves activas por vivienda "
                            f"en la comunidad '{comunidad_viv.comunidad}' (ya hay {cnt_viv} activas)."
                        )
                        return self.form_invalid(form)

        # Mantenimiento de fecha_baja según activo/inactivo
        if not form.cleaned_data['activo']:
            form.instance.fecha_baja = timezone.now()
        else:
            form.instance.fecha_baja = None

        # Guardado final con control de unique
        try:
            return super().form_valid(form)
        except IntegrityError:
            messages.error(
                self.request,
                "Ya existe otra llave con ese nombre en alguna comunidad vinculada."
            )
            return self.form_invalid(form)



@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class LlaveSoftDeleteView(ComunidadFiltroMixin, View):
    def post(self, request, pk):
        llave = get_object_or_404(Llaves, pk=pk)
        usuario = llave.usuario

        # Marcar como pendiente
        llave.accion = 'Pendiente borrado'
        llave.save()

        # Crear peticiones
        now = timezone.now()
        for com in ComunidadUsuarioVer.objects.filter(usuario=usuario):
            Peticiones.objects.create(
                descripcion=f"Eliminada la llave '{llave.llave}' de '{usuario.username}'.",
                estado='Pendiente',
                fecha_creacion=now,
                user=usuario,
                llave=llave,
                comunidad=com.comunidad
            )

        # 🔁 1) Si viene desde user_update, volver ahí
        from_page = request.POST.get('from')
        user_id = request.POST.get('user_id')
        if from_page == 'user_update' and user_id:
            return redirect('user_update', pk=user_id)

        # 🔁 2) Si viene desde algún referer (fallback)
        referer = request.META.get('HTTP_REFERER', '')
        if 'user_update' in referer:
            return redirect('user_update', pk=usuario.pk)

        # ✅ 3) Redirigir a la lista de llaves con filtros (POST)
        from django.utils.http import urlencode
        filtro_params = {
            k: v for k, v in request.POST.items()
            if k in ['comunidad', 'search'] and v
        }
        base_url = reverse('llaves_list')
        if filtro_params:
            return redirect(f"{base_url}?{urlencode(filtro_params)}")
        return redirect(base_url)



@method_decorator(user_passes_test(acceso_staff_administrador_gestor_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BuscarLlaveView(ComunidadFiltroMixin, View):
    template_name = 'llaves/buscar_llave.html'

    def _get_perms_flags(self, user):
        return {
            'can_create_delete_update': user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado'],
            'can_edit_only':            user.userprofile.nivel_usuario in ['Gestor'],
        }

    def get(self, request):
        # En GET devolvemos listas vacías para no romper el template
        ctx = {
            'codigo': '',
            'llaves_info': [],
            'permisos_puertas': [],
            'permisos_llaves': [],
            'permisos_tiposusuarios': [],
            'permisos_instalaciones_tipo_usuarios': [],
        }
        ctx.update(self._get_perms_flags(request.user))
        return render(request, self.template_name, ctx)

    def post(self, request):
        codigo = request.POST.get('codigo', '').strip()

        # Buscamos en cascada por los tres campos
        qs = Llaves.objects.filter(
            Q(codigo=codigo) |
            Q(codigo_hex=codigo) |
            Q(codigo_hex_invertido=codigo)
        )

        # Preparamos info de llaves
        llaves_info = []
        for llave in qs:
            perfil = UserProfile.objects.filter(user=llave.usuario).first()
            llaves_info.append({
                'llave':        llave,
                'tipo_usuario': perfil.tipo_usuario if perfil else None,
            })

        # Por defecto listas vacías
        permisos_puertas = permisos_llaves = permisos_tiposusuarios = permisos_instalaciones_tipo_usuarios = []

        if qs.exists():
            primera = qs.first()
            # permisos puerta / instalaciones-llave
            permisos_puertas = PermisosPuertas.objects.filter(llave_id=primera.codigo)
            permisos_llaves = PermisosIntalacionesLlaves.objects.filter(llaves_id=primera.codigo)
            # permisos por tipo usuario
            perfil0 = UserProfile.objects.filter(user=primera.usuario).first()
            tipo0 = perfil0.tipo_usuario if perfil0 else None
            if tipo0:
                permisos_tiposusuarios = PermisosTiposUsuarios.objects.filter(tipo_usuario=tipo0)
                permisos_instalaciones_tipo_usuarios = PermisosIntalacionesTipoUsuarios.objects.filter(tipo_usuario=tipo0)

        # Montamos el contexto final
        ctx = {
            'codigo':                            codigo,
            'llaves_info':                       llaves_info,
            'permisos_puertas':                  permisos_puertas,
            'permisos_llaves':                   permisos_llaves,
            'permisos_tiposusuarios':            permisos_tiposusuarios,
            'permisos_instalaciones_tipo_usuarios': permisos_instalaciones_tipo_usuarios,
        }
        ctx.update(self._get_perms_flags(request.user))
        return render(request, self.template_name, ctx)
    
    
@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class PermisosListView(ComunidadFiltroMixin, ListView):
    model = PermisosPuertas
    template_name = 'permisos/permisos_list.html'
    context_object_name = 'permisos'

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class PermisosCreateView(ComunidadFiltroMixin, CreateView):
    model = PermisosPuertas
    form_class = PermisosForm
    template_name = 'permisos/permisos_form.html'

    def get_filtro_params(self):
        comunidad = self.request.GET.get('comunidad') or self.request.POST.get('comunidad')
        search = self.request.GET.get('search') or self.request.POST.get('search')
        params = {}
        if comunidad:
            params['comunidad'] = comunidad
        if search:
            params['search'] = search
        return params

    def form_valid(self, form):
        self.object = form.save()
        return redirect(self.get_success_url())

    def get_success_url(self):
        base_url = reverse('permisos_list')
        params = self.get_filtro_params()
        return f"{base_url}?{urlencode(params)}" if params else base_url

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class PermisosUpdateView(ComunidadFiltroMixin, UpdateView):
    model = PermisosPuertas
    form_class = PermisosForm
    template_name = 'permisos/permisos_form.html'

    def get_success_url(self):
        base_url = reverse('permisos_list')
        params = self.get_filtro_params()
        return f"{base_url}?{urlencode(params)}" if params else base_url

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class PermisosDeleteView(ComunidadFiltroMixin, DeleteView):
    model = PermisosPuertas
    template_name = 'base_confirm_delete.html'

    def get_success_url(self):
        base_url = reverse('permisos_list')
        params = self.get_filtro_params()
        return f"{base_url}?{urlencode(params)}" if params else base_url

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()

        # Si viene de la vista de edición de llave
        if request.POST.get('from') == 'llave_update' and request.POST.get('llave_id'):
            return redirect('llaves_update', pk=request.POST['llave_id'])

        # Si no, ir al success_url normal
        return redirect(self.get_success_url())

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class ViviendaListView(ListView):
    model = Vivienda
    template_name = 'viviendas/vivienda_list.html'
    context_object_name = 'viviendas'
    paginate_by = 10
    ordering = ['bloque__bloque', 'vivienda']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Obtener las comunidades a las que pertenece el usuario
        comunidades_usuario = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()

        # Filtrar las viviendas por bloques que pertenecen a las comunidades del usuario
        queryset = queryset.filter(bloque__comunidad__in=comunidades_usuario)

        # Obtener la comunidad seleccionada del GET
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            # Filtrar viviendas por comunidad seleccionada
            queryset = queryset.filter(bloque__comunidad__id=comunidad_id)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Filtrar las comunidades en las que está el usuario logueado
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        
        # Añadir las comunidades al contexto para el filtro en el template
        context['comunidades_usuario'] = comunidades_usuario
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        return context
    

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class ViviendaCreateView(CreateView):
    model = Vivienda
    form_class = ViviendaForm
    template_name = 'viviendas/vivienda_form.html'
    success_url = reverse_lazy('vivienda_list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        user = self.request.user



        # Actualizar el queryset del campo de comunidades en el formulario
        return form

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_gestorfincas_gestorfincasavanzado, login_url=reverse_lazy('home'))], name='dispatch')
class ViviendaUpdateView(UpdateView):
    model = Vivienda
    form_class = ViviendaForm
    template_name = 'viviendas/vivienda_form.html'
    success_url = reverse_lazy('vivienda_list')

    def get_permitted_user_types(self, tipo_actual):
        jerarquia = {
            'Administrador': ['Administrador', 'Gestor Avanzado', 'Gestor', 'Usuario'],
            'Gestor Avanzado': ['Gestor', 'Usuario'],
            'Gestor': ['Usuario'],
            'Usuario': []
        }
        return jerarquia.get(tipo_actual, [])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        vivienda = self.get_object()
        user = self.request.user

        # 1) Jerarquía de usuario
        nivel_actual = getattr(user.userprofile, 'nivel_usuario', None)
        permitidos = self.get_permitted_user_types(nivel_actual)

        # 2) Usuarios ya asociados a esta vivienda (filtrados por jerarquía)
        qs = ViviendaUsuario.objects.filter(vivienda=vivienda)
        if permitidos:
            qs = qs.filter(usuario__userprofile__nivel_usuario__in=permitidos)
        else:
            qs = qs.none()
        context['usuarios_vivienda'] = qs

        # 3) Lista de todos los usuarios de la MISMA comunidad que NO estén ya en la vivienda,
        #    para el formulario de «Agregar Usuario»
        comunidad = vivienda.bloque.comunidad
        comunidad_usuarios = ComunidadUsuarioVer.objects.filter(
            comunidad=comunidad
        ).values_list('usuario_id', flat=True)

        usuarios_disponibles = User.objects.filter(
            id__in=comunidad_usuarios,
            # y también aplicamos jerarquía
            userprofile__nivel_usuario__in=permitidos
        ).exclude(
            id__in=qs.values_list('usuario_id', flat=True)
        ).distinct()
        context['usuarios_disponibles'] = usuarios_disponibles

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        # Si estamos agregando un usuario a la vivienda
        if 'add_usuario' in request.POST:
            usuario_id = request.POST.get('usuario')
            if usuario_id:
                u = get_object_or_404(User, pk=usuario_id)

                # Leemos el checkbox: si viene 'true', master=True, sino False
                master_flag = request.POST.get('master') == 'true'

                # Creamos o actualizamos la asociación
                vu, created = ViviendaUsuario.objects.get_or_create(
                    vivienda=self.object,
                    usuario=u,
                    defaults={'master': master_flag}
                )
                if not created:
                    # si ya existía, actualizamos el campo master
                    vu.master = master_flag
                    vu.save()

            # recargamos la misma página para ver el cambio
            return redirect(request.path)

        # resto del UpdateView normal
        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        comunidad_id = self.request.GET.get('comunidad_id') or self.request.POST.get('comunidad_id')
        if comunidad_id:
            return reverse_lazy('comunidad_update', args=[comunidad_id])
        return super().get_success_url()


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class ViviendaDeleteView(DeleteView):
    model = Vivienda
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('vivienda_list')

    def get_success_url(self):
        """
        Si en la URL hay ?comunidad_id=XX, redirige a la vista
        de edición de esa comunidad. Sino, al listado de Viviendas.
        """
        comunidad_id = self.request.GET.get('comunidad_id')
        if comunidad_id:
            # Redirigimos a la vista "comunidad_update" para esa comunidad
            return reverse('comunidad_update', args=[comunidad_id])
        return super().get_success_url()


@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class ViviendaUsuarioListView(ListView):
    model = ViviendaUsuario
    template_name = 'vivienda_usuario/viviendausuario_list.html'
    context_object_name = 'viviendausuarios'

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class ViviendaUsuarioCreateView(CreateView):
    model = ViviendaUsuario
    form_class = ViviendaUsuarioForm
    template_name = 'vivienda_usuario/viviendausuario_form.html'
    success_url = reverse_lazy('viviendausuario_list')

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class ViviendaUsuarioUpdateView(UpdateView):
    model = ViviendaUsuario
    form_class = ViviendaUsuarioForm
    template_name = 'vivienda_usuario/viviendausuario_form.html'
    success_url = reverse_lazy('viviendausuario_list')


@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class ViviendaUsuarioDeleteView(DeleteView):
    model = ViviendaUsuario
    success_url = reverse_lazy('user_update')

    def post(self, request, *args, **kwargs):
        vivienda_usuario = self.get_object()
        user = vivienda_usuario.usuario
        vivienda = vivienda_usuario.vivienda
        vivienda_nombre = vivienda.vivienda

        comunidad = ComunidadUsuarioVer.objects.filter(usuario=user).first()

        
        # Crear la Petición antes de eliminar la relación
        descripcion = f"La relación del usuario '{user.username}' con la vivienda '{vivienda_nombre}' ha sido eliminada."
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            user=user,
            comunidad=comunidad.comunidad if comunidad else None
        )

        # Eliminar el objeto
        response = super().delete(request, *args, **kwargs)

        # Mensaje de confirmación

        return response


@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class UserListView(ComunidadFiltroMixin, ListView):
    model = User
    template_name = 'user/user_list.html'
    context_object_name = 'users'
    search_fields = ['username', 'first_name', 'last_name', 'email']
    paginate_by = 10


    def get_permitted_user_types(self, tipo_actual):
        jerarquia = {
            'Administrador': ['Administrador', 'Gestor Avanzado', 'Gestor', 'Usuario'],
            'Gestor Avanzado': ['Gestor', 'Usuario'],
            'Gestor': ['Usuario'],
            'Usuario': []
        }
        return jerarquia.get(tipo_actual, [])

    def get_queryset(self):
        user = self.request.user

        # 1) Comunidades del usuario
        com_ids = list(
            ComunidadUsuarioVer.objects
                .filter(usuario=user)
                .values_list('comunidad_id', flat=True)
        )

        # 2) Comunidad seleccionada (GET o única)
        sel = self.request.GET.get('comunidad')
        if not sel and len(com_ids) == 1:
            sel = com_ids[0]

        # 3) Base: usuarios en sus comunidades
        qs = User.objects.filter(
            comunidadusuariover__comunidad_id__in=com_ids
        ).distinct()

        # 4) Restringir a los niveles permitidos
        nivel_actual = getattr(user.userprofile, 'nivel_usuario', None)
        permitidos = self.get_permitted_user_types(nivel_actual)
        if permitidos:
            qs = qs.filter(userprofile__nivel_usuario__in=permitidos)
        else:
            # si no tiene permitidos (p.ej. “Usuario”), no ve a nadie
            return qs.none()

        # 5) Filtrar por comunidad si hay sel
        if sel:
            qs = qs.filter(
                comunidadusuariover__comunidad_id=sel
            ).distinct()

        # 6) Búsqueda
        search_query = self.request.GET.get('search')
        if search_query:
            q = Q()
            for f in self.search_fields:
                q |= Q(**{f'{f}__icontains': search_query})
            qs = qs.filter(q).distinct()

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades
        com_ids = list(
            ComunidadUsuarioVer.objects
                .filter(usuario=user)
                .values_list('comunidad_id', flat=True)
        )
        comunidades = Comunidad.objects.filter(pk__in=com_ids)
        context['comunidades_usuario'] = comunidades

        # Comunidad seleccionada (GET o única)
        sel = self.request.GET.get('comunidad')
        if not sel and comunidades.count() == 1:
            sel = comunidades.first().pk
        context['comunidad_seleccionada'] = str(sel) if sel else ''

        # Permisos de edición
        context['editable_roles'] = ['Administrador', 'Gestor Avanzado']
        context['can_create_delete_update'] = (
            user.is_superuser
            or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        )
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        return context

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class UserCreateView(ComunidadFiltroMixin, CreateView):
    model = User
    form_class = UserForm
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user_list')


    def get_context_data(self, **kwargs):
            # 1) Arrancamos desde el super y extraemos el form de User que ya está en el contexto
            context = super().get_context_data(**kwargs)
            user = self.request.user

            context['can_create_delete_update'] = (
                user.is_superuser
                or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
            )
            # 2) Calculamos el rol y los tipos de usuario permitidos
            tipo_actual = getattr(user, 'userprofile', None) and user.userprofile.nivel_usuario
            tipos_permitidos = self.get_permitted_user_types(tipo_actual)

            # 3) Sacamos comunidad de la URL (solo válida en GET)
            comunidad_id = self.request.GET.get('comunidad')

            # *** NUEVO: Capturar parámetros para el botón volver ***
            back_params = {}
            if comunidad_id:
                back_params['comunidad'] = comunidad_id
            # Siempre incluir search (vacío si no existe)
            back_params['search'] = self.request.GET.get('search', '')
            
            # También capturar cualquier otro parámetro de filtrado que puedas tener
            # back_params['otro_filtro'] = self.request.GET.get('otro_filtro', '')

            # 4) Construimos nuestros dos formularios adicionales
            if self.request.method == 'POST':
                # a) Form de comunidad con los datos enviados
                comunidad_form = ComunidadUsuarioVerForm(self.request.POST, user=user)
                # b) Para el profile_form, buscamos la instancia Comunidad si viene en POST
                cid = self.request.POST.get('comunidad')
                comunidad_obj = Comunidad.objects.filter(pk=cid).first() if cid else None
                profile_form = UserProfileForm(
                    self.request.POST,
                    permitted_types=tipos_permitidos,
                    comunidad=comunidad_obj
                )
            else:
                # GET: pre-llenamos el select de comunidad con initial
                initial = {}
                if comunidad_id:
                    initial['comunidad'] = comunidad_id
                comunidad_form = ComunidadUsuarioVerForm(
                    user=user,
                    initial=initial
                )
                comunidad_obj = Comunidad.objects.filter(pk=comunidad_id).first() if comunidad_id else None
                profile_form = UserProfileForm(
                    permitted_types=tipos_permitidos,
                    comunidad=comunidad_obj
                )

            # 5) Inyectamos en el contexto
            context.update({
                'comunidad_form': comunidad_form,
                'profile_form':   profile_form,
                'back_params': back_params,  # *** NUEVO: Parámetros para volver ***
            })
            return context

    def post(self, request, *args, **kwargs):
        self.object = None
        user = request.user
        tipo_usuario_actual = user.userprofile.nivel_usuario if user.is_authenticated else None
        tipos_permitidos = self.get_permitted_user_types(tipo_usuario_actual)

        form = self.get_form(self.get_form_class())
        comunidad_form = ComunidadUsuarioVerForm(request.POST, user=request.user)  # Pasar el usuario

        # Depurar el valor que llega en el POST para el campo comunidad
        print("Valor de comunidad en POST:", request.POST.get('comunidad'))

        if 'comunidad' in request.POST:
            comunidad_id = request.POST.get('comunidad')
            if comunidad_id:
                try:
                    comunidad = Comunidad.objects.get(pk=comunidad_id)
                except Comunidad.DoesNotExist:
                    comunidad = None
        else:
            comunidad = None

        profile_form = UserProfileForm(request.POST, permitted_types=tipos_permitidos, comunidad=comunidad)

        if form.is_valid() and profile_form.is_valid() and comunidad_form.is_valid():
            return self.form_valid(form, profile_form, comunidad_form)
        else:
            # Mostrar mensajes de error si los formularios no son válidos
            if not form.is_valid():
                print("Errores en el formulario de usuario:", form.errors)
                messages.error(request, "Errores en el formulario de usuario: {}".format(form.errors))

            if not profile_form.is_valid():
                print("Errores en el formulario de perfil:", profile_form.errors)
                messages.error(request, "Errores en el formulario de perfil: {}".format(profile_form.errors))

            if not comunidad_form.is_valid():
                print("Errores en el formulario de comunidad:", comunidad_form.errors)
                messages.error(request, "Errores en el formulario de comunidad: {}".format(comunidad_form.errors))

            return self.form_invalid(form, profile_form, comunidad_form)

    def form_valid(self, form, profile_form, comunidad_form):
        try:
            self.object = form.save(commit=False)
            self.object.save()
            user = self.object

            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()

            comunidad = comunidad_form.cleaned_data.get('comunidad')
            if comunidad:
                ComunidadUsuarioVer.objects.create(usuario=user, comunidad=comunidad)

            # Asegúrate de redirigir cuando el formulario sea válido
            return HttpResponseRedirect(self.get_success_url())

        except Exception as e:
            logger.exception("Error al crear el usuario: {}".format(e))
            messages.error(self.request, "Ocurrió un error al crear el usuario: {}".format(e))
            return self.form_invalid(form, profile_form, comunidad_form)

    def form_invalid(self, form, profile_form, comunidad_form):
        messages.error(self.request, "Formulario inválido. Revisa los errores.")
        return self.render_to_response(self.get_context_data(form=form, profile_form=profile_form, comunidad_form=comunidad_form))

    def get_permitted_user_types(self, tipo_usuario_actual):
        jerarquia = {
            'Administrador': ['Administrador', 'Gestor Avanzado', 'Gestor',  'Usuario'],
            'Gestor Avanzado': ['Gestor',  'Usuario'],
            'Gestor': [ 'Usuario'],
            'Usuario': []
        }
        return jerarquia.get(tipo_usuario_actual, [])

    def get_success_url(self):
        comunidad_id = self.request.GET.get('comunidad', '')
        search = self.request.GET.get('search', '')

        base_url = reverse('user_list')  # Asegúrate de que 'user_list' es el nombre correcto de la vista
        query_params = {}

        if comunidad_id:
            query_params['comunidad'] = comunidad_id
        if search:
            query_params['search'] = search

        if query_params:
            return f"{base_url}?{urlencode(query_params)}"
        return base_url
        

    
@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class UserProfileCreateView(ComunidadFiltroMixin, CreateView):
    model = UserProfile
    form_class = UserProfileForm
    template_name = 'user/user_profile_form.html'
    success_url = reverse_lazy('user_list')

    def get_form(self, form_class=None):
        if form_class is None:
            form_class = self.get_form_class()

        # Obtener el tipo de usuario actual
        user = self.request.user
        tipo_usuario_actual = user.userprofile.nivel_usuario if user.is_authenticated else None
        tipos_permitidos = self.get_permitted_user_types(tipo_usuario_actual)

        # Pasar 'permitted_types' y 'user' al formulario
        return form_class(
            self.request.POST or None,
            permitted_types=tipos_permitidos,
            user=user  # Pasamos el 'user' al formulario
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Filtrar las comunidades en las que está el usuario logueado
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=user)
        context['comunidades_usuario'] = comunidades_usuario

        return context

    def get_permitted_user_types(self, tipo_usuario_actual):
        jerarquia = {
            'Administrador': ['Gestor Avanzado', 'Gestor',  'Usuario'],
            'Gestor Avanzado': ['Gestor',  'Usuario'],
            'Gestor': [ 'Usuario'],
            'Usuario': []
        }
        return jerarquia.get(tipo_usuario_actual, [])

    def form_valid(self, form):
        user_id = self.kwargs.get('user_id')
        user = get_object_or_404(User, pk=user_id)
        profile = form.save(commit=False)
        profile.user = user
        profile.save()

        # Manejar la asociación a la comunidad
        comunidad = form.cleaned_data.get('comunidad')
        if comunidad:
            ComunidadUsuarioVer.objects.create(usuario=user, comunidad=comunidad)

        return redirect(self.success_url)
    
@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class UserUpdateView(ComunidadFiltroMixin, UpdateView):
    model = User
    form_class = UserForm
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user_list')

    # — Las 4 SQL que utilizamos para sacar puertas por llave —
    _q1 = """
        SELECT p.id, p.puerta, p.numpuerta, pil.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_permisos_instalaciones_llaves pil ON l.id = pil.llaves_id
    INNER JOIN backend_puertas p                   ON pil.instalaciones_id = p.instalaciones_id
         WHERE l.id = %s
    """
    _q2 = """
        SELECT p.id, p.puerta, p.numpuerta, pit.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_userprofile up                         ON l.usuario_id = up.user_id
    INNER JOIN backend_permisos_instalaciones_tiposusuarios pit ON up.tipo_usuario = pit.tipo_usuario_id
    INNER JOIN backend_puertas p                             ON pit.instalaciones_id = p.instalaciones_id
         WHERE l.id = %s
    """
    _q3 = """
        SELECT p.id, p.puerta, p.numpuerta, pp.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_permisospuertas pp ON l.id = pp.llave_id
    INNER JOIN backend_puertas p          ON pp.puerta_id = p.id
         WHERE l.id = %s
    """
    _q4 = """
        SELECT p.id, p.puerta, p.numpuerta, pt.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_userprofile up                ON l.usuario_id = up.user_id
    INNER JOIN backend_permisostiposusuarios pt     ON up.tipo_usuario = pt.tipo_usuario_id
    INNER JOIN backend_puertas p                    ON pt.puerta_id = p.puerta
         WHERE l.id = %s
    """
    def get_object(self, queryset=None):
        user = super().get_object(queryset)
        if not hasattr(user, 'userprofile'):
            UserProfile.objects.create(user=user)
        return user

    def get_permitted_user_types(self, tipo_usuario_actual):
        jerarquia = {
            'Administrador': ['Administrador', 'Gestor Avanzado', 'Gestor', 'Usuario'],
            'Gestor Avanzado': ['Gestor', 'Usuario'],
            'Gestor': ['Usuario'],
            'Usuario': []
        }
        return jerarquia.get(tipo_usuario_actual, [])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        userlogueado = self.request.user

        # — Básicos —
        context['user'] = user
        context['can_create_delete_update'] = (
            userlogueado.is_superuser
            or userlogueado.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        )

    # Verificar si el usuario logueado puede copiar (pertenece a más de una comunidad)
        if self.object:  # Solo en modo edición
            user_communities_count = ComunidadUsuarioVer.objects.filter(
                usuario=self.request.user
            ).count()
            context['user_can_copy'] = user_communities_count > 1

        # — Combinar TODO en un solo flag — 
        context['show_copy_button'] = (
            bool(self.object)
            and context['user_can_copy']
            and context['can_create_delete_update']
        )

        # — Comunidades del usuario y no usuario —
        cs_log = ComunidadUsuarioVer.objects.filter(usuario=userlogueado)
        cvs_user = ComunidadUsuarioVer.objects.filter(usuario=user, comunidad__in=cs_log.values('comunidad'))
        context['comunidades_usuario']    = cvs_user
        context['comunidades_no_usuario'] = Comunidad.objects.filter(
            pk__in=cs_log.values_list('comunidad_id', flat=True)
        ).exclude(pk__in=cvs_user.values_list('comunidad_id', flat=True))

        # Viviendas que el usuario ya tiene:
        v_user = ViviendaUsuario.objects.filter(usuario=user)
        context['viviendas_usuario'] = v_user

        # Comunidades a las que pertenece el usuario que estamos editando:
        comunidades_user = ComunidadUsuarioVer.objects \
            .filter(usuario=user) \
            .values_list('comunidad_id', flat=True)

        # Ahora: todas las Vivienda cuyos bloques pertenezcan a esas comunidades
        # y que aún no estén en v_user:
        context['viviendas_no_usuario'] = Vivienda.objects.filter(
            bloque__comunidad_id__in=comunidades_user
        ).exclude(
            pk__in=v_user.values_list('vivienda_id', flat=True)
        ).order_by(
            'bloque__bloque', 'vivienda'
        )

        # — Llaves del usuario —
        llaves_usuario = Llaves.objects.filter(usuario=user, accion__isnull=True)
        context['llaves_usuario'] = llaves_usuario

        # — Puertas que puede abrir (por cada llave) —
        user_llaves_y_puertas = []
        for llave in llaves_usuario:
            puertas_raw = []
            for sql in (self._q1, self._q2, self._q3, self._q4):
                with connection.cursor() as cursor:
                    cursor.execute(sql, [llave.id])
                    puertas_raw.extend(cursor.fetchall())

            # eliminar duplicados
            puertas_map = {}
            for pid, nombre, num, hid, did in puertas_raw:
                if pid not in puertas_map:
                    puertas_map[pid] = {
                        'id': pid,
                        'puerta': nombre,
                        'numpuerta': num,
                        'horario_id': hid,
                        'dispositivo_id': did,
                    }

            valid_ids = set(
                Puertas.objects
                    .filter(pk__in=puertas_map.keys())
                    .exclude(accion="Pendiente borrado")
                    .values_list('pk', flat=True)
            )

            puertas_map = {
                pid: datos
                for pid, datos in puertas_map.items()
                if pid in valid_ids
            }   

            # cargar permitir_link
            allow_map = dict(
                Puertas.objects
                      .filter(pk__in=puertas_map.keys())
                      .values_list('pk', 'permitir_link')
            )

            puertas_list = []
            for data in puertas_map.values():
                data['permitir_link'] = allow_map.get(data['id'], False)
                puertas_list.append(data)

            user_llaves_y_puertas.append({
                'llave': llave,
                'puertas': puertas_list,
            })

        context['user_llaves_y_puertas'] = user_llaves_y_puertas

        # — Formularios de comunidad y perfil —
        tipo_act = getattr(userlogueado.userprofile, 'nivel_usuario', None)
        permitidos = self.get_permitted_user_types(tipo_act)

        if self.request.method == 'POST':
            cv = ComunidadUsuarioVer.objects.filter(usuario=user).first()
            comunidad_form = ComunidadUsuarioVerForm(self.request.POST, instance=cv, user=userlogueado)
            if comunidad_form.is_valid():
                comunidad = comunidad_form.cleaned_data['comunidad']
            else:
                cid = self.request.POST.get('comunidad')
                comunidad = Comunidad.objects.filter(pk=cid).first() if cid else None

            profile_form = UserProfileForm(
                self.request.POST,
                instance=user.userprofile,
                permitted_types=permitidos,
                comunidad=comunidad
            )
        else:
            cv = ComunidadUsuarioVer.objects.filter(usuario=user).first()
            comunidad = cv.comunidad if cv else None
            comunidad_form = ComunidadUsuarioVerForm(instance=cv, user=userlogueado)
            profile_form = UserProfileForm(
                instance=user.userprofile,
                permitted_types=permitidos,
                comunidad=comunidad
            )

        context['form']           = self.get_form(self.get_form_class())
        context['comunidad_form'] = comunidad_form
        context['profile_form']   = profile_form

        # — Form AperturaPinHorario —
        context['form_apertura_pin'] = AperturaPinHorarioUsuarioForm(
            initial={'user': user},
            comunidad=comunidad
        )

        # — Aperturas PIN existentes —
        context['aperturas_pin'] = AperturaPinHorario.objects.filter(
            user=user,
            puerta__accion__isnull=True
        )
        # Solo los pasamos si vinieron en la URL
        comunidad = self.request.GET.get('comunidad')
        search = self.request.GET.get('search')
        if comunidad or search:
            context['back_params'] = {
                'comunidad': comunidad,
                'search': search,
            }


        return context

    def form_valid(self, form):
        context = self.get_context_data()
        profile_form = context['profile_form']
        comunidad_form = context['comunidad_form']

        if form.is_valid() and profile_form.is_valid() and comunidad_form.is_valid():
            user = form.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()

            comunidad = comunidad_form.cleaned_data.get('comunidad')

            # Actualizar la asociación con la comunidad
            # Añadir la comunidad solo si no está ya asociada
            if comunidad and not ComunidadUsuarioVer.objects.filter(usuario=user, comunidad=comunidad).exists():
                ComunidadUsuarioVer.objects.create(usuario=user, comunidad=comunidad)

            return super().form_valid(form)
        else:
            return self.render_to_response(self.get_context_data(form=form))

    def post(self, request, *args, **kwargs):
        # Aseguramos que self.object esté definido antes de operar
        self.object = self.get_object()

        user = self.object  # Ya que lo cargamos con get_object
        vivienda_usuario = self.get_object()

        if 'add_to_comunidad' in request.POST:
            comunidad_nombre = request.POST.get('comunidad_nombre')
            if comunidad_nombre:
                comunidad = get_object_or_404(Comunidad, comunidad=comunidad_nombre)
                # Verificar si ya existe la asociación
                if not ComunidadUsuarioVer.objects.filter(usuario=user, comunidad=comunidad).exists():
                    # Crear la asociación
                    ComunidadUsuarioVer.objects.create(usuario=user, comunidad=comunidad)

            else:
                messages.error(request, "Debe seleccionar una comunidad.")
            return redirect('user_update', pk=user.pk)
        
        if 'add_to_vivienda' in request.POST:
            vivienda_id = request.POST.get('vivienda_nombre')  # Asegúrate de que el nombre del campo coincide con el del formulario
            if vivienda_id:
                vivienda = get_object_or_404(Vivienda, pk=vivienda_id)
                es_master = 'vivienda_master' in request.POST  # Captura si el checkbox está marcado

                ViviendaUsuario.objects.create(
                    usuario=user,
                    vivienda=vivienda,
                    master=es_master,  # Guarda el valor del checkbox
                    fecha_creacion=timezone.now()
                )
                return redirect(request.path_info)

        # # Procesar el borrado de la llave
        # if 'delete_llave' in request.POST:
        #     llave_id = request.POST.get('delete_llave_id')
        #     if llave_id:
        #         llave = get_object_or_404(Llaves, pk=llave_id, usuario=user)
        #         llave_nombre = llave.llave

        #         comunidad_usuario = ComunidadUsuarioVer.objects.filter(usuario=user).first()

        #         # Crear la petición antes de eliminar la llave
        #         descripcion = f"Llave '{llave_nombre}' del usuario '{user.username}' ha sido eliminada."
        #         Peticiones.objects.create(
        #             descripcion=descripcion,
        #             estado='Pendiente',
        #             user=user,
        #             llave=llave,
        #             comunidad=comunidad_usuario.comunidad if comunidad_usuario else None,
        #             fecha_creacion=timezone.now()
        #         )

        #         # Eliminar la llave después de crear la petición
        #         llave.delete()

        #         return redirect('user_update', pk=user.pk)
            
        # Procesar el borrado de la relación entre vivienda y usuario
        # Procesar el borrado de la relación entre vivienda y usuario
        if 'delete_vivienda_usuario' in request.POST:
            vivienda_usuario_ver_id = request.POST.get('delete_vivienda_usuario_id')
            if vivienda_usuario_ver_id:
                vivienda_usuario_ver = get_object_or_404(ViviendaUsuario, id=vivienda_usuario_ver_id)
                vivienda_usuario_ver.delete()  # Elimina el registro sin crear una petición
                return redirect('user_update', pk=user.pk)
            
        # Procesar la creación de AperturaPinHorario
        if 'add_apertura_pin' in request.POST:
            comunidad_usuario_ver = ComunidadUsuarioVer.objects.filter(usuario=user).first()
            comunidad = comunidad_usuario_ver.comunidad if comunidad_usuario_ver else None

            form = AperturaPinHorarioUsuarioForm(request.POST, comunidad=comunidad)


            # Controlar el error de integridad al intentar insertar una combinación duplicada
            if form.is_valid():
                try:
                    apertura_pin = form.save(commit=False)
                    apertura_pin.user = user  # Asignamos el usuario
                    apertura_pin.save()
                except IntegrityError:
                    # Capturamos el error de integridad y agregamos un mensaje de error
                    form.add_error(None, "No se puede asignar la misma puerta, horario y PIN para el mismo usuario.")
                    context = self.get_context_data()
                    context['form_apertura_pin'] = form
                    return self.render_to_response(context)

                return redirect('user_update', pk=user.pk)

            else:
                context = self.get_context_data()
                context['form_apertura_pin'] = form
                return self.render_to_response(context)

        # Procesar la eliminación de AperturaPinHorario
        if 'remove_apertura_pin' in request.POST:
            pin_id = request.POST.get('remove_apertura_pin')
            if pin_id:
                apertura_pin = get_object_or_404(AperturaPinHorario, pk=pin_id)
                apertura_pin.delete()
            return redirect('user_update', pk=user.pk)

        # Si no se manejó ninguna de las acciones anteriores, delegar al método padre
        return super().post(request, *args, **kwargs)
    

def user_copy_view(request, user_id):
    print(f"Método: {request.method}")
    
    # Obtener el usuario original
    original_user = get_object_or_404(User, pk=user_id)
    original_profile = get_object_or_404(UserProfile, user=original_user)
    
    # Obtener la comunidad origen del usuario original
    original_user_community = ComunidadUsuarioVer.objects.filter(
        usuario=original_user
    ).select_related('comunidad').first()
    
    if not original_user_community:
        messages.error(request, "El usuario original no pertenece a ninguna comunidad.")
        return redirect('user_list')
    
    comunidad_origen_id = original_user_community.comunidad.id
    
    # 🔧 FUNCIÓN para formatear ID con padding
    def format_comunidad_id(comunidad_id):
        """
        Formatea el ID de comunidad con padding de ceros para IDs < 100
        Ejemplos: 1 -> "01", 5 -> "05", 100 -> "100"
        """
        id_num = int(comunidad_id)
        if id_num < 100:
            return f"{id_num:02d}"  # Padding de 2 dígitos
        else:
            return str(id_num)  # Sin padding para IDs >= 100

    # Formatear el ID de origen con padding
    comunidad_origen_prefix = format_comunidad_id(comunidad_origen_id)
    
    # 🐛 DEBUG: Imprimir valores para debugging
    print(f"Usuario original: {original_user.username}")
    print(f"Comunidad origen ID: {comunidad_origen_id}")
    print(f"Prefijo origen (con padding): {comunidad_origen_prefix}")
    print(f"¿Username empieza con prefijo origen? {original_user.username.startswith(comunidad_origen_prefix)}")

    # Obtener comunidades disponibles para el usuario logueado (excluyendo la origen)
    user_communities = ComunidadUsuarioVer.objects.filter(
        usuario=request.user
    ).exclude(
        comunidad_id=original_user_community.comunidad.id
    ).select_related('comunidad')
    
    # Obtener las llaves del usuario original
    user_keys = Llaves.objects.filter(usuario=original_user)
    
    if request.method == 'POST':
        print("POST data:", request.POST)
        
        comunidad_id = request.POST.get('comunidad_destino')
        tipo_usuario_id = request.POST.get('tipo_usuario')
        
        print(f"Comunidad destino ID: {comunidad_id}, Tipo Usuario ID: {tipo_usuario_id}")
        
        if not comunidad_id or not tipo_usuario_id:
            messages.error(request, "Debe seleccionar una comunidad y un tipo de usuario.")
            return redirect('user_copy', user_id=user_id)
        
        try:
            comunidad_destino = get_object_or_404(Comunidad, pk=comunidad_id)

            # 🔧 MEJORADO: Lógica para generar el nuevo username con padding
            def generate_new_username(original_username, origen_id, destino_id):
                """
                Genera el nuevo username con el sistema de padding correcto
                """
                # Formatear IDs con padding
                origen_prefix = format_comunidad_id(origen_id)
                destino_prefix = format_comunidad_id(destino_id)
                
                print(f"Generando username:")
                print(f"  Original: {original_username}")
                print(f"  Prefijo origen: {origen_prefix}")
                print(f"  Prefijo destino: {destino_prefix}")
                
                # Remover prefijo de origen si existe
                if original_username.startswith(origen_prefix):
                    base_username = original_username[len(origen_prefix):]
                    print(f"  Base username (sin prefijo): '{base_username}'")
                else:
                    base_username = original_username
                    print(f"  Base username (sin cambios): '{base_username}'")
                    print(f"  ⚠️  ADVERTENCIA: El username no empieza con el prefijo esperado")
                
                new_username = f"{destino_prefix}{base_username}"
                print(f"  Nuevo username: {new_username}")
                
                return new_username

            new_username = generate_new_username(
                original_user.username, 
                comunidad_origen_id, 
                comunidad_id
            )
            
            # Verificar si el username ya existe
            if User.objects.filter(username=new_username).exists():
                messages.error(request, f"El usuario {new_username} ya existe.")
                return redirect('user_copy', user_id=user_id)
            
            # Crear nuevo usuario
            new_user = User.objects.create(
                username=new_username,
                email=None,
                first_name=original_user.first_name,
                last_name=original_user.last_name,
                is_staff=original_user.is_staff
            )
            new_user.password = original_user.password
            new_user.save()
            
            print(f"✅ Usuario creado: {new_user.username}")
            
            # Crear perfil del nuevo usuario
            tipo_usuario = get_object_or_404(TipoUsuario, pk=tipo_usuario_id)
            
            UserProfile.objects.create(
                user=new_user,
                nivel_usuario=original_profile.nivel_usuario,
                tipo_usuario=tipo_usuario,
                avisos=original_profile.avisos,
                is_master=original_profile.is_master
            )
            
            print("✅ Perfil de usuario creado")
            
            # Asociar usuario a la comunidad destino
            ComunidadUsuarioVer.objects.create(
                usuario=new_user,
                comunidad=comunidad_destino
            )
            
            print("✅ Usuario asociado a comunidad destino")
            
            # Copiar llaves
            llaves_creadas = 0
            for llave in user_keys:
                Llaves.objects.create(
                    llave=llave.llave,
                    descripcion=llave.descripcion,
                    codigo=llave.codigo,
                    activo=llave.activo,
                    usuario=new_user,
                    codigo_hex=llave.codigo_hex,
                    codigo_hex_invertido=llave.codigo_hex_invertido
                )
                llaves_creadas += 1
            
            print(f"✅ Llaves creadas: {llaves_creadas}")
            
            return redirect('user_update', pk=new_user.pk)
            
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            messages.error(request, f"Error al copiar usuario: {str(e)}")
            return redirect('user_copy', user_id=user_id)
    
    context = {
        'original_user': original_user,
        'original_profile': original_profile,
        'user_communities': user_communities,
        'user_keys': user_keys,
        'comunidad_origen_id': comunidad_origen_prefix,  # 🔧 Pasar el prefijo formateado
    }
    
    return render(request, 'user/user_copy_form.html', context)


def user_move_view(request, user_id):
    print(f"=== INICIO user_move_view ===")
    print(f"Método de request: {request.method}")
    print(f"User ID: {user_id}")
    print(f"Usuario logueado: {request.user}")
    
    # 🔧 FUNCIÓN para formatear ID con padding dinámico (igual que en copia)
    def format_comunidad_id(comunidad_id):
        """
        Formatea el ID de comunidad con padding de ceros para IDs < 100
        Ejemplos: 1 -> "01", 5 -> "05", 100 -> "100"
        """
        id_num = int(comunidad_id)
        if id_num < 100:
            return f"{id_num:02d}"  # Padding de 2 dígitos
        else:
            return str(id_num)  # Sin padding para IDs >= 100
    
    # 🔧 FUNCIÓN para extraer y remover prefijo dinámicamente
    def extract_and_remove_prefix(username):
        """
        Extrae el prefijo numérico del username y devuelve el username sin prefijo
        """
        if not username:
            return '', username
        
        # Buscar el primer número al inicio del username
        match = re.match(r'^(\d+)(.*)$', username)
        if match:
            prefix = match.group(1)
            suffix = match.group(2)
            print(f"Prefijo extraído: '{prefix}', Sufijo: '{suffix}'")
            return prefix, suffix
        else:
            print(f"No se encontró prefijo numérico en: '{username}'")
            return '', username
    
    # Función para eliminar prefijo numérico (mantener para compatibilidad con llaves)
    def remove_numeric_prefix(text):
        """Elimina números del inicio del texto (ej: '01usuario' -> 'usuario')"""
        return re.sub(r'^\d+', '', text)
    
    # Obtener el usuario original
    original_user = get_object_or_404(User, pk=user_id)
    original_profile = get_object_or_404(UserProfile, user=original_user)
    print(f"Usuario original encontrado: {original_user.username}")
    
    # Obtener las comunidades del usuario original (para excluirlas)
    original_user_communities = ComunidadUsuarioVer.objects.filter(
        usuario=original_user
    ).values_list('comunidad_id', flat=True)
    print(f"Comunidades del usuario original: {list(original_user_communities)}")
    
    # Obtener comunidades disponibles para el usuario logueado
    user_communities = ComunidadUsuarioVer.objects.filter(
        usuario=request.user
    ).exclude(
        comunidad_id__in=original_user_communities
    ).select_related('comunidad')
    print(f"Comunidades disponibles para trasladar: {[c.comunidad.comunidad for c in user_communities]}")
    
    # Obtener las llaves del usuario original
    user_keys = Llaves.objects.filter(usuario=original_user)
    print(f"Llaves del usuario: {user_keys.count()}")
    
    # Si no hay comunidades disponibles para trasladar, mostrar mensaje
    if not user_communities.exists():
        print("No hay comunidades disponibles para trasladar")
        messages.warning(request, "No hay comunidades disponibles para trasladar este usuario.")
        return redirect('user_update', pk=user_id)
    
    if request.method == 'POST':
        print("=== PROCESANDO POST ===")
        print(f"POST data completo: {dict(request.POST)}")
        
        comunidad_id = request.POST.get('comunidad_destino')
        tipo_usuario_id = request.POST.get('tipo_usuario')
        
        print(f"Comunidad ID recibido: '{comunidad_id}' (tipo: {type(comunidad_id)})")
        print(f"Tipo Usuario ID recibido: '{tipo_usuario_id}' (tipo: {type(tipo_usuario_id)})")
        
        # Validaciones con debugging
        if not comunidad_id:
            print("ERROR: No se seleccionó una comunidad")
            messages.error(request, "No se seleccionó una comunidad.")
            return redirect('user_move', user_id=user_id)
            
        if not tipo_usuario_id:
            print("ERROR: No se seleccionó un tipo de usuario")
            messages.error(request, "No se seleccionó un tipo de usuario.")
            return redirect('user_move', user_id=user_id)
        
        print("Validaciones básicas pasadas, iniciando proceso de traslado...")
        
        try:
            print(f"Buscando comunidad con ID: {comunidad_id}")
            comunidad_destino = get_object_or_404(Comunidad, pk=comunidad_id)
            print(f"Comunidad destino encontrada: {comunidad_destino.comunidad}")
            
            print(f"Buscando tipo de usuario con ID: {tipo_usuario_id}")
            tipo_usuario = get_object_or_404(TipoUsuario, pk=tipo_usuario_id)
            print(f"Tipo de usuario encontrado: {tipo_usuario.nombre}")
            
            now = timezone.now()
            print(f"Timestamp: {now}")
            
            # Obtener las comunidades originales del usuario
            comunidades_originales = ComunidadUsuarioVer.objects.filter(usuario=original_user)
            print(f"Comunidades originales del usuario: {[c.comunidad.comunidad for c in comunidades_originales]}")
            
            # PASO 1: Marcar las llaves originales como "Pendiente borrado"
            print("=== PASO 1: MARCANDO LLAVES COMO PENDIENTE BORRADO ===")
            llaves_marcadas = user_keys.update(accion='Pendiente borrado')
            print(f"Llaves marcadas como pendiente borrado: {llaves_marcadas}")
            
            # PASO 2: Crear peticiones para cada llave que se traslada
            print("=== PASO 2: CREANDO PETICIONES PARA CADA LLAVE ===")
            peticiones_llaves = 0
            for llave in user_keys:
                Peticiones.objects.create(
                    descripcion=f"Eliminada la llave '{llave.llave}' del usuario '{original_user.username}'",
                    estado='Pendiente',
                    fecha_creacion=now,
                    user=original_user,
                    llave=llave,
                    comunidad=comunidad_destino  # Comunidad destino
                )
                peticiones_llaves += 1
                print(f"Petición creada para trasladar llave {llave.llave}")
            
            print(f"Total peticiones de llaves creadas: {peticiones_llaves}")
            
            # PASO 3: Crear peticiones para eliminar usuario de cada comunidad original
            print("=== PASO 3: CREANDO PETICIONES PARA ELIMINAR USUARIO DE COMUNIDADES ORIGINALES ===")
            peticiones_usuario = 0
            for com_original in comunidades_originales:
                Peticiones.objects.create(
                    descripcion=f"Eliminar usuario '{original_user.username}' de la comunidad '{com_original.comunidad.comunidad}'.",
                    estado='Pendiente',
                    fecha_creacion=now,
                    user=original_user,
                    llave=None,  # No hay llave específica
                    comunidad=com_original.comunidad
                )
                peticiones_usuario += 1
                print(f"Petición creada para eliminar usuario de comunidad {com_original.comunidad.comunidad}")
            
            print(f"Total peticiones de usuario creadas: {peticiones_usuario}")
            
            # PASO 4: Crear nuevo usuario con lógica de prefijo dinámico
            print("=== PASO 4: CREANDO NUEVO USUARIO ===")
            
            # 🔧 USAR LÓGICA DINÁMICA DE PREFIJO
            current_prefix, username_sin_prefijo = extract_and_remove_prefix(original_user.username)
            new_prefix = format_comunidad_id(comunidad_id)
            new_username = f"{new_prefix}{username_sin_prefijo}"
            
            print(f"=== GENERACIÓN DE NUEVO USERNAME ===")
            print(f"Username original: {original_user.username}")
            print(f"Prefijo actual: {current_prefix}")
            print(f"Username sin prefijo: {username_sin_prefijo}")
            print(f"Nuevo prefijo (con padding): {new_prefix}")
            print(f"Nuevo username generado: {new_username}")
            
            # Verificar si el username ya existe
            if User.objects.filter(username=new_username).exists():
                print(f"ERROR: El usuario {new_username} ya existe")
                messages.error(request, f"El usuario {new_username} ya existe.")
                return redirect('user_move', user_id=user_id)
            
            # Crear nuevo usuario
            new_user = User.objects.create(
                username=new_username,
                email=original_user.email,
                first_name=original_user.first_name,
                last_name=original_user.last_name,
                is_staff=original_user.is_staff
            )
            new_user.password = original_user.password
            new_user.save()
            print(f"Nuevo usuario creado: {new_user.username} (ID: {new_user.pk})")
            
            # Crear perfil del nuevo usuario
            new_profile = UserProfile.objects.create(
                user=new_user,
                nivel_usuario=original_profile.nivel_usuario,
                tipo_usuario=tipo_usuario,
                avisos=original_profile.avisos,
                is_master=original_profile.is_master
            )
            print(f"Perfil creado para usuario {new_user.username}")
            
            # Asociar nuevo usuario a la comunidad destino
            comunidad_usuario = ComunidadUsuarioVer.objects.create(
                usuario=new_user,
                comunidad=comunidad_destino
            )
            print(f"Usuario {new_user.username} asociado a comunidad {comunidad_destino.comunidad}")
            
            # PASO 5: Crear llaves del nuevo usuario
            print("=== PASO 5: CREANDO LLAVES DEL NUEVO USUARIO ===")
            llaves_creadas = 0
            for llave in user_keys:
                # Eliminar prefijo numérico de la llave original
                llave_sin_prefijo = remove_numeric_prefix(llave.llave)
                new_llave_name = f"{llave_sin_prefijo}"
                
                print(f"=== GENERACIÓN DE NUEVA LLAVE ===")
                print(f"Llave original: {llave.llave}")
                print(f"Llave sin prefijo: {llave_sin_prefijo}")
                print(f"Nueva llave: {new_llave_name}")
                
                nueva_llave = Llaves.objects.create(
                    llave=new_llave_name,
                    descripcion=llave.descripcion,
                    codigo=llave.codigo,
                    activo=llave.activo,
                    usuario=new_user,
                    codigo_hex=llave.codigo_hex,
                    codigo_hex_invertido=llave.codigo_hex_invertido,
                )
                llaves_creadas += 1
                print(f"Nueva llave creada: {nueva_llave.llave}")
            
            print(f"Total llaves creadas: {llaves_creadas}")
            
            print("=== TRASLADO COMPLETADO EXITOSAMENTE ===")
            return redirect('user_update', pk=new_user.pk)
            
        except Exception as e:
            print(f"=== ERROR EN EL PROCESO ===")
            print(f"Tipo de error: {type(e).__name__}")
            print(f"Mensaje de error: {str(e)}")
            import traceback
            print(f"Traceback completo: {traceback.format_exc()}")
            messages.error(request, f"Error al trasladar usuario: {str(e)}")
            return redirect('user_move', user_id=user_id)
    else:
        print("=== MOSTRANDO FORMULARIO (GET) ===")
    
    context = {
        'original_user': original_user,
        'original_profile': original_profile,
        'user_communities': user_communities,
        'user_keys': user_keys,
        'is_move': True,
    }
    
    print(f"=== RENDERIZANDO TEMPLATE ===")
    print(f"Contexto: user_communities={user_communities.count()}, user_keys={user_keys.count()}")
    
    return render(request, 'user/user_move_form.html', context)

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class UserDeleteView(ComunidadFiltroMixin, DeleteView):
    model = User
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('user_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()  # Necesario para que get_success_url no rompa

        # Si deseas hacer borrado real
        self.object.delete()

        # O si usas borrado lógico (ej. marcar como inactivo):
        # self.object.is_active = False
        # self.object.save()

        return redirect(self.get_success_url())  # Mantendrá los filtros gracias al mixin


@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class HorariosListView(ComunidadFiltroMixin, SearchMixin, ListView):
    model = Horarios
    template_name = 'horarios/horarios_list.html'
    context_object_name = 'horarios'
    search_fields = ['nombre', 'comunidad__comunidad']
    paginate_by = 10


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades relacionadas con el usuario
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        context['comunidades_usuario'] = comunidades_usuario

        # Agregar permisos al contexto
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        comunidad_id = self.request.GET.get('comunidad')
        context['comunidad_seleccionada'] = comunidad_id
        return context

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Obtener comunidades a las que pertenece el usuario
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()

        # Filtrar los horarios por las comunidades del usuario
        queryset = queryset.filter(comunidad__in=comunidades_usuario, instalaciones__isnull=True)

        # Filtrar por comunidad si se ha seleccionado en el GET
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            queryset = queryset.filter(comunidad_id=comunidad_id)

        # Excluir los horarios marcados como "Pendiente borrado"
        queryset = queryset.filter(accion__isnull=True)

        return queryset

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class HorariosCreateView(ComunidadFiltroMixin, CreateView):
    model = Horarios
    form_class = HorariosForm
    template_name = 'horarios/horarios_form.html'
    success_url = reverse_lazy('horarios_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        # Filtrar comunidades relacionadas con el usuario
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            initial['comunidad'] = comunidad_id
        return initial


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_gestorfincas_gestorfincasavanzado, login_url=reverse_lazy('home'))], name='dispatch')
class HorariosUpdateView(ComunidadFiltroMixin, UpdateView):
    model = Horarios
    form_class = HorariosForm
    template_name = 'horarios/horarios_form.html'
    success_url = reverse_lazy('horarios_list')
    context_object_name = 'horario' 

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Obtener el horario actual
        horario = self.get_object()
        # Filtrar AperturaPinHorario relacionados con el horario
        context['apertura_pins'] = AperturaPinHorario.objects.filter(horario=horario)
        context['horario'] = horario

        return context
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        # Filtrar comunidades relacionadas con el usuario
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs

    def form_valid(self, form):
        # Primero actualizamos el horario
        response = super().form_valid(form)

        # Crear la petición asociada al horario actualizado
        Peticiones.objects.create(
            descripcion=f"Edicion de Horario: {self.object.nombre}",
            estado='Pendiente',
            horario=self.object,
            comunidad=self.object.comunidad, 
        )

        return response


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class HorariosDeleteView(ComunidadFiltroMixin, DeleteView):
    model = Horarios
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('horarios_list')

    def post(self, request, *args, **kwargs):
        # Obtener el objeto Horarios
        self.object = self.get_object()  # 👈 ASIGNACIÓN NECESARIA

        self.object.accion = 'Pendiente borrado'
        self.object.save()

        # Crear la petición para notificar que el horario fue marcado como "Pendiente borrado"
        descripcion = f"El horario '{self.object.nombre}' ha sido marcado como 'Pendiente borrado'."
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            horario=self.object,
            fecha_creacion=timezone.now(),
            comunidad=self.object.comunidad
        )

        # Verificar desde dónde se realizó la solicitud de eliminación
        referer = request.META.get('HTTP_REFERER')
        if referer:
            # Redirigir a la misma página desde la que se hizo la solicitud
            if 'update' in referer:
                return redirect(referer)    

        return redirect(self.get_success_url())  # ← CAMBIO AQUÍ TAMBIÉN


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class Horarios2ListView(ListView):
    model = Horarios2
    template_name = 'horarios2/horarios2_list.html'
    context_object_name = 'veranos'

    def get_queryset(self):
        self.padre = get_object_or_404(Horarios, pk=self.kwargs['pk'])
        return Horarios2.objects.filter(horario_padre=self.padre).order_by('fecha_aplicacion')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['padre'] = self.padre
        return ctx

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class Horarios2CreateView(CreateView):
    model = Horarios2
    form_class = Horarios2Form
    template_name = 'horarios2/horarios2_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.padre = get_object_or_404(Horarios, pk=kwargs['padre_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        initial = super().get_initial()

        # Usamos el padre que ya cargaste en dispatch
        initial['horario_padre'] = self.padre
        initial['comunidad']     = self.padre.comunidad

        # Copiar valores de campos comunes del padre (si existen en ambos modelos)
        for field in [f.name for f in Horarios2._meta.fields if f.name not in ('id', 'horario_padre', 'comunidad')]:
            if hasattr(self.padre, field):
                initial[field] = getattr(self.padre, field)

        return initial

    def form_valid(self, form):
        form.instance.horario_padre = self.padre
        form.instance.comunidad     = self.padre.comunidad
        # validar fecha_aplicacion no vacía
        if not form.cleaned_data.get('fecha_aplicacion'):
            form.add_error('fecha_aplicacion', 'La fecha de aplicación es obligatoria.')
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('horarios2_list', args=[self.padre.pk])

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # expón `pk` junto al padre:
        ctx['padre']    = self.padre
        ctx['pk']       = self.padre.pk
        ctx['horario_padre_id'] = self.kwargs.get('horario_pk')  # o como lo pases en la URL

        return ctx

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class Horarios2UpdateView(UpdateView):
    model = Horarios2
    form_class = Horarios2Form
    template_name = 'horarios2/horarios2_form.html'

    def dispatch(self, request, *args, **kwargs):
        # para poder usar self.padre después
        self.object = self.get_object()
        self.padre = self.object.horario_padre
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['padre'] = self.padre
        return ctx

    def form_valid(self, form):
        if not form.cleaned_data.get('fecha_aplicacion'):
            form.add_error('fecha_aplicacion', 'La fecha de aplicación es obligatoria.')
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('horarios2_list', args=[self.padre.pk])

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class Horarios2DeleteView(DeleteView):
    model = Horarios2
    template_name = 'base_confirm_delete.html'

    def get_success_url(self):
        padre_pk = self.object.horario_padre.pk
        return reverse_lazy('horarios2_list', args=[padre_pk])

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class AperturaPinHorarioListView(ListView):
    model = AperturaPinHorario
    template_name = 'apertura_horarios/apertura_horarios_list.html'
    context_object_name = 'AperturaPinHorario'

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class AperturaPinHorarioCreateView(CreateView):
    model = AperturaPinHorario
    form_class = AperturaPinHorarioForm
    template_name = 'apertura_horarios/apertura_horarios_form.html'
    success_url = reverse_lazy('AperturaPinHorario_list')

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class AperturaPinHorarioUpdateView(UpdateView):
    model = AperturaPinHorario
    form_class = AperturaPinHorarioForm
    template_name = 'apertura_horarios/apertura_horarios_form.html'
    success_url = reverse_lazy('AperturaPinHorario_list')

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class AperturaPinHorarioDeleteView(DeleteView):
    model = AperturaPinHorario
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('AperturaPinHorario_list')


@method_decorator(user_passes_test(acceso_staff_administrador), name='dispatch')
class PeticionesListView(ListView):
    model = Peticiones
    template_name = 'peticiones/peticiones_list.html'
    context_object_name = 'peticiones'
    paginate_by = 10

    def dispatch(self, request, *args, **kwargs):
        # Redirigir si no hay parámetros en la URL
        if 'estado' not in request.GET:
            return redirect(f"{request.path}?estado=Pendiente&comunidad=")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        user = self.request.user
        comunidades_visibles = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad_id', flat=True)

        queryset = super().get_queryset().filter(comunidad_id__in=comunidades_visibles)

        queryset = queryset.annotate(
            estado_orden=Case(
                When(estado='Pendiente', then=Value(0)),
                default=Value(1),
                output_field=CharField()
            )
        ).order_by('estado_orden', '-fecha_creacion')

        estado = self.request.GET.get('estado', 'Pendiente')
        if estado in dict(Peticiones.ESTADO_CHOICES).keys():
            queryset = queryset.filter(estado=estado)

        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id and comunidad_id.isdigit() and int(comunidad_id) in comunidades_visibles:
            queryset = queryset.filter(comunidad_id=comunidad_id)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        comunidades_visibles = ComunidadUsuarioVer.objects.filter(usuario=user).select_related('comunidad')
        context['comunidades'] = [c.comunidad for c in comunidades_visibles]
        context['comunidad_actual'] = self.request.GET.get('comunidad', '')
        context['estados'] = dict(Peticiones.ESTADO_CHOICES).keys()
        context['estado_actual'] = self.request.GET.get('estado', '')

        paginator = Paginator(self.get_queryset(), self.paginate_by)
        page_number = self.request.GET.get('page')
        context['page_obj'] = paginator.get_page(page_number)

        return context

@method_decorator(user_passes_test(acceso_staff_administrador), name='dispatch')
class PeticionesCreateView(CreateView):
    model = Peticiones
    form_class = PeticionesForm
    template_name = 'peticiones/peticiones_form.html'
    success_url = reverse_lazy('peticiones_list')

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
@method_decorator(user_passes_test(acceso_staff_administrador), name='dispatch')
class PeticionesUpdateView(UpdateView):
    model = Peticiones
    form_class = PeticionesForm
    template_name = 'peticiones/peticiones_form.html'
    success_url = reverse_lazy('peticiones_list')

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
@method_decorator(user_passes_test(acceso_staff_administrador), name='dispatch')
class PeticionesDeleteView(DeleteView):
    model = Peticiones
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('peticiones_list')


# Vistas para TipoHistorico
@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class TipoHistoricoListView(ListView):
    model = TipoHistorico
    template_name = 'tipo_historico/tipohistorico_list.html'
    context_object_name = 'tipos_historico'

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class TipoHistoricoCreateView(CreateView):
    model = TipoHistorico
    template_name = 'tipo_historico/tipohistorico_form.html'
    fields = ['tipo']
    success_url = reverse_lazy('tipohistorico_list')

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class TipoHistoricoUpdateView(UpdateView):
    model = TipoHistorico
    template_name = 'tipo_historico/tipohistorico_form.html'
    fields = ['tipo']
    success_url = reverse_lazy('tipohistorico_list')
@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class TipoHistoricoDeleteView(DeleteView):
    model = TipoHistorico
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('tipohistorico_list')

# Vistas para Historico

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class HistoricoListView(ListView):
    model = Historico
    template_name = 'historico/historico_list.html'
    context_object_name = 'historicos'
    paginate_by = 10

    def get_paginate_by(self, queryset):
        per_page = self.request.GET.get('per_page')
        if per_page and per_page.isdigit() and per_page in ['10', '25', '50', '100']:
            return int(per_page)
        return 10
    
    def get_queryset(self):
        queryset = super().get_queryset().order_by('-fecha_hora_evento')
        fecha_inicio = self.request.GET.get('fecha_inicio')
        fecha_fin = self.request.GET.get('fecha_fin')
        comunidad_id = self.request.GET.get('comunidad')
        dispositivo_id = self.request.GET.get('dispositivo')
        puerta_id = self.request.GET.get('puerta')
        tipo_id = self.request.GET.get('tipo')
        tipo_texto = self.request.GET.get('tipo_texto')
        search_query = self.request.GET.get('search', '').strip()

        if fecha_inicio and fecha_fin:
            fecha_inicio = parse_datetime(fecha_inicio)
            fecha_fin = parse_datetime(fecha_fin)
            if fecha_inicio and fecha_fin:
                queryset = queryset.filter(fecha_hora_evento__range=(fecha_inicio, fecha_fin))

        if comunidad_id:
            queryset = queryset.filter(comunidad__id=comunidad_id)

        if dispositivo_id:
            queryset = queryset.filter(dispositivo__id=dispositivo_id)

        if puerta_id:
            queryset = queryset.filter(puerta__id=puerta_id)

        if tipo_texto:
            queryset = queryset.filter(tipo__tipo__icontains=tipo_texto)
        elif tipo_id:
            queryset = queryset.filter(tipo__id=tipo_id)

        if search_query:
            queryset = queryset.filter(
                Q(codigo__icontains=search_query) |
                Q(llave__codigo__icontains=search_query) |
                Q(llave__descripcion__icontains=search_query) |
                Q(dispositivo__dispositivo__icontains=search_query) |
                Q(puerta__puerta__icontains=search_query)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=self.request.user).distinct()
        context['comunidades_usuario'] = comunidades_usuario

        context['dispositivos'] = Dispositivos.objects.all()
        context['puertas'] = Puertas.objects.all()
        context['tipos'] = TipoHistorico.objects.all()
        context['search_query'] = self.request.GET.get('search', '')

        context['options_per_page'] = [10, 25, 50, 100]

        return context
    

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class HistoricoCreateView(CreateView):
    model = Historico
    template_name = 'historico/historico_form.html'
    form_class = HistoricoForm
    success_url = reverse_lazy('historico_list')

    def form_valid(self, form):
        # Establece la fecha y hora de creación si no están presentes
        if not form.instance.fecha_hora_evento:
            form.instance.fecha_hora_evento = timezone.now()
        if not form.instance.fecha_hora_registro:
            form.instance.fecha_hora_registro = timezone.now()
        return super().form_valid(form)

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class HistoricoUpdateView(UpdateView):
    model = Historico
    template_name = 'historico/historico_form.html'
    form_class = HistoricoForm
    success_url = reverse_lazy('historico_list')

    def form_valid(self, form):
        # Opcionalmente, establece `fecha_hora_registro` en el momento de la actualización
        if not form.instance.fecha_hora_registro:
            form.instance.fecha_hora_registro = timezone.now()
        return super().form_valid(form)

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class HistoricoDetailView(DetailView):
    model = Historico
    template_name = 'historico/historico_detail.html'
    context_object_name = 'historico'

@method_decorator(user_passes_test(acceso_staff_administrador, login_url=reverse_lazy('home')), name='dispatch')
class HistoricoDeleteView(DeleteView):
    model = Historico
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('historico_list')
    


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PermisosTiposUsuariosListView(ListView):
    model = PermisosTiposUsuarios
    template_name = 'permisos_tiposusuarios/permisos_list.html'
    context_object_name = 'permisos'

    def get_queryset(self):
        user = self.request.user
        
        # Obtener las comunidades a las que el usuario tiene acceso
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad', flat=True)

        # Obtener el valor de comunidad del request GET
        comunidad_id = self.request.GET.get('comunidad')

        # Filtrar permisos por comunidad
        if comunidad_id:
            permisos = PermisosTiposUsuarios.objects.filter(
                horario__comunidad=comunidad_id
            )
        else:
            permisos = PermisosTiposUsuarios.objects.filter(
                horario__comunidad__in=comunidades_usuario
            )
        return permisos

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Obtener las comunidades a las que el usuario tiene acceso para el filtro
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad', flat=True)
        context['comunidades_usuario'] = Comunidad.objects.filter(pk__in=comunidades_usuario)

        return context

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PermisosTiposUsuariosCreateView(CreateView):
    model = PermisosTiposUsuarios
    form_class = PermisosTiposUsuariosForm
    template_name = 'permisos_tiposusuarios/permisos_form.html'
    success_url = reverse_lazy('permisos_tipousuario_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Obtener las comunidades del usuario
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=self.request.user).values_list('comunidad', flat=True)
        kwargs['comunidades_usuario'] = comunidades_usuario
        return kwargs
    
    def get_success_url(self):
        base_url = reverse('permisos_tipousuario_list')
        comunidad = self.request.GET.get('comunidad')
        return f"{base_url}?comunidad={comunidad}" if comunidad else base_url

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PermisosTiposUsuariosUpdateView(UpdateView):
    model = PermisosTiposUsuarios
    form_class = PermisosTiposUsuariosForm
    template_name = 'permisos_tiposusuarios/permisos_form.html'
    success_url = reverse_lazy('permisos_tipousuario_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Obtener las comunidades del usuario
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=self.request.user).values_list('comunidad', flat=True)
        kwargs['comunidades_usuario'] = comunidades_usuario
        return kwargs

    def get_success_url(self):
        base_url = reverse('permisos_tipousuario_list')
        comunidad = self.request.GET.get('comunidad')
        return f"{base_url}?comunidad={comunidad}" if comunidad else base_url


@method_decorator([
    login_required(login_url=reverse_lazy('home')),
    user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))
], name='dispatch')
class PermisosTiposUsuariosDeleteView(DeleteView):
    model = PermisosTiposUsuarios
    template_name = 'base_confirm_delete.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pasar el ID de la puerta al contexto para el template de confirmación
        puerta_id = self.request.GET.get('puerta')
        if puerta_id:
            context['puerta_id'] = puerta_id
        return context

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad') or self.request.POST.get('comunidad')
        base_url = reverse('permisos_tipousuario_list')
        return f"{base_url}?comunidad={comunidad}" if comunidad else base_url

    def post(self, request, *args, **kwargs):
        comunidad = request.GET.get('comunidad')
        if comunidad and 'comunidad' not in request.POST:
            post_data = request.POST.copy()
            post_data['comunidad'] = comunidad
            request.POST = post_data
        return super().post(request, *args, **kwargs)


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class TipoUsuarioListView(ListView):
    model = TipoUsuario
    template_name = 'tipo_usuario/tipo_usuario_list.html'
    context_object_name = 'tipos_usuarios'
    paginate_by = 10


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades relacionadas con el usuario
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        context['comunidades_usuario'] = comunidades_usuario

        # Permisos de crear/editar/eliminar
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        return context

    def get_queryset(self):
        user = self.request.user
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()

        # Filtrado por comunidad GET o por comunidades relacionadas
        comunidad_id = self.request.GET.get('comunidad')
        qs = super().get_queryset()
        if comunidad_id:
            qs = qs.filter(comunidad_id=comunidad_id)
        elif comunidades_usuario.exists():
            qs = qs.filter(comunidad_id__in=comunidades_usuario)
        else:
            qs = qs.none()

        # Ordenar por comunidad y nombre
        qs = qs.order_by('comunidad_id', 'nombre')

        # ANOTAMOS tres conteos:
        # 1) Cantidad de permisos de puerta (PermisosTiposUsuarios)
        # 2) Cantidad de permisos de instalaciones (PermisosIntalacionesTipoUsuarios)
        # 3) Cantidad de peticiones PENDIENTES (Peticiones.estado='Pendiente')
        qs = qs.annotate(
            cnt_perms_puerta=Count('permisostiposusuarios', distinct=True),
            cnt_perms_inst=Count('permisosintalacionestipousuarios', distinct=True),
            cnt_pets_pendientes=Count('peticiones', filter=Q(peticiones__estado='Pendiente'), distinct=True),
        )

        # Creamos un campo virtual "deps_total" que sume los tres conteos
        # (en plantillas podemos acceder a él mediante: tipo_usuario.deps_total)
        qs = qs.annotate(
            deps_total=F('cnt_perms_puerta') + F('cnt_perms_inst') + F('cnt_pets_pendientes')
        )

        return qs

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class TipoUsuarioCreateView(CreateView):
    model = TipoUsuario
    form_class = TipoUsuarioForm
    template_name = 'tipo_usuario/tipo_usuario_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs
    
    def get_initial(self):
        initial = super().get_initial()
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            initial['comunidad_id'] = comunidad_id  # ← usa el nombre real del campo del formulario
        return initial
    
    def form_valid(self, form):
        response = super().form_valid(form)
        return redirect(self.get_success_url())
    
    def get_success_url(self):
        # Para mantener los filtros al volver a la lista
        from urllib.parse import urlencode

        comunidad = self.request.GET.get('comunidad')
        search = self.request.GET.get('search')
        base_url = reverse('tipo_usuario_list')

        params = {}
        if comunidad:
            params['comunidad'] = comunidad
        if search:
            params['search'] = search

        return f"{base_url}?{urlencode(params)}" if params else base_url
    
@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class TipoUsuarioUpdateView(UpdateView):
    model = TipoUsuario
    form_class = TipoUsuarioForm
    template_name = 'tipo_usuario/tipo_usuario_form.html'
    success_url = reverse_lazy('tipo_usuario_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tipo_usuario = self.object
        context['comunidad_id'] = tipo_usuario.comunidad_id_id  # Añadimos comunidad_id al contexto
        context['tipo_usuario'] = tipo_usuario  # Añadimos tipo_usuario al contexto

        # Obtener la comunidad asociada al tipo de usuario
        comunidad = tipo_usuario.comunidad_id  # Accedemos correctamente a la instancia de Comunidad

        # Obtener permisos relacionados con el tipo de usuario
        permisos_instalaciones = PermisosIntalacionesTipoUsuarios.objects.filter(tipo_usuario=tipo_usuario)
        context['permisos_instalaciones'] = permisos_instalaciones

        # Obtener permisos de puertas y horarios asociados al tipo de usuario
        permisos_puertas = PermisosTiposUsuarios.objects.filter(tipo_usuario=tipo_usuario)
        context['permisos_puertas'] = permisos_puertas

        # Filtrar horarios e instalaciones según la comunidad del tipo de usuario
        context['horarios'] = Horarios.objects.filter(comunidad_id=comunidad, accion__isnull=True)
        context['instalaciones_object'] = Instalaciones.objects.filter(comunidad_id=comunidad)

        # Inicializar formulario vacío para añadir permisos de instalaciones
        context['permiso_form'] = PermisoTipoUsuarioFormSinTipoUsuario(comunidad=comunidad)

        # Inicializar formulario para añadir permisos de puertas y horarios
        if 'permiso_puerta_form' not in context:
            context['permiso_puerta_form'] = PermisosTiposUsuariosFormNoTipoUsuario(comunidad=comunidad)

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()  # La instancia de TipoUsuario que se está editando
        tipo_usuario = self.object
        comunidad = tipo_usuario.comunidad_id  # Accedemos correctamente a la instancia de Comunidad

        # Obtener el bloque desde donde se envió el formulario
        from_block = request.POST.get('from_block', '')

        if 'add_permiso_instalacion' in request.POST:
            form = PermisoTipoUsuarioFormSinTipoUsuario(request.POST)
            if form.is_valid():
                instalacion = form.cleaned_data['instalaciones']
                horario = form.cleaned_data['horario']
                tipo_usuario = self.object

                # Verificar si el permiso ya existe
                if PermisosIntalacionesTipoUsuarios.objects.filter(instalaciones=instalacion, horario=horario, tipo_usuario=tipo_usuario).exists():
                    messages.error(request, "Esta combinación de Instalación, Horario y Tipo de Usuario ya existe.")
                    if from_block:
                        return redirect(f"{reverse('tipo_usuario_update', kwargs={'pk': tipo_usuario.pk})}#{from_block}")
                    return redirect('tipo_usuario_update', pk=tipo_usuario.pk)
                else:
                    permiso = form.save(commit=False)
                    permiso.tipo_usuario = tipo_usuario
                    permiso.save()
            else:
                messages.error(request, "Error al añadir el permiso.")
                print(form.errors)
            
            if from_block:
                return redirect(f"{reverse('tipo_usuario_update', kwargs={'pk': tipo_usuario.pk})}#{from_block}")
            return redirect('tipo_usuario_update', pk=tipo_usuario.pk)

        if 'delete_permiso' in request.POST:
            permiso_id = request.POST.get('permiso_id')
            if permiso_id:
                permiso = get_object_or_404(PermisosIntalacionesTipoUsuarios, id=permiso_id)
                permiso.delete()
            
            if from_block:
                return redirect(f"{reverse('tipo_usuario_update', kwargs={'pk': tipo_usuario.pk})}#{from_block}")
            return redirect('tipo_usuario_update', pk=tipo_usuario.pk)

        if 'add_permiso_puerta' in request.POST:
            form = PermisosTiposUsuariosFormNoTipoUsuario(request.POST, comunidad=comunidad)
            if form.is_valid():
                permiso = form.save(commit=False)
                permiso.tipo_usuario = tipo_usuario
                permiso.save()
            else:
                messages.error(request, "Error al añadir el permiso de puerta.")
                print(form.errors)
            
            if from_block:
                return redirect(f"{reverse('tipo_usuario_update', kwargs={'pk': tipo_usuario.pk})}#{from_block}")
            return redirect('tipo_usuario_update', pk=tipo_usuario.pk)

        if 'delete_permiso_puerta' in request.POST:
            permiso_id = request.POST.get('permiso_puerta_id')
            if permiso_id:
                permiso = get_object_or_404(PermisosTiposUsuarios, id=permiso_id)
                permiso.delete()
            
            if from_block:
                return redirect(f"{reverse('tipo_usuario_update', kwargs={'pk': tipo_usuario.pk})}#{from_block}")
            return redirect('tipo_usuario_update', pk=tipo_usuario.pk)

        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        else:
            return self.form_invalid(form)

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('tipo_usuario_list')}?comunidad={comunidad}"
        return reverse_lazy('tipo_usuario_list')


                

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class TipoUsuarioDeleteView(ComunidadFiltroMixin, DeleteView):
    model = TipoUsuario
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('tipo_usuario_list')

    def post(self, request, *args, **kwargs):
        self.object = get_object_or_404(TipoUsuario, pk=kwargs['pk'])  # Necesario para get_success_url()

        self.object.delete()

        # Redirigir a update si viene del referer
        referer = request.META.get('HTTP_REFERER', '')
        if 'update' in referer:
            return redirect(referer)

        return redirect(self.get_success_url())  # Mantenemos comunidad y filtros
        
@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class InstalacionesListView(SearchMixin, ListView):
    model = Instalaciones
    template_name = 'instalaciones/instalaciones_list.html'
    context_object_name = 'instalaciones'
    paginate_by = 10
    search_fields = ['nombre', 'comunidad__comunidad']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades relacionadas con el usuario
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        context['comunidades_usuario'] = comunidades_usuario

        # Agregar permisos al contexto
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        return context

    def get_queryset(self):
        # 1) Empieza con el queryset ya filtrado por SearchMixin
        qs = super().get_queryset()

        # 2) Limítalo a las comunidades del usuario
        user = self.request.user
        comunidades_usuario = Comunidad.objects.filter(
            comunidadusuariover__usuario=user
        ).distinct()
        qs = qs.filter(comunidad__in=comunidades_usuario)

        # 3) Excluir borrados pendientes
        qs = qs.exclude(accion="Pendiente borrado")

        # 4) Si el usuario escogió filtrar por comunidad en el select
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            qs = qs.filter(comunidad_id=comunidad_id)

        # 5) Finalmente ordena
        return qs.order_by('comunidad__comunidad', 'nombre')




@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class InstalacionesCreateView(CreateView):
    model = Instalaciones
    form_class = InstalacionesForm
    template_name = 'instalaciones/instalaciones_form.html'
    success_url = reverse_lazy('instalaciones_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs
    
    def get_initial(self):
        initial = super().get_initial()
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            initial['comunidad'] = comunidad  # El campo debe llamarse igual que en el form/modelo
        return initial
    
    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except IntegrityError as e:
            messages.error(self.request, "Ya existe una instalación con ese nombre en esta comunidad.")
            return self.form_invalid(form)

    def get_success_url(self):
        base_url = reverse('instalaciones_list')
        comunidad = self.request.GET.get('comunidad')
        return f"{base_url}?comunidad={comunidad}" if comunidad else base_url

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class InstalacionesUpdateView(UpdateView):
    model = Instalaciones
    form_class = InstalacionesForm
    template_name = 'instalaciones/instalaciones_form.html'
    success_url = reverse_lazy('instalaciones_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs
    
    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except IntegrityError as e:
            messages.error(self.request, "Ya existe una instalación con ese nombre en esta comunidad.")
            return self.form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        instalacion = self.object

        context['instalacion'] = self.object  # Añadir la instancia de la instalación al contexto

        permisos_llaves = PermisosIntalacionesLlaves.objects.filter(instalaciones=instalacion)
        permisos_tipo_usuarios = PermisosIntalacionesTipoUsuarios.objects.filter(instalaciones=instalacion)

        context['permisos_llaves'] = permisos_llaves
        context['permisos_tipo_usuarios'] = permisos_tipo_usuarios

        comunidad = instalacion.comunidad
        context['horarios'] = Horarios.objects.filter(comunidad=comunidad, accion__isnull=True, instalaciones__isnull=True)
        context['tipos_usuario'] = TipoUsuario.objects.filter(comunidad_id=comunidad)

        # Obtener todas las puertas de la comunidad que no estén asociadas a ninguna instalación
        puertas_disponibles = Puertas.objects.filter(instalaciones__isnull=True,  dispositivo__comunidad=comunidad)
        context['puertas_disponibles'] = puertas_disponibles

        # Obtener las puertas asociadas a la instalación actual
        puertas_asociadas = Puertas.objects.filter(instalaciones=instalacion)
        context['puertas_asociadas'] = puertas_asociadas

        # Obtener puertas que ya tienen permisos de tipo usuario
        puertas_con_permisos_tipo_usuario = PermisosTiposUsuarios.objects.values_list('puerta_id', flat=True).distinct()
        context['puertas_con_permisos_tipo_usuario'] = list(puertas_con_permisos_tipo_usuario)

        # Obtener las peticiones asociadas a los permisos de tipo de usuario
        peticiones = Peticiones.objects.filter(
            instalaciones=instalacion,
            tipo_usuario__in=permisos_tipo_usuarios.values_list('tipo_usuario', flat=True),
            horario__in=permisos_tipo_usuarios.values_list('horario', flat=True)
        )

        # Crear un diccionario para mapear permiso_id a estado de petición
        estado_permisos = {}
        for permiso in permisos_tipo_usuarios:
            peticion = peticiones.filter(
                instalaciones=permiso.instalaciones,
                horario=permiso.horario,
                tipo_usuario=permiso.tipo_usuario
            ).order_by('-fecha_creacion').first()
            if peticion:
                estado_permisos[permiso.id] = peticion.estado
            else:
                estado_permisos[permiso.id] = 'No existe'

        context['estado_permisos'] = estado_permisos

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()  # La instancia de Instalaciones que se está editando
        instalacion = self.object  # La instalación que está siendo editada

        # Procesar el formulario de permisos de tipo de usuario
        if 'add_permiso_tipo_usuario' in request.POST:
            form = PermisoTipoUsuarioForm(request.POST)
            if form.is_valid():
                horario = form.cleaned_data['horario']
                tipo_usuario = form.cleaned_data['tipo_usuario']

                # ✅ Verifica si ya existe esta combinación
                ya_existe = PermisosIntalacionesTipoUsuarios.objects.filter(
                    instalaciones=instalacion,
                    horario=horario,
                    tipo_usuario=tipo_usuario
                ).exists()

                if ya_existe:
                    messages.warning(request, "Este permiso ya existe para esta instalación, tipo de usuario y horario.")
                else:
                    PermisosIntalacionesTipoUsuarios.objects.create(
                        instalaciones=instalacion,
                        horario=horario,
                        tipo_usuario=tipo_usuario
                    )

                return redirect('instalaciones_update', pk=instalacion.pk)
            else:
                print("Errores en el formulario de tipo usuario:", form.errors)

        # Procesar la adición de una puerta a la instalación
        if 'add_puerta' in request.POST:
            puerta_id = request.POST.get('puerta')
            if puerta_id:
                puerta = get_object_or_404(Puertas, id=puerta_id)
                puerta.instalaciones = instalacion
                puerta.save()

                # Obtener la comunidad a través del dispositivo de la puerta
                comunidad = puerta.dispositivo.comunidad if puerta.dispositivo else None

                # Crear la petición
                descripcion = f"Se ha añadido la puerta '{puerta.puerta}' a la instalación '{instalacion.nombre}'."
                Peticiones.objects.create(
                    descripcion=descripcion,
                    estado='Pendiente',
                    instalaciones=instalacion,
                    puerta=puerta,
                    comunidad=comunidad,  # ← Añadido
                    fecha_creacion=timezone.now()
                )
            return redirect('instalaciones_update', pk=instalacion.pk)
        
        # Procesar la eliminación de una puerta de la instalación
        if 'delete_puerta' in request.POST:
            puerta_id = request.POST.get('delete_puerta_id')
            if puerta_id:
                puerta = get_object_or_404(Puertas, id=puerta_id)
                puerta.instalaciones = None  # Quitar la puerta de la instalación
                puerta.save()

                comunidad = puerta.dispositivo.comunidad if puerta.dispositivo else None

                # Crear la petición
                descripcion = f"Se ha eliminado la puerta '{puerta.puerta}' de la instalación '{instalacion.nombre}'."
                Peticiones.objects.create(
                    descripcion=descripcion,
                    estado='Pendiente',
                    instalaciones=instalacion,
                    puerta=puerta,
                    comunidad=comunidad, 
                    fecha_creacion=timezone.now()
                )

            return redirect('instalaciones_update', pk=instalacion.pk)

        
        # Procesar el borrado de permisos de tipo de usuario
        if 'delete_permiso' in request.POST:
            permiso_id = request.POST.get('permiso_id')
            if permiso_id:
                permiso = get_object_or_404(PermisosIntalacionesTipoUsuarios, id=permiso_id)
                permiso.delete()
                return redirect('instalaciones_update', pk=instalacion.pk)

        # Procesar el borrado de permisos de llaves
        if 'delete_permiso_llave' in request.POST:
            permiso_id = request.POST.get('permiso_llave_id')
            if permiso_id:
                permiso_llave = get_object_or_404(PermisosIntalacionesLlaves, id=permiso_id)
                permiso_llave.delete()
                return redirect('instalaciones_update', pk=instalacion.pk)
        
        # Retorno predeterminado si no se realizó ninguna acción específica
        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('instalaciones_list')}?comunidad={comunidad}"
        return reverse_lazy('instalaciones_list')
        
@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class InstalacionesDeleteView(DeleteView):
    model = Instalaciones
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('instalaciones_list')

    def post(self, request, *args, **kwargs):
        # Obtener la instalación a eliminar
        instalacion = self.get_object()

        # Marcar como "Pendiente borrado" en lugar de eliminar
        instalacion.accion = 'Pendiente borrado'  # Actualizamos el estado
        instalacion.save()

        # Crear una petición relacionada con la instalación
        descripcion = f"La instalacion '{instalacion.nombre}' ha sido marcada como 'Pendiente borrado'."
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            instalaciones=instalacion,  # Relacionamos la petición con la instalación
            comunidad=instalacion.comunidad,  # ← Añadimos la comunidad
            fecha_creacion=timezone.now()
        )

        # Redirigir al listado de instalaciones
        return redirect(self.get_success_url())

    def get_success_url(self):
        base_url = reverse('instalaciones_list')
        comunidad = self.request.GET.get('comunidad') or self.request.POST.get('comunidad')
        return f"{base_url}?comunidad={comunidad}" if comunidad else base_url

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoCantidadListView(ListView):
    model = BonoCantidad
    template_name = 'bono/bono_list.html'
    paginate_by = 10
    context_object_name = 'bonos'

    def get_queryset(self):
        # Obtén el usuario actual
        usuario = self.request.user

        # Obtén las comunidades a las que pertenece el usuario
        comunidades_usuario_ids = ComunidadUsuarioVer.objects.filter(usuario=usuario).values_list('comunidad_id', flat=True)

        # Filtra las instalaciones basadas en las comunidades del usuario
        instalaciones_ids = Instalaciones.objects.filter(comunidad__in=comunidades_usuario_ids).values_list('id', flat=True)

        # Obtén el queryset de bonos
        queryset = BonoCantidad.objects.filter(instalacion__in=instalaciones_ids)

        # Filtrar por instalación si se ha seleccionado en la consulta
        instalacion_id = self.request.GET.get('instalacion')
        if instalacion_id:
            queryset = queryset.filter(instalacion_id=instalacion_id)

        # Filtrar por comunidad si se ha seleccionado en la consulta
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            queryset = queryset.filter(instalacion__comunidad_id=comunidad_id)

        # Filtrar por búsqueda si se ha ingresado
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.annotate(
            full_name=Concat('user__first_name', Value(' '), 'user__last_name')
            ).filter(
                Q(estado__icontains=search) |
                Q(instalacion_id__nombre__icontains=search) |
                Q(cantidad_pedida__icontains=search) |
                Q(cantidad_gastada__icontains=search) |
                Q(fecha_caducidad__icontains=search) |
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(full_name__icontains=search)

            )

        # Ordenar primero por estado y luego por fecha_inicio (descendente)
        queryset = queryset.annotate(
            estado_order=Case(
                When(estado='Activo', then=Value(1)),
                When(estado='Pedido', then=Value(2)),
                When(estado='Gastado', then=Value(3)),
                default=Value(4),
                output_field=IntegerField()
            )
        ).order_by('estado_order', '-fecha_caducidad')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtén el usuario actual
        usuario = self.request.user

        # Obtén las comunidades a las que pertenece el usuario
        comunidades_usuario_qs = Comunidad.objects.filter(comunidadusuariover__usuario=usuario).distinct()
        context['comunidades_usuario'] = comunidades_usuario_qs

        # Obtener valores actuales de los filtros
        comunidad_id = self.request.GET.get('comunidad')
        instalacion_id = self.request.GET.get('instalacion')

        context['comunidad_seleccionada'] = int(comunidad_id) if comunidad_id else None
        context['instalacion_seleccionada'] = int(instalacion_id) if instalacion_id else None

        # Filtrar instalaciones según la comunidad seleccionada (si la hay)
        if comunidad_id:
            context['instalaciones'] = Instalaciones.objects.filter(comunidad_id=comunidad_id)
        else:
            context['instalaciones'] = Instalaciones.objects.filter(comunidad__in=comunidades_usuario_qs)
        
        return context

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoCantidadCreateView(CreateView):
    model = BonoCantidad
    form_class = BonoCantidadForm
    template_name = 'bono/bono_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['usuario'] = self.request.user

        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            kwargs['comunidad_id'] = comunidad_id  # <-- se usará en el formulario
        return kwargs
    
    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('bono_list')}?comunidad={comunidad}"
        return reverse_lazy('bono_list')
    
    def form_valid(self, form):
        # Primero validamos el formulario de BonoFecha
        response = super().form_valid(form)

        # Crear una nueva petición después de que el BonoFecha se haya guardado
        Peticiones.objects.create(
            descripcion=f"Creacion de Bono Cantidad para la instalacion {self.object.instalacion.nombre}, para el usuario {self.object.user.username} en el horario {self.object.horario.nombre} ",
            estado='Pendiente',  # Puede que esto sea dinámico dependiendo del flujo
            instalaciones=self.object.instalacion,
            user=self.object.user,
            horario=self.object.horario,
            comunidad=self.object.instalacion.comunidad  # ← Añadimos la comunidad

        )

        return response

    def get_initial(self):
        initial = super().get_initial()
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            initial['comunidad'] = comunidad_id
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=self.request.user).values_list('comunidad', flat=True)
        context['comunidades_usuario'] = Comunidad.objects.filter(id__in=comunidades_usuario)
        return context

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoCantidadUpdateView(UpdateView):
    model = BonoCantidad
    form_class = BonoCantidadForm
    template_name = 'bono/bono_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['usuario'] = self.request.user
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            kwargs['comunidad_id'] = comunidad_id
        return kwargs
    
    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('bono_list')}?comunidad={comunidad}"
        return reverse_lazy('bono_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=self.request.user).values_list('comunidad', flat=True)
        context['comunidades_usuario'] = Comunidad.objects.filter(id__in=comunidades_usuario)
        return context

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoCantidadDeleteView(DeleteView):
    model = BonoCantidad
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('bono_list')

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('bono_list')}?comunidad={comunidad}"
        return reverse_lazy('bono_list')

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoFechaListView(ListView):
    model = BonoFecha
    template_name = 'bonofecha/bonofecha_list.html'
    context_object_name = 'bonos'
    paginate_by = 10

    def get_queryset(self):
        usuario = self.request.user
        comunidades_usuario_ids = ComunidadUsuarioVer.objects.filter(usuario=usuario).values_list('comunidad_id', flat=True)
        instalaciones_ids = Instalaciones.objects.filter(comunidad__in=comunidades_usuario_ids).values_list('id', flat=True)
        queryset = BonoFecha.objects.filter(instalacion__in=instalaciones_ids)

        instalacion_id = self.request.GET.get('instalacion')
        if instalacion_id:
            queryset = queryset.filter(instalacion_id=instalacion_id)

        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            queryset = queryset.filter(instalacion__comunidad_id=comunidad_id)

        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.annotate(
            full_name=Concat('user__first_name', Value(' '), 'user__last_name')
            ).filter(
                Q(estado__icontains=search) |
                Q(instalacion_id__nombre__icontains=search) |
                Q(fecha_inicio__icontains=search) |
                Q(dias__icontains=search) |
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(full_name__icontains=search)
            )

        # Ordenar primero por estado y luego por fecha_inicio (descendente)
        queryset = queryset.annotate(
            estado_order=Case(
                When(estado='Activo', then=Value(1)),
                When(estado='Pedido', then=Value(2)),
                When(estado='Gastado', then=Value(3)),
                default=Value(4),
                output_field=IntegerField()
            )
        ).order_by('estado_order', '-fecha_inicio')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtén el usuario actual
        usuario = self.request.user

        # Obtén las comunidades a las que pertenece el usuario
        comunidades_usuario_qs = Comunidad.objects.filter(comunidadusuariover__usuario=usuario).distinct()
        context['comunidades_usuario'] = comunidades_usuario_qs

        # Obtener valores actuales de los filtros
        comunidad_id = self.request.GET.get('comunidad')
        instalacion_id = self.request.GET.get('instalacion')

        context['comunidad_seleccionada'] = int(comunidad_id) if comunidad_id else None
        context['instalacion_seleccionada'] = int(instalacion_id) if instalacion_id else None

        # Filtrar instalaciones según la comunidad seleccionada (si la hay)
        if comunidad_id:
            context['instalaciones'] = Instalaciones.objects.filter(comunidad_id=comunidad_id)
        else:
            context['instalaciones'] = Instalaciones.objects.filter(comunidad__in=comunidades_usuario_qs)
        
        return context
    

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoFechaCreateView(CreateView):
    model = BonoFecha
    form_class = BonoFechaForm
    template_name = 'bonofecha/bonofecha_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['usuario'] = self.request.user
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            kwargs['comunidad_id'] = comunidad_id
        return kwargs

    def form_valid(self, form):
        # Guardamos el bono primero
        response = super().form_valid(form)

        hoy = timezone.now().date()
        if self.object.fecha_inicio == hoy:
            Peticiones.objects.create(
                descripcion=f"Creacion de Bono Fecha para la instalacion {self.object.instalacion.nombre}, "
                            f"para el usuario {self.object.user.username} y en el horario {self.object.horario.nombre}",
                estado='Pendiente',
                instalaciones=self.object.instalacion,
                user=self.object.user,
                horario=self.object.horario,
                comunidad=self.object.instalacion.comunidad
            )

        return response

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('bono_fecha_list')}?comunidad={comunidad}"
        return reverse_lazy('bono_fecha_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=self.request.user).values_list('comunidad', flat=True)
        context['comunidades_usuario'] = Comunidad.objects.filter(id__in=comunidades_usuario)
        
        comunidad_actual = self.request.GET.get('comunidad')
        if comunidad_actual:
            context['comunidad_actual'] = comunidad_actual
        return context
    
    def get_initial(self):
        initial = super().get_initial()
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            initial['comunidad'] = comunidad_id
        return initial
    
@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoFechaUpdateView(UpdateView):
    model = BonoFecha
    form_class = BonoFechaForm
    template_name = 'bonofecha/bonofecha_update.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['usuario'] = self.request.user  # Pasa el usuario actual al formulario
        return kwargs


    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('bono_fecha_list')}?comunidad={comunidad}"
        return reverse_lazy('bono_fecha_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        comunidades_usuario = ComunidadUsuarioVer.objects.filter(usuario=self.request.user).values_list('comunidad', flat=True)
        context['comunidades_usuario'] = Comunidad.objects.filter(id__in=comunidades_usuario)
        return context
    
    

@method_decorator(user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home')), name='dispatch')
class BonoFechaDeleteView(DeleteView):
    model = BonoFecha
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('bono_fecha_list')

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('bono_list')}?comunidad={comunidad}"
        return reverse_lazy('bono_list')

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class PermisosIntalacionesLlavesListView(ListView):
    model = PermisosIntalacionesLlaves
    template_name = 'permisos_intalaciones_llaves/permisos_intalaciones_llaves_list.html'
    context_object_name = 'permisos_llaves'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        nivel_actual = getattr(user.userprofile, 'nivel_usuario', None)

        # 1) Determinar comunidades del usuario
        com_ids = ComunidadUsuarioVer.objects.filter(usuario=user) \
                                            .values_list('comunidad_id', flat=True)

        # 2) Base: permisos en sus comunidades
        qs = PermisosIntalacionesLlaves.objects.filter(
            instalaciones__comunidad_id__in=com_ids
        ).distinct()

        # 3) Filtrar por jerarquía: sólo llaves cuyo propietario está en niveles permitidos
        if not (user.is_superuser or nivel_actual == 'Administrador'):
            permitidos = get_permitted_user_types(nivel_actual)
            if permitidos:
                qs = qs.filter(
                    llaves__usuario__userprofile__nivel_usuario__in=permitidos
                )
            else:
                return qs.none()

        # 4) Filtrar GET
        comunidad_sel = self.request.GET.get('comunidad')
        if comunidad_sel:
            qs = qs.filter(instalaciones__comunidad_id=comunidad_sel).distinct()

        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(
                Q(instalaciones__nombre__icontains=search) |
                Q(horario__nombre__icontains=search)      |
                Q(llaves__llave__icontains=search)
            ).distinct()

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades para el filtro
        com_ids = ComunidadUsuarioVer.objects.filter(usuario=user) \
                                            .values_list('comunidad_id', flat=True)
        context['comunidades_usuario'] = Comunidad.objects.filter(pk__in=com_ids)
        context['comunidad_seleccionada'] = self.request.GET.get('comunidad', '')
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']

        return context


@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class PermisosIntalacionesLlavesCreateView(CreateView):
    model = PermisosIntalacionesLlaves
    form_class = PermisosIntalacionesLlavesForm
    template_name = 'permisos_intalaciones_llaves/permisos_intalaciones_llaves_form.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['comunidades_disponibles'] = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        context['comunidad_actual'] = self.request.GET.get('comunidad') 
        return context

    def get_success_url(self):
        base_url = reverse_lazy('permisos_llaves_list')
        params = self.request.GET.urlencode()
        return f"{base_url}?{params}" if params else base_url

    def get_initial(self):
        initial = super().get_initial()
        if 'comunidad' in self.request.GET:
            initial['comunidad'] = self.request.GET['comunidad']
        return initial

        
@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class PermisosIntalacionesLlavesUpdateView(UpdateView):
    model = PermisosIntalacionesLlaves
    form_class = PermisosIntalacionesLlavesForm
    template_name = 'permisos_intalaciones_llaves/permisos_intalaciones_llaves_form.html'
    success_url = reverse_lazy('permisos_llaves_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['comunidades_disponibles'] = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        return context

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class PermisosIntalacionesLlavesDeleteView(DeleteView):
    model = PermisosIntalacionesLlaves
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('permisos_llaves_list')

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class PermisosIntalacionesTipoUsuariosListView(ListView):
    model = PermisosIntalacionesTipoUsuarios
    template_name = 'permisos_intalaciones_tipousuarios/permisos_intalaciones_tipousuarios_list.html'
    context_object_name = 'permisos_tipo_usuarios'

    def get_queryset(self):
        user = self.request.user

        # Obtener las comunidades a las que pertenece el usuario logueado
        comunidades_usuario_ids = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad_id', flat=True)
        
        # Obtener comunidad seleccionada desde GET
        comunidad_seleccionada = self.request.GET.get('comunidad')
        
        # Obtener la búsqueda desde GET
        search_query = self.request.GET.get('search')

        queryset = PermisosIntalacionesTipoUsuarios.objects.filter(
            instalaciones__comunidad_id__in=comunidades_usuario_ids
        ).distinct()

        if comunidad_seleccionada:
            queryset = queryset.filter(
                instalaciones__comunidad_id=comunidad_seleccionada
            ).distinct()
        
        if search_query:
            queryset = queryset.filter(
                Q(instalaciones__nombre__icontains=search_query) |
                Q(horario__nombre__icontains=search_query) |
                Q(tipo_usuario__nombre__icontains=search_query)
            ).distinct()

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener comunidades a las que pertenece el usuario
        user = self.request.user
        comunidades_usuario_ids = ComunidadUsuarioVer.objects.filter(usuario=user).values_list('comunidad_id', flat=True).distinct()
        comunidades_usuario = Comunidad.objects.filter(pk__in=comunidades_usuario_ids)
        
        context['comunidades_usuario'] = comunidades_usuario
        return context



@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PermisosIntalacionesTipoUsuariosCreateView(CreateView):
    model = PermisosIntalacionesTipoUsuarios
    form_class = PermisosIntalacionesTipoUsuariosForm
    template_name = 'permisos_intalaciones_tipousuarios/permisos_intalaciones_tipousuarios_form.html'
    success_url = reverse_lazy('permisos_tipo_usuarios_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['comunidades_disponibles'] = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        return context
    
    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except IntegrityError:
            form.add_error(None, 'Ya existe un permiso con esta combinación de instalación, tipo de usuario y horario.')
            return self.form_invalid(form)

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PermisosIntalacionesTipoUsuariosUpdateView(UpdateView):
    model = PermisosIntalacionesTipoUsuarios
    form_class = PermisosIntalacionesTipoUsuariosForm
    template_name = 'permisos_intalaciones_tipousuarios/permisos_intalaciones_tipousuarios_form.html'
    success_url = reverse_lazy('permisos_tipo_usuarios_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['comunidades_disponibles'] = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        return context
    
    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except IntegrityError:
            form.add_error(None, 'Ya existe un permiso con esta combinación de instalación, tipo de usuario y horario.')
            return self.form_invalid(form)


@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class PermisosIntalacionesTipoUsuariosDeleteView(DeleteView):
    model = PermisosIntalacionesTipoUsuarios
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('permisos_tipo_usuarios_list')

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class VacacionesListView(ListView):
    model = Vacaciones
    template_name = 'vacaciones/vacaciones_list.html'
    context_object_name = 'vacaciones'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades relacionadas con el usuario
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        context['comunidades_usuario'] = comunidades_usuario

        # Agregar permisos al contexto
        context['can_create_delete_update'] = user.is_superuser or user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado']
        context['can_edit_only'] = user.userprofile.nivel_usuario in ['Gestor']

        return context
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Obtener comunidades a las que pertenece el usuario
        comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()

        # Filtrar las vacaciones por las comunidades del usuario
        queryset = queryset.filter(comunidad__in=comunidades_usuario)

        # Filtrar por comunidad si se ha seleccionado en el GET
        comunidad_id = self.request.GET.get('comunidad')
        if comunidad_id:
            queryset = queryset.filter(comunidad_id=comunidad_id)

        # Excluir los registros con accion = "Pendiente borrado"
        queryset = queryset.exclude(accion="Pendiente borrado")

        return queryset

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class VacacionesCreateView(CreateView):
    model = Vacaciones
    form_class = VacacionesForm
    template_name = 'vacaciones/vacaciones_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas

        comunidad_actual = self.request.GET.get('comunidad')
        if comunidad_actual:
            kwargs['initial'] = {'comunidad': comunidad_actual}
        return kwargs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comunidad_actual'] = self.request.GET.get('comunidad', '')
        return context

    def get_success_url(self):
        base_url = reverse('vacaciones_list')
        comunidad = self.request.GET.get('comunidad')
        return f"{base_url}?comunidad={comunidad}" if comunidad else base_url

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class VacacionesUpdateView(UpdateView):
    model = Vacaciones
    form_class = VacacionesForm
    template_name = 'vacaciones/vacaciones_form.html'
    success_url = reverse_lazy('vacaciones_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        # Filtrar comunidades relacionadas con el usuario
        comunidades_permitidas = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()
        kwargs['comunidades_permitidas'] = comunidades_permitidas
        return kwargs
    
    def form_valid(self, form):
        # Primero actualizamos la vacacion
        response = super().form_valid(form)

        # Crear la petición asociada al vacaciones actualizado
        Peticiones.objects.create(
            descripcion=f"Edicion de Vacacion: {self.object.nombre}",
            estado='Pendiente',
            vacaciones=self.object,
            comunidad=self.object.comunidad 

        )
        return response

    def get_success_url(self):
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            return f"{reverse_lazy('vacaciones_list')}?comunidad={comunidad}"
        return reverse_lazy('vacaciones_list')

@method_decorator([login_required(login_url=reverse_lazy('home')), user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))], name='dispatch')
class VacacionesDeleteView(DeleteView):
    model = Vacaciones
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('vacaciones_list')

    def post(self, request, *args, **kwargs):
        # Obtener el objeto Horarios
        vacacion = self.get_object()

        # Marcar el objeto como "Pendiente borrado" en lugar de eliminarlo
        vacacion.accion = 'Pendiente borrado'
        vacacion.save()

        # Crear la petición para notificar que el horario fue marcado como "Pendiente borrado"
        descripcion = f"La vacacion '{vacacion.nombre}' ha sido marcado como 'Pendiente borrado'."
        Peticiones.objects.create(
            descripcion=descripcion,
            estado='Pendiente',
            vacaciones=vacacion,
            comunidad=vacacion.comunidad,
            fecha_creacion=timezone.now(),
        )
        return redirect(self.success_url)

    def get_success_url(self):
        base_url = reverse('vacaciones_list')
        comunidad = self.request.GET.get('comunidad')
        return f"{base_url}?comunidad={comunidad}" if comunidad else base_url

    
@login_required(login_url=reverse_lazy('home'))
@user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))
def lista_instalaciones_reservas_backend(request):
    comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=request.user).distinct()

    instalaciones = Instalaciones.objects.filter(
        comunidad__in=comunidades_usuario
    ).filter(
        Q(es_reservable_sin_bonos=True) | Q(es_reservable_con_bonos=True)
    ).select_related('comunidad')

    hoy = timezone.now().date()
    reservas = Evento.objects.filter(
        usuario=request.user,
        fecha_inicio__date__gte=hoy
    ).order_by('fecha_inicio')

    return render(request, 'calendario/lista_instalaciones.html', {
        'comunidades': comunidades_usuario,
        'instalaciones': instalaciones,
        'reservas': reservas
    })


def to_str(t):
    return t.strftime('%H:%M') if t else None

@user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))
def calendario_instalacion_backend(request, instalacion_id):
    instalacion = get_object_or_404(Instalaciones, id=instalacion_id)

    horarios = {
        'lunes': [
            to_str(instalacion.lunes_desde_1), to_str(instalacion.lunes_hasta_1),
            to_str(instalacion.lunes_desde_2), to_str(instalacion.lunes_hasta_2),
        ],
        'martes': [
            to_str(instalacion.martes_desde_1), to_str(instalacion.martes_hasta_1),
            to_str(instalacion.martes_desde_2), to_str(instalacion.martes_hasta_2),
        ],
        'miercoles': [
            to_str(instalacion.miercoles_desde_1), to_str(instalacion.miercoles_hasta_1),
            to_str(instalacion.miercoles_desde_2), to_str(instalacion.miercoles_hasta_2),
        ],
        'jueves': [
            to_str(instalacion.jueves_desde_1), to_str(instalacion.jueves_hasta_1),
            to_str(instalacion.jueves_desde_2), to_str(instalacion.jueves_hasta_2),
        ],
        'viernes': [
            to_str(instalacion.viernes_desde_1), to_str(instalacion.viernes_hasta_1),
            to_str(instalacion.viernes_desde_2), to_str(instalacion.viernes_hasta_2),
        ],
        'sabado': [
            to_str(instalacion.sabado_desde_1), to_str(instalacion.sabado_hasta_1),
            to_str(instalacion.sabado_desde_2), to_str(instalacion.sabado_hasta_2),
        ],
        'domingo': [
            to_str(instalacion.domingo_desde_1), to_str(instalacion.domingo_hasta_1),
            to_str(instalacion.domingo_desde_2), to_str(instalacion.domingo_hasta_2),
        ],
    }

    if request.user.is_superuser or is_admin_or_avanzado(request.user):
        usuarios = User.objects.filter(
            comunidadusuariover__comunidad=instalacion.comunidad
        ).distinct()
    else:
        usuarios = []

    return render(request, 'calendario/calendario.html', {
        'instalacion': instalacion,
        'usuarios': usuarios,
        'user_es_admin': request.user.is_superuser or is_admin_or_avanzado(request.user),
        'horarios': horarios
    })
    
@login_required(login_url=reverse_lazy('home'))
@user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))
@require_POST
def crear_evento(request):
    data = json.loads(request.body)
    titulo = data.get('title')
    fecha_inicio = parse_datetime(data.get('start'))
    fecha_fin = parse_datetime(data.get('end'))
    instalacion_id = data.get('instalacion_id')
    usuario_id = data.get('usuario_id')

    instalacion = get_object_or_404(Instalaciones, id=instalacion_id)
    usuario = get_object_or_404(User, id=usuario_id)

    if timezone.is_aware(fecha_inicio):
        fecha_inicio = timezone.make_naive(fecha_inicio)
    if timezone.is_aware(fecha_fin):
        fecha_fin = timezone.make_naive(fecha_fin)

    # Validar que el usuario no tenga reservas solapadas en otras instalaciones
    reservas_solapadas = Evento.objects.filter(
        usuario=usuario,
        fecha_inicio__lt=fecha_fin,
        fecha_fin__gt=fecha_inicio
    ).exclude(instalaciones=instalacion)

    if reservas_solapadas.exists():
        conflictos = '\n'.join(
            f"{r.instalaciones.nombre}: {r.fecha_inicio.strftime('%H:%M')} - {r.fecha_fin.strftime('%H:%M')}"
            for r in reservas_solapadas
        )
        return JsonResponse({
            'success': False,
            'message': f'Ya existe una reserva del usuario en otras instalaciones en ese horario:\n{conflictos}'
        }, status=400)

    # Validar máximo de reservas por día
    max_por_dia = instalacion.max_dias_reserva_usuario
    if max_por_dia:
        inicio_dia = fecha_inicio.replace(hour=0, minute=0, second=0, microsecond=0)
        fin_dia = fecha_inicio.replace(hour=23, minute=59, second=59, microsecond=999999)

        reservas_dia = Evento.objects.filter(
            usuario=usuario,
            instalaciones=instalacion,
            fecha_inicio__range=(inicio_dia, fin_dia)
        )
        if reservas_dia.count() >= max_por_dia:
            horas = ', '.join(r.fecha_inicio.strftime('%H:%M') for r in reservas_dia)
            return JsonResponse({
                'success': False,
                'message': f'El usuario ya tiene {max_por_dia} reservas este día. Reservas actuales: {horas}.'
            }, status=400)

    # Lógica específica si la instalación es con bonos
    if instalacion.es_reservable_con_bonos:
        bono_fecha = BonoFecha.objects.filter(
            user=usuario,
            instalacion=instalacion,
            estado='Activo',
            activado=True,
            fecha_inicio__lte=fecha_inicio.date(),
            fecha_caducidad__gte=fecha_inicio.date()
        ).first()

        if not bono_fecha:
            bono_cantidad = BonoCantidad.objects.filter(
                user=usuario,
                instalacion=instalacion,
                estado='Activo',
                activado=True,
                cantidad_gastada__lt=models.F('cantidad_pedida')
            ).order_by('fecha_caducidad').first()

            if bono_cantidad:
                bono_cantidad.cantidad_gastada += 1
                bono_cantidad.save()
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'Este usuario no tiene bonos activos suficientes para reservar esta instalación.'
                }, status=400)

    # Para instalaciones sin bonos, simplemente se crea la reserva

    # Crear la reserva
    Evento.objects.create(
        titulo=titulo,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        usuario=usuario,
        instalaciones=instalacion
    )

    # Crear la petición
    Peticiones.objects.create(
        descripcion=f"Crear reserva instalacion para el usuario {usuario.username}, hora inicio {fecha_inicio.strftime('%Y-%m-%d %H:%M')}, instalacion {instalacion.nombre}, comunidad {instalacion.comunidad.comunidad}",
        estado='Pendiente',
        instalaciones=instalacion,
        comunidad=instalacion.comunidad,
        user=usuario,
        hora_inicio_reserva=fecha_inicio
    )

    return JsonResponse({'success': True})



@login_required
def eventos_json(request, instalacion_id):
    eventos = Evento.objects.filter(instalaciones_id=instalacion_id)
    data = [{
        'id': e.id,
        'title': e.titulo,
        'start': e.fecha_inicio.isoformat(),
        'end': e.fecha_fin.isoformat(),
        'usuario_id': e.usuario_id,
        'usuario_nombre': e.usuario.get_full_name() or e.usuario.username

    } for e in eventos]
    return JsonResponse(data, safe=False)

@login_required(login_url=reverse_lazy('home'))
@user_passes_test(is_admin_or_avanzado, login_url=reverse_lazy('home'))
@require_http_methods(["DELETE"])
def eliminar_evento(request, evento_id):
    evento = get_object_or_404(Evento, id=evento_id)
    usuario = evento.usuario

    # Sólo el dueño o admins pueden borrar
    es_admin = request.user.is_superuser or is_admin_or_avanzado(request.user)
    if usuario != request.user and not es_admin:
        return JsonResponse(
            {'success': False, 'message': 'No puedes eliminar reservas de otros usuarios.'},
            status=403
        )

    ahora = timezone.now()
    inicio = evento.fecha_inicio

    # Si la actividad ya ha empezado => no se puede borrar
    if ahora >= inicio and not es_admin:
        return JsonResponse(
            {'success': False, 'message': 'No puedes eliminar una reserva que ya ha comenzado.'},
            status=400
        )

    # Tiempo (en segundos) que falta para el inicio
    segundos_para_inicio = (inicio - ahora).total_seconds()

    # Si faltan menos de 30 minutos => no se puede borrar (salvo admin)
    if segundos_para_inicio <= 30 * 60 and segundos_para_inicio > 0 and not es_admin:
        return JsonResponse(
            {'success': False, 'message': 'No puedes eliminar la reserva con menos de media hora de antelación.'},
            status=400
        )

    # Reembolso de bono cantidad si corresponde
    bono = BonoCantidad.objects.filter(
        user=usuario,
        instalacion=evento.instalaciones,
        estado='Activo',
        activado=True,
        cantidad_gastada__gt=0
    ).order_by('fecha_caducidad').first()
    if bono:
        bono.cantidad_gastada -= 1
        bono.save()

    # Crear la petición de cancelación
    Peticiones.objects.create(
        descripcion=(
            f"Se ha cancelado la reserva del usuario {usuario.username}, "
            f"desde {evento.fecha_inicio.strftime('%Y-%m-%d %H:%M')} "
            f"hasta {(evento.fecha_fin if hasattr(evento, 'fecha_fin') else '')}, "
            f"instalacion {evento.instalaciones.nombre}, "
            f"comunidad {evento.instalaciones.comunidad.comunidad}"
        ),
        estado='Pendiente',
        instalaciones=evento.instalaciones,
        comunidad=evento.instalaciones.comunidad,
        user=usuario,
        hora_inicio_reserva=evento.fecha_inicio
    )

    evento.delete()
    return JsonResponse({'success': True})



@login_required
def eliminar_link_apertura_panel(request, pk):
    link = get_object_or_404(LinkApertura, pk=pk)
    link.delete()
    # Redirige al referer si está presente, sino recarga lista de llaves
    return redirect(request.META.get('HTTP_REFERER', reverse('mis_llaves')))


from django.http import JsonResponse
from django.views.decorators.http import require_GET

@require_GET
def get_bloques(request):
    comunidad_nombre = request.GET.get('comunidad')
    if comunidad_nombre:
        comunidad = get_object_or_404(Comunidad, comunidad=comunidad_nombre)
        bloques = BloqueZonas.objects.filter(comunidad=comunidad)
        data = {
            'bloques': list(bloques.values('bloque', 'descripcion'))
        }
        return JsonResponse(data)
    return JsonResponse({'bloques': []})

@require_GET
def get_viviendas(request):
    comunidad_nombre = request.GET.get('comunidad')
    bloque_nombre = request.GET.get('bloque')
    
    if comunidad_nombre and bloque_nombre:
        comunidad = get_object_or_404(Comunidad, comunidad=comunidad_nombre)
        bloque = get_object_or_404(BloqueZonas, comunidad=comunidad, bloque=bloque_nombre)
        
        # Obtener todas las viviendas asociadas a este bloque
        viviendas_asociadas = ViviendaUsuario.objects.filter(
            comunidad=comunidad, bloque=bloque
        ).values_list('vivienda', flat=True)
        
        # Obtener las viviendas disponibles para el bloque
        viviendas = Vivienda.objects.filter(
            comunidad=comunidad, bloque=bloque
        ).exclude(vivienda__in=viviendas_asociadas)
        
        data = {
            'viviendas': list(viviendas.values('vivienda', 'descripcion'))
        }
        return JsonResponse(data)
    
    return JsonResponse({'viviendas': []})


@require_GET
def get_llaves(request):
    comunidad_id = request.GET.get('comunidad')
    
    # Verificar si el parámetro 'comunidad' fue proporcionado
    if not comunidad_id:
        return JsonResponse({'error': 'No se proporcionó una comunidad'}, status=400)

    # Obtener los usuarios asociados a la comunidad especificada
    usuarios_comunidad = ComunidadUsuarioVer.objects.filter(comunidad_id=comunidad_id).values_list('usuario_id', flat=True)
    
    # Filtrar las llaves que cumplen con las condiciones de usuario, activo y accion null
    llaves = Llaves.objects.filter(
        usuario_id__in=usuarios_comunidad,
        activo=True,
        accion__isnull=True  # Filtro para incluir solo llaves con `accion` en null
    )

    # Serializar las llaves en formato JSON
    llaves_data = [{'id': llave.id, 'nombre': llave.llave} for llave in llaves]
    
    return JsonResponse({'llaves': llaves_data})



@require_GET
def get_dispositivos(request):
    comunidad_id = request.GET.get('comunidad')
    print(f"Comunidad ID: {comunidad_id}")  # Verificar que el parámetro esté llegando

    if comunidad_id:
        dispositivos = Dispositivos.objects.filter(comunidad=comunidad_id)
        data = {
            'dispositivos': list(dispositivos.values('dispositivo', 'id'))
        }
        return JsonResponse(data)
    return JsonResponse({'dispositivos': []})

@require_GET
def get_instalaciones(request):
    comunidad_id = request.GET.get('comunidad')
    if comunidad_id:
        instalaciones = Instalaciones.objects.filter(comunidad=comunidad_id, accion__isnull=True)
        data = {
            'instalaciones': list(instalaciones.values('nombre', 'id'))
        }
        return JsonResponse(data)
    return JsonResponse({'instalaciones': []})


@login_required
def get_instalaciones_fecha(request):
    comunidad_id = request.GET.get('comunidad')
    if not comunidad_id:
        return JsonResponse({'instalaciones': []})

    instalaciones = Instalaciones.objects.filter(
        comunidad_id=comunidad_id
    ).filter(
        Q(conbonofecha=True) | Q(es_reservable_con_bonos=True), accion__isnull=True
    ).values('id', 'nombre')

    return JsonResponse({'instalaciones': list(instalaciones)})

@login_required
def get_instalaciones_cantidad(request):
    comunidad_id = request.GET.get('comunidad')
    if not comunidad_id:
        return JsonResponse({'instalaciones': []})
    
    instalaciones = Instalaciones.objects.filter(
        comunidad_id=comunidad_id
    ).filter(
        Q(conbonocantidad=True) | Q(es_reservable_con_bonos=True), accion__isnull=True
    ).values('id', 'nombre')

    return JsonResponse({'instalaciones': list(instalaciones)})

@require_GET
def get_tipos_usuario(request):
    comunidad_id = request.GET.get('comunidad')
    puerta_id = request.GET.get('puerta')
    
    # Si se proporciona una comunidad, obtenemos los tipos de usuario asociados
    if comunidad_id:
        tipos_usuario = TipoUsuario.objects.filter(comunidad_id=comunidad_id)
        data = {
            'tipos_usuario': list(tipos_usuario.values('nombre', 'id'))
        }
        return JsonResponse(data)

    # Si se proporciona una puerta, obtenemos la comunidad a través de la instalación asociada
    if puerta_id:
        try:
            puerta = Puertas.objects.select_related('instalaciones__comunidad').get(id=puerta_id)
            comunidad = puerta.instalaciones.comunidad
            tipos_usuario = TipoUsuario.objects.filter(comunidad_id=comunidad.id)
            tipos_usuario_data = [{'id': tipo.id, 'nombre': tipo.nombre} for tipo in tipos_usuario]
            return JsonResponse({'tipos_usuario': tipos_usuario_data})
        except Puertas.DoesNotExist:
            return JsonResponse({'tipos_usuario': [], 'error': 'La puerta no existe.'})
        except AttributeError:
            return JsonResponse({'tipos_usuario': [], 'error': 'La puerta no tiene instalación o la instalación no tiene comunidad.'})

    # Si no se proporciona comunidad ni puerta
    return JsonResponse({'tipos_usuario': [], 'error': 'No se proporcionó un ID de comunidad o puerta válido.'})

@require_GET
def get_tipos_usuario_comunidad(request, comunidad_id):
    """
    Vista que devuelve los tipos de usuario de una comunidad específica.
    """
    try:
        tipos_usuario = TipoUsuario.objects.filter(comunidad_id=comunidad_id).values('id', 'nombre')
        return JsonResponse({
            'success': True,
            'tipos_usuario': list(tipos_usuario)
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@require_GET
def get_tipo_usuario_defecto(request):
    comunidad_id = request.GET.get('comunidad')
    try:
        comunidad = Comunidad.objects.get(id=comunidad_id)
        tipo_usuario_defecto_id = comunidad.tipo_usuario_defecto.id if comunidad.tipo_usuario_defecto else None
        return JsonResponse({'tipo_usuario_defecto': tipo_usuario_defecto_id})
    except Comunidad.DoesNotExist:
        return JsonResponse({'tipo_usuario_defecto': None})


def get_permitted_user_types(tipo_actual):
    jerarquia = {
        'Administrador': ['Administrador', 'Gestor Avanzado', 'Gestor', 'Usuario'],
        'Gestor Avanzado': ['Gestor', 'Usuario'],
        'Gestor': ['Usuario'],
        'Usuario': []
    }
    return jerarquia.get(tipo_actual, [])


@require_GET
def get_usuarios(request):
    comunidad_id = request.GET.get('comunidad')
    if not comunidad_id:
        return JsonResponse({'usuarios': []})

    # 1) Calculamos niveles permitidos para el usuario logueado
    tipo_actual = getattr(request.user.userprofile, 'nivel_usuario', None)
    permitidos = get_permitted_user_types(tipo_actual)
    if not permitidos:
        return JsonResponse({'usuarios': []})

    # 2) Filtramos las asociaciones solo de esa comunidad y de niveles permitidos
    qs = ComunidadUsuarioVer.objects.filter(
        comunidad_id=comunidad_id,
        usuario__userprofile__nivel_usuario__in=permitidos
    ).distinct()

    # 3) Extraemos los datos que queremos devolver
    usuarios = qs.values('usuario_id', 'usuario__username')

    return JsonResponse({
        'usuarios': list(usuarios)
    })

@require_GET
def get_horarios(request):
    comunidad_id = request.GET.get('comunidad')
    puerta_id = request.GET.get('puerta')
   
    if comunidad_id:
        horarios = Horarios.objects.filter(
            comunidad_id=comunidad_id,
            accion__isnull=True,
            instalaciones__isnull=True
        )
        data = {
            'horarios': list(horarios.values('nombre', 'id'))
        }
        return JsonResponse(data)
    
    elif puerta_id:
        # Obtener la puerta seleccionada
        puerta = get_object_or_404(Puertas, id=puerta_id)
        # Obtener la instalación asociada a la puerta
        instalacion = puerta.instalaciones
        if instalacion:
            # Obtener la comunidad asociada a la instalación
            comunidad = instalacion.comunidad
            if comunidad:
                # Obtener los horarios asociados a la comunidad, excluyendo los marcados para borrado
                horarios = Horarios.objects.filter(
                    comunidad=comunidad,
                    accion__isnull=True,
                    instalaciones__isnull=True
                )
                # Preparar los datos para JSON
                horarios_data = [{'id': horario.id, 'nombre': horario.nombre} for horario in horarios]
                return JsonResponse({'horarios': horarios_data})
            else:
                return JsonResponse({'horarios': [], 'error': 'La instalación no tiene comunidad asociada.'})
    else:
        return JsonResponse({'horarios': [], 'error': 'No se proporcionó un ID de comunidad, puerta o instalación válido.'})


@require_GET
def get_horarios_simple(request):
    comunidad_id = request.GET.get('comunidad')
    print(">>> Comunidad ID recibido:", comunidad_id)  # Agrega esto

    horarios = Horarios.objects.filter(
        comunidad_id=comunidad_id,
        accion__isnull=True,
        instalaciones__isnull=True
    )
    data = {
        'horarios': list(horarios.values('nombre', 'id'))
    }
    return JsonResponse(data)

# @require_GET
# def get_puertas(request):
#     comunidad_id = request.GET.get('comunidad')
#     puertas = Puertas.objects.filter(puerta__in=PuertasBloques.objects.filter(comunidad_id=comunidad_id).values('puerta')).values('pk', 'puerta', 'descripcion')
#     return JsonResponse({'puertas': list(puertas)})


@method_decorator(login_required, name='dispatch')
class AvisoListView(LoginRequiredMixin, ListView):
    model = Aviso
    template_name = 'avisos/aviso_list.html'
    context_object_name = 'avisos'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        # 1) Comunidades del usuario
        com_ids = ComunidadUsuarioVer.objects.filter(usuario=user) \
                                             .values_list('comunidad_id', flat=True)

        # 2) Filtrado base por comunidad
        qs = qs.filter(comunidad_id__in=com_ids)

        # 3) Comunidad seleccionada (GET o única)
        sel = self.request.GET.get('comunidad')
        if not sel and com_ids.count() == 1:
            sel = com_ids[0]
        if sel:
            qs = qs.filter(comunidad_id=sel)

        # 4) Búsqueda libre
        search = self.request.GET.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(titulo__icontains=search) |
                Q(mensaje__icontains=search) |
                Q(tipo__icontains=search)
            )

        return qs.order_by('-fecha_creacion')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user

        # Comunidades para el select
        com_ids = ComunidadUsuarioVer.objects.filter(usuario=user) \
                                             .values_list('comunidad_id', flat=True)
        ctx['comunidades_usuario'] = Comunidad.objects.filter(pk__in=com_ids)

        # Mantener la comunidad seleccionada
        sel = self.request.GET.get('comunidad')
        if not sel and com_ids.count() == 1:
            sel = com_ids[0]
        ctx['comunidad_seleccionada'] = str(sel) if sel else ''

        # Mantener búsqueda
        ctx['search'] = self.request.GET.get('search', '')

        return ctx


@method_decorator(login_required, name='dispatch')
class AvisoCreateView(LoginRequiredMixin, CreateView):
    model = Aviso
    form_class = AvisoForm
    template_name = 'avisos/aviso_form.html'
    # redirigimos a la lista de avisos (con comunidad seleccionada)
    def get_success_url(self):
        url = reverse_lazy('aviso_list')
        comunidad = self.request.GET.get('comunidad')
        return f"{url}?comunidad={comunidad}" if comunidad else url

    def get_initial(self):
        initial = super().get_initial()
        comunidad = self.request.GET.get('comunidad')
        if comunidad:
            initial['comunidad'] = comunidad
        return initial

    def form_valid(self, form):
        self.object = form.save()
        destinatarios = UserProfile.objects.filter(avisos=True) \
                                           .values_list('user__email', flat=True)
        if destinatarios:
            send_mail(
                subject=f"Nuevo Aviso: {self.object.titulo}",
                message=self.object.mensaje,
                from_email='avisos@controlacceso.es',
                recipient_list=list(destinatarios),
                fail_silently=False,
            )
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class AvisoUpdateView(UpdateView):
    model = Aviso
    form_class = AvisoForm
    template_name = 'avisos/aviso_form.html'
    success_url = reverse_lazy('aviso_list')

@method_decorator(login_required, name='dispatch')
class AvisoDeleteView(DeleteView):
    model = Aviso
    template_name = 'base_confirm_delete.html'
    success_url = reverse_lazy('aviso_list')




def check_unique_apertura_pin(request):
    pin = request.GET.get('pin')
    puerta = request.GET.get('puerta')
    horario = request.GET.get('horario')

    if pin and puerta and horario:
        exists = AperturaPinHorario.objects.filter(pin=pin, puerta_id=puerta, horario_id=horario).exists()
        return JsonResponse({'exists': exists})
    
    return JsonResponse({'exists': False})


def check_user_pin_exists(request):
    puerta_id = request.GET.get('puerta')
    horario_id = request.GET.get('horario')
    user_id = request.GET.get('user_id')
    print(f"Received parameters - puerta: {puerta_id}, horario: {horario_id}, user_id: {user_id}")

    exists = AperturaPinHorario.objects.filter(puerta_id=puerta_id, horario_id=horario_id, user_id=user_id).exists()
    return JsonResponse({'exists': exists})


@require_GET
def check_puerta_horario(request):
    try:
        puerta_id = request.GET.get('puerta_id')
        llave_id = request.GET.get('llave_id')
        print(f"Received parameters - puerta_id: {puerta_id}, llave_id: {llave_id}")

        if not puerta_id or not llave_id:
            return JsonResponse({'error': 'Missing parameters'}, status=400)

        # Verificar si la puerta ya tiene un horario asignado a otra llave
        exists = PermisosPuertas.objects.filter(puerta_id=puerta_id).exclude(llave_id=llave_id).exists()
        return JsonResponse({'exists': exists})
    except Exception as e:
        print(f"Error en check_puerta_horario: {e}")
        return JsonResponse({'error': str(e)}, status=500)
    
@require_GET
def check_permiso_exists(request):
    puerta_id = request.GET.get('puerta')
    horario_id = request.GET.get('horario')
    tipo_usuario_id = request.GET.get('tipo_usuario_id')

    exists = False

    if puerta_id and horario_id and tipo_usuario_id:
        exists = PermisosTiposUsuarios.objects.filter(
            puerta_id=puerta_id,
            horario_id=horario_id,
            tipo_usuario_id=tipo_usuario_id
        ).exists()

    return JsonResponse({'exists': exists})

@require_GET
def check_permiso_instalacion_exists(request):
    instalacion_id = request.GET.get('instalacion')
    horario_id = request.GET.get('horario')
    tipo_usuario_id = request.GET.get('tipo_usuario_id')

    print(f"Parametros recibidos: instalacion_id={instalacion_id}, horario_id={horario_id}, tipo_usuario_id={tipo_usuario_id}")

    logger.debug(f"Parametros recibidos: instalacion_id={instalacion_id}, horario_id={horario_id}, tipo_usuario_id={tipo_usuario_id}")

    exists = False

    if instalacion_id and horario_id and tipo_usuario_id:
        exists = PermisosIntalacionesTipoUsuarios.objects.filter(
            instalaciones_id=instalacion_id,
            horario_id=horario_id,
            tipo_usuario_id=tipo_usuario_id
        ).exists()
        logger.debug(f"Existe permiso: {exists}")

    return JsonResponse({'exists': exists})


@require_GET
def verificar_bono_fecha(request):
    comunidad_id = request.GET.get('comunidad_id')
    instalacion_id = request.GET.get('instalacion_id')
    user_id = request.GET.get('user_id')

    exists = BonoFecha.objects.filter(
        instalacion__comunidad_id=comunidad_id,
        instalacion_id=instalacion_id,
        user_id=user_id,
        estado__in=['Activo', 'Pedido']  # Excluye el estado "Gastado"
    ).exists()


    return JsonResponse({'exists': exists})

@require_GET
def verificar_bono_cantidad(request):
    comunidad_id = request.GET.get('comunidad_id')
    instalacion_id = request.GET.get('instalacion_id')
    user_id = request.GET.get('user_id')
    
    exists = BonoCantidad.objects.filter(
        instalacion__comunidad_id=comunidad_id,
        instalacion_id=instalacion_id,
        user_id=user_id,
        estado__in=['Activo', 'Pedido']  # Excluye el estado "Gastado"
    ).exists()

    return JsonResponse({'exists': exists})

@login_required
def verificar_puerta_instalacion(request):
    puerta_id = request.GET.get('puerta_id')
    instalacion_actual_id = request.GET.get('instalacion_id')

    # Verificar si la puerta seleccionada existe y obtener su dispositivo
    puerta = get_object_or_404(Puertas, id=puerta_id)
    dispositivo = puerta.dispositivo

    # Obtener todas las puertas asociadas al mismo dispositivo
    puertas_mismo_dispositivo = Puertas.objects.filter(dispositivo=dispositivo).exclude(id=puerta_id)

    # Verificar si alguna puerta está asociada a una instalación diferente
    for otra_puerta in puertas_mismo_dispositivo:
        if otra_puerta.instalaciones.id != int(instalacion_actual_id):
            # Si se encuentra una puerta asociada a otra instalación, retornar un mensaje de error
            return JsonResponse({
                'error': True,
                'mensaje': f"No se puede añadir la puerta {puerta.puerta} a esta instalación, ya que el dispositivo está asociado a otra instalación: {otra_puerta.instalaciones.nombre}."
            })

    # Si no hay conflictos, retornar éxito
    return JsonResponse({'error': False})

def check_user_keys(request, user_id):
    """Endpoint para verificar si un usuario tiene llaves activas asociadas."""
    # Filtrar llaves activas (sin 'accion' marcada como 'Pendiente borrado')
    tiene_llaves = Llaves.objects.filter(usuario_id=user_id).exclude(accion="Pendiente borrado").exists()
    return JsonResponse({'tiene_llaves': tiene_llaves})



from django.contrib.auth.hashers import make_password

def codificar_password(request):
    password = request.GET.get('codificar')
    hashed = None

    if password:
        hashed = make_password(password)

    return render(request, 'codificar_password.html', {
        'password_original': password,
        'hash_generado': hashed
    })

@require_GET
def verificar_llaves_usuario(request, usuario_id):
    """
    Vista que verifica si un usuario tiene llaves asociadas y a cuántas comunidades pertenece.
    Devuelve un JSON con el conteo de llaves y comunidades.
    """
    try:
        # Contar las llaves del usuario
        llaves_count = Llaves.objects.filter(usuario_id=usuario_id).count()
        
        # Contar las comunidades del usuario
        comunidades_count = ComunidadUsuarioVer.objects.filter(usuario_id=usuario_id).count()
        
        return JsonResponse({
            'success': True,
            'llaves_count': llaves_count,
            'comunidades_count': comunidades_count
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)
    
@login_required
def horarios2_intersecciones(request):
    horario_padre = request.GET.get('horario_padre')
    inicio = request.GET.get('inicio')
    fin = request.GET.get('fin')

    if not horario_padre or not inicio:
        return JsonResponse({'solapa': False})  # sin datos, no validamos

    inicio = datetime.strptime(inicio, '%Y-%m-%d').date()
    fin = datetime.strptime(fin, '%Y-%m-%d').date() if fin else None

    qs = Horarios2.objects.filter(horario_padre_id=horario_padre)

    if request.GET.get('id_actual'):
        qs = qs.exclude(id=request.GET.get('id_actual'))

    solapa = False
    for obj in qs:
        obj_inicio = obj.fecha_aplicacion
        obj_fin = obj.fecha_finalizacion

        if not fin:
            # Si no hay fin, revisamos que el inicio no esté entre ningún rango
            if obj_fin and inicio <= obj_fin and inicio >= obj_inicio:
                solapa = True
                break
            if not obj_fin and inicio == obj_inicio:
                solapa = True
                break
        else:
            # Ambos tienen inicio y fin definidos
            if (obj_fin is None or fin >= obj_inicio) and inicio <= (obj_fin or inicio):
                solapa = True
                break

    return JsonResponse({'solapa': solapa})


@require_GET
def get_puertas(request):
    dispositivo_id = request.GET.get('dispositivo')
    if dispositivo_id:
        puertas = Puertas.objects.filter(dispositivo_id=dispositivo_id)
        data = {
            'puertas': list(puertas.values('id', 'puerta'))
        }
        return JsonResponse(data)
    return JsonResponse({'puertas': []})


@csrf_exempt
def apertura_puerta_backend(request, puerta_id):
    puerta = get_object_or_404(Puertas, pk=puerta_id)

    ya_pendiente = Peticiones.objects.filter(
        puerta=puerta,
        estado="Pendiente"
    ).exists()

    if ya_pendiente:
        return JsonResponse({"status": "pendiente", "mensaje": "Ya hay una petición pendiente para esta puerta."})

    Peticiones.objects.create(
        descripcion="Apertura inmediata puerta",
        estado="Pendiente",
        puerta=puerta,
        comunidad=puerta.dispositivo.comunidad
    )

    return JsonResponse({"status": "ok", "mensaje": "Petición de apertura creada, espere 5 segundos."})
