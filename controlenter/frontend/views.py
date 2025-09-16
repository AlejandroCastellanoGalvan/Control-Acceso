from django.shortcuts import render

# Create your views here.
from backend.views import *
from django.template.loader import render_to_string
from django.http import JsonResponse
from .forms import *
from django.db.models import Q, Case, When, IntegerField
from backend.models import Peticiones,Llaves
import time
import random
from django.utils.http import urlencode
from django.views.decorators.csrf import csrf_exempt
from django.db import connection
from django.utils.timezone import localtime
from datetime import datetime
from django.contrib.auth.views import PasswordResetView


class UserProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'usuarios/user_profile.html'
    context_object_name = 'user'
    
    def get_object(self):
        # Devuelve el usuario actualmente autenticado
        return self.request.user    
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_profile = UserProfile.objects.get(user=self.request.user)

        context['user_profile'] = user_profile
        
        # Obtener los últimos 3 avisos recientes
        context['avisos'] = Aviso.objects.all().order_by('-fecha_creacion')[:3]
        
        return context

class LlavesUsuarioView(LoginRequiredMixin, ListView):
    model = Llaves
    template_name = 'llaves/ver_llaves.html'
    context_object_name = 'llaves'
    paginate_by = 10  # Puedes cambiar este número


    search_fields = [
        'llave',
        'descripcion',
        'codigo',
        'codigo_hex',
        'codigo_hex_invertido',
        'comentario_baja',
    ]

    def get_queryset(self):
        qs = super().get_queryset().filter(
            usuario=self.request.user,
            accion__isnull=True
        )

        # Activas / inactivas
        if self.request.GET.get('mostrar_inactivas'):
            qs = qs.filter(activo=False)
        else:
            qs = qs.filter(activo=True)

        # Búsqueda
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

        return qs.distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # — Links de apertura válidos —
        ahora_completo = timezone.now()        
        hoy           = ahora_completo.date()
        hora_actual   = ahora_completo.time()

        links = LinkApertura.objects.filter(
            usuario=self.request.user
        ).filter(
            Q(dia__gt=hoy) |
            Q(dia=hoy, hora_fin__gte=hora_actual)
        ).order_by('-dia', '-hora_inicio')

        for link in links:
            path = reverse('usar_link_apertura')
            link.enlace_completo = (
                f"{self.request.scheme}://{self.request.get_host()}"
                f"{path}?token={link.token}"
            )
        context['links_apertura'] = links

        # — Llaves y puertas (sin duplicados) —
        llaves_y_puertas = []

        for llave in context['llaves']:
            # 1) Ejecutar las 4 consultas y juntar resultados
            puertas_raw = []
            for sql in (self._q1, self._q2, self._q3, self._q4):
                with connection.cursor() as cursor:
                    cursor.execute(sql, [llave.id])
                    puertas_raw.extend(cursor.fetchall())

            # 2) Dedupe por ID
            puertas_map = {}
            for pid, nombre, numpuerta, horario_id, dispositivo_id in puertas_raw:
                if pid not in puertas_map:
                    puertas_map[pid] = {
                        'id': pid,
                        'nombre_puerta': nombre,
                        'numpuerta': numpuerta,
                        'horario_id': horario_id,
                        'dispositivo_id': dispositivo_id,
                    }

            # 3) Excluir puertas cuyo campo "accion" sea "Pendiente borrado"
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


            # 3) Cargar permitir_link
            allow_map = dict(
                Puertas.objects
                    .filter(pk__in=puertas_map.keys())
                    .values_list('pk', 'permitir_link')
            )

            # 4) Convertir a lista **y** dedupe por nombre
            seen_names = set()
            puertas_list = []
            for p in puertas_map.values():
                nombre = p['nombre_puerta']
                if nombre in seen_names:
                    continue
                seen_names.add(nombre)
                p['permitir_link'] = allow_map.get(p['id'], False)
                puertas_list.append(p)

            llaves_y_puertas.append((llave, puertas_list))

        context['llaves_y_puertas'] = llaves_y_puertas
        context['search'] = self.request.GET.get('search', '')

        return context

    # Las 4 SQL queries como atributos de clase
    _q1 = """
        SELECT p.id, p.puerta, p.numpuerta,
               pil.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_permisos_instalaciones_llaves pil
            ON l.id = pil.llaves_id
    INNER JOIN backend_puertas p
            ON pil.instalaciones_id = p.instalaciones_id
         WHERE l.id = %s
    """

    _q2 = """
        SELECT p.id, p.puerta, p.numpuerta,
               pit.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_userprofile up
            ON l.usuario_id = up.user_id
    INNER JOIN backend_permisos_instalaciones_tiposusuarios pit
            ON up.tipo_usuario = pit.tipo_usuario_id
    INNER JOIN backend_puertas p
            ON pit.instalaciones_id = p.instalaciones_id
         WHERE l.id = %s
    """

    _q3 = """
        SELECT p.id, p.puerta, p.numpuerta,
               pp.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_permisospuertas pp
            ON l.id = pp.llave_id
    INNER JOIN backend_puertas p
            ON pp.puerta_id = p.id
         WHERE l.id = %s
    """

    _q4 = """
        SELECT p.id, p.puerta, p.numpuerta,
               pt.horario_id, p.dispositivo_id
          FROM backend_llaves l
    INNER JOIN backend_userprofile up
            ON l.usuario_id = up.user_id
    INNER JOIN backend_permisostiposusuarios pt
            ON up.tipo_usuario = pt.tipo_usuario_id
    INNER JOIN backend_puertas p
            ON pt.puerta_id = p.puerta
         WHERE l.id = %s
    """
    
@login_required
def eliminar_link_apertura(request, pk):
    link = get_object_or_404(LinkApertura, pk=pk, usuario=request.user)
    link.delete()
    return redirect('mis_llaves')  # O la vista donde se muestran los links

class LinkAperturaView(LoginRequiredMixin, DetailView):
    model = Puertas  # Asegúrate de que este es el modelo correcto
    template_name = 'puertas/link_apertura.html'
    context_object_name = 'puerta'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['token'] = self.request.GET.get('token')
        context['form'] = LinkAperturaForm()  # Pasa el formulario vacío
        return context

    def post(self, request, *args, **kwargs):
        # Llamamos a la vista DetailView para obtener la puerta
        puerta = self.get_object()

        form = LinkAperturaForm(request.POST)
        if form.is_valid():
            dia = form.cleaned_data['dia']
            hora_inicio = form.cleaned_data['hora_inicio']
            hora_fin = form.cleaned_data['hora_fin']

            # Validar si las horas están dentro del rango permitido de la instalación y permisos
            if not es_horario_valido(puerta, hora_inicio, hora_fin, dia):
                # Si no es válido, mostrar mensaje de error
                messages.error(request, "Las horas seleccionadas no están dentro del horario permitido para esta puerta.")
                return render(request, self.template_name, {'form': form, 'puerta': puerta})

            # Si es válido, generar el token
            timestamp = int(time.time() * 1000)
            aleatorio = random.randint(1000, 9999)
            token = f"{timestamp}{aleatorio}"

            # Guardar el token
            LinkApertura.objects.create(
                token=token,
                puerta=puerta,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin,
                dia=dia,
                usuario=request.user  # <--- se asocia aquí

            )

            # Generar link
            link = f"{request.build_absolute_uri(reverse('usar_link_apertura'))}?token={token}"

            return render(request, self.template_name, {
                'puerta': puerta,
                'link_generado': link,
                'hora_inicio': hora_inicio,
                'hora_fin': hora_fin,
                'dia': dia,
                'form': form
            })

        return render(request, self.template_name, {
            'form': form,
            'puerta': puerta
        })


@login_required
def crear_link_apertura(request, pk):
    puerta = get_object_or_404(Puertas, pk=pk)

    if request.method == 'POST':
        form = LinkAperturaForm(request.POST)
        if form.is_valid():
            dia = form.cleaned_data['dia']
            hora_inicio = form.cleaned_data['hora_inicio']
            hora_fin = form.cleaned_data['hora_fin']

            # Validar si las horas están dentro del rango permitido de la instalación y permisos
            if not es_horario_valido(puerta, hora_inicio, hora_fin, dia):
                # Si no es válido, mostrar mensaje de error
                messages.error(request, "Las horas seleccionadas no están dentro del horario permitido para esta puerta.")
                return render(request, 'puertas/link_apertura.html', {'form': form, 'puerta': puerta})
            
            # Si es válido, generar el link
            timestamp = int(time.time() * 1000)
            aleatorio = random.randint(1000, 9999)
            token = f"{timestamp}{aleatorio}"

            # Guardar el token
            LinkApertura.objects.create(
                token=token,
                puerta=puerta,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin,
                dia=dia,
                usuario=request.user  # <--- se asocia aquí
            )

            # Generar link
            link = f"{request.build_absolute_uri(reverse('usar_link_apertura'))}?token={token}"

            return render(request, 'puertas/link_apertura.html', {
                'puerta': puerta,
                'link_generado': link,
                'hora_inicio': hora_inicio,
                'hora_fin': hora_fin,
                'dia': dia,
                'form': form
            })
    else:
        form = LinkAperturaForm()

    return render(request, 'puertas/link_apertura.html', {
        'puerta': puerta,
        'form': form
    })

def es_horario_valido(puerta, hora_inicio, hora_fin, dia):
    # Comprobar horarios de la puerta
    permisos_puerta = PermisosPuertas.objects.filter(puerta=puerta)
    
    # Comprobar los horarios de la puerta en los permisos
    for permiso in permisos_puerta:
        if not horario_esta_dentro_del_rango(permiso.horario, hora_inicio, hora_fin, dia):
            return False

    # Comprobar horarios de las instalaciones (solo una instalación por puerta)
    instalacion = puerta.instalaciones  # Accedemos directamente a la instalación
    permisos_instalacion = PermisosIntalacionesLlaves.objects.filter(instalaciones=instalacion)

    for permiso_instalacion in permisos_instalacion:
        if not horario_esta_dentro_del_rango(permiso_instalacion.horario, hora_inicio, hora_fin, dia):
            return False

    return True

def horario_esta_dentro_del_rango(horario, hora_inicio, hora_fin, dia):
    # Convertir el día al formato español
    dias_en_espanol = {
        'monday': 'lunes',
        'tuesday': 'martes',
        'wednesday': 'miercoles',
        'thursday': 'jueves',
        'friday': 'viernes',
        'saturday': 'sabado',
        'sunday': 'domingo'
    }

    dia_espanol = dias_en_espanol[dia.strftime('%A').lower()]  # Obtener el nombre del día en español

    # Extraemos los intervalos de tiempo del día específico
    for i in range(1, 4):  # Revisar hasta 3 intervalos de tiempo por día
        desde = getattr(horario, f"{dia_espanol}_desde_{i}")
        hasta = getattr(horario, f"{dia_espanol}_hasta_{i}")
        
        # Si el intervalo es válido
        if desde and hasta:
            if desde <= hora_inicio <= hasta and desde <= hora_fin <= hasta:
                return True

    return False

@csrf_exempt
def usar_link_apertura(request):
    token = request.GET.get('token')
    link = get_object_or_404(LinkApertura, token=token)

    # Hora y fecha actuales (timezone-aware)
    ahora_completo = timezone.now()
    hoy   = ahora_completo.date()
    ahora = ahora_completo.time()

    # 1) Comprobar ventana válida
    if not (link.dia == hoy and link.hora_inicio <= ahora <= link.hora_fin):
        return redirect('enlace_expirado', token=token)

    # 2) ¿Ya hay petición pendiente para esta puerta?
    ya_pendiente = Peticiones.objects.filter(
        puerta=link.puerta,
        estado="Pendiente"
    ).exists()

    if ya_pendiente:
        # No creamos nada, devolvemos el template indicando que está esperando
        return render(request, 'puertas/activar_puerta.html', {
            'puerta': link.puerta,
            'esperando': True,
        })

    # 3) Si no hay ninguna pendiente, creamos la petición
    Peticiones.objects.create(
        descripcion="Apertura inmediata puerta",
        estado="Pendiente",
        puerta=link.puerta,
        comunidad=link.puerta.dispositivo.comunidad
    )

    return render(request, 'puertas/activar_puerta.html', {
        'puerta': link.puerta,
        'esperando': False,
    })


def enlace_expirado(request, token):
    link = get_object_or_404(LinkApertura, token=token)

    contexto = {
        'puerta': link.puerta,
        'dia': link.dia,
        'hora_inicio': link.hora_inicio,
        'hora_fin': link.hora_fin,
        'fuera_de_horario': True,  # Puedes usar esto en la plantilla si necesitas diferenciar
    }

    return render(request, 'puertas/enlace_expirado.html', contexto)


def activar_llave(request, pk):
    """
    Activa la llave solo si, para la comunidad más restrictiva del usuario
    (la que tenga el menor límite de llaves por usuario o por vivienda),
    no se supera ese límite.
    """
    llave = get_object_or_404(Llaves, pk=pk)
    usuario = llave.usuario

    # 1) Averiguamos todas las comunidades a las que pertenece este usuario
    vinculos = ComunidadUsuarioVer.objects.filter(usuario=usuario).select_related('comunidad')
    if not vinculos.exists():
        messages.error(request, "El usuario no está asignado a ninguna comunidad.")
        return _redirect_mis_llaves(request)

    comunidades = [v.comunidad for v in vinculos]

    # 2) Encontramos la comunidad con EL LÍMITE DE USUARIO más BAJO (maximo_llaves_usuario > 0)
    usr_limits = [
        (c, c.maximo_llaves_usuario)
        for c in comunidades
        if c.maximo_llaves_usuario is not None and c.maximo_llaves_usuario > 0
    ]
    if usr_limits:
        # Tomar la tupla cuyo segundo elemento (el límite) sea el mínimo
        comunidad_usr, min_usr = min(usr_limits, key=lambda item: item[1])
    else:
        # Ninguna comunidad impone límite (o todos tienen límite <= 0), interpretamos como sin límite
        comunidad_usr = None
        min_usr = None

    # 3) Encontramos la comunidad con EL LÍMITE DE VIVIENDA más BAJO (maximo_llaves_vivienda > 0)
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

    # 4) Validación: máximo llaves activas POR USUARIO en la comunidad más restrictiva
    if min_usr is not None:
        # Contamos cuántas llaves activas tiene este usuario DENTRO de esa comunidad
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
            return _redirect_mis_llaves(request)

    # 5) Validación: máximo llaves activas POR VIVIENDA en la comunidad más restrictiva
    if min_viv is not None:
        # Obtenemos las viviendas de este usuario en esa comunidad
        viv_ids = ViviendaUsuario.objects.filter(
            usuario=usuario,
            vivienda__bloque__comunidad=comunidad_viv
        ).values_list('vivienda_id', flat=True)

        if viv_ids.exists():
            # Averiguamos todos los usuarios que pertenezcan a esas mismas viviendas
            usr_ids_en_vivienda = ViviendaUsuario.objects.filter(
                vivienda_id__in=viv_ids
            ).values_list('usuario_id', flat=True)

            # Contamos todas las llaves activas de esos usuarios en esa comunidad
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
                return _redirect_mis_llaves(request)

    # 6) Si pasa ambas validaciones, marcamos la llave como activa
    llave.activo = True
    llave.save()
    return _redirect_mis_llaves(request)


def desactivar_llave(request, pk):
    """
    Desactiva la llave sin más validaciones.
    """
    llave = get_object_or_404(Llaves, pk=pk)
    llave.activo = False
    llave.save()
    return _redirect_mis_llaves(request)


def _redirect_mis_llaves(request):
    """
    Redirige a 'mis_llaves', preservando
    el parámetro 'mostrar_inactivas=true' si existía.
    """
    base_url = 'mis_llaves'
    mostrar_inactivas = request.GET.get('mostrar_inactivas')
    if mostrar_inactivas:
        return redirect(f"{base_url}?mostrar_inactivas=true")
    return redirect(base_url)

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class LlaveHistoricoMasterView(DetailView):
    model = Llaves
    template_name = 'llaves/llave_historico_master.html'
    context_object_name = 'llave'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        llave = self.object
        historicos_list = Historico.objects.filter(llave=llave).order_by('-fecha_hora_evento')

        # Paginación
        paginator = Paginator(historicos_list, 10)  # Mostrar 10 historicos por página
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context['historicos'] = page_obj
        context['page_obj'] = page_obj
        return context

class ViviendasUsuarioView(LoginRequiredMixin, ListView):
    model = ViviendaUsuario
    template_name = 'viviendas/ver_viviendas.html'
    context_object_name = 'viviendas_usuario'

    def get_queryset(self):
        # Filtrar las viviendas que pertenecen al usuario logueado
        return ViviendaUsuario.objects.filter(usuario=self.request.user)
    
@login_required
def ver_usuarios_vivienda(request, vivienda_id):
    # 1) Cargamos la Vivienda o 404 si no existe
    vivienda = get_object_or_404(Vivienda, vivienda=vivienda_id)

    # 2) Comprobamos si el usuario es “master” (pero no 404 si no lo es)
    es_master = ViviendaUsuario.objects.filter(
        usuario=request.user,
        vivienda=vivienda,
        master=True
    ).exists()

    # 3) Si quieres, podrías forzar un permiso aquí:
    #    if not es_master:
    #        return render(request, 'viviendas/ver_usuarios.html', {
    #            'vivienda': vivienda,
    #            'usuarios': [],
    #            'error_permiso': True,
    #        })

    # 4) Obtenemos la lista de usuarios de la vivienda (puede quedar vacía)
    usuarios = User.objects.filter(viviendausuario__vivienda=vivienda)

    return render(request, 'viviendas/ver_usuarios.html', {
        'vivienda': vivienda,
        'usuarios': usuarios,
        # 'error_permiso': not es_master,   # opcional
    })

@login_required
def ver_llaves_usuario(request, usuario_id):
    # Obtener las llaves asociadas al usuario
    llaves = Llaves.objects.filter(usuario__id=usuario_id)
    
    context = {
        'llaves': llaves,
        'usuario': get_object_or_404(User, id=usuario_id),
    }
    return render(request, 'viviendas/ver_llavesusuario.html', context)

    

@login_required
def ajax_ver_usuarios_vivienda(request):
    vivienda_id = request.GET.get('vivienda_id')
    try:
        vivienda_usuario = get_object_or_404(ViviendaUsuario, usuario=request.user, vivienda__id=vivienda_id, master=True)
        usuarios = User.objects.filter(viviendausuario__vivienda_id=vivienda_usuario.vivienda.id)
        html = render_to_string('viviendas/ajax_usuarios.html', {'usuarios': usuarios, 'vivienda': vivienda_usuario.vivienda})
        return JsonResponse({'html': html, 'status': 'success'})
    except Exception as e:
        return JsonResponse({'html': str(e), 'status': 'error'})

@login_required
def ajax_ver_llaves_usuario(request):
    usuario_id = request.GET.get('usuario_id')
    llaves = Llaves.objects.filter(usuario__id=usuario_id)
    
    html = render_to_string('viviendas/ajax_llaves.html', {'llaves': llaves})
    
    return JsonResponse({'html': html})

@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class BonoUsuarioListView(View):
    @method_decorator(login_required(login_url=reverse_lazy('login')))
    def get(self, request, *args, **kwargs):
        usuario = request.user
        ver_gastados = request.GET.get('ver_gastados', '0') == '1'  # Obtener el parámetro de URL

        # Filtrar bonos de cantidad
        bonos_cantidad = BonoCantidad.objects.filter(user=usuario)
        if not ver_gastados:
            bonos_cantidad = bonos_cantidad.exclude(estado='Gastado')  # Excluir bonos gastados

        # Filtrar bonos de fecha
        bonos_fecha = BonoFecha.objects.filter(user=usuario)
        if not ver_gastados:
            bonos_fecha = bonos_fecha.exclude(estado='Gastado')  # Excluir bonos gastados

        # Aplicar búsqueda si se proporciona
        search = request.GET.get('search', '')
        if search:
            bonos_cantidad = bonos_cantidad.filter(
                Q(estado__icontains=search) |
                Q(instalacion__nombre__icontains=search) |
                Q(cantidad_pedida__icontains=search) |
                Q(cantidad_gastada__icontains=search) |
                Q(fecha_caducidad__icontains=search)
            )
            bonos_fecha = bonos_fecha.filter(
                Q(estado__icontains=search) |
                Q(instalacion__nombre__icontains=search) |
                Q(fecha_inicio__icontains=search) |
                Q(dias__icontains=search) |
                Q(fecha_caducidad__icontains=search)
            )

        # Definir el orden personalizado para los estados
        estado_order = Case(
            When(estado='Activo', then=1),
            When(estado='Pedido', then=2),
            When(estado='Gastado', then=3),
            When(estado='Cancelado', then=4),
            default=5,
            output_field=IntegerField(),
        )

        # Ordenar los bonos de cantidad por estado y fecha de caducidad descendente
        bonos_cantidad = bonos_cantidad.annotate(
            estado_order=estado_order
        ).order_by('estado_order', '-fecha_caducidad')

        # Ordenar los bonos de fecha por estado y fecha de caducidad descendente
        bonos_fecha = bonos_fecha.annotate(
            estado_order=estado_order
        ).order_by('estado_order', '-fecha_caducidad')

        context = {
            'bonos_cantidad': bonos_cantidad,
            'bonos_fecha': bonos_fecha,
            'search': search,
            'ver_gastados': ver_gastados,
        }
        return render(request, 'bonos/bono_usuario_list.html', context)

    
@method_decorator(login_required(login_url=reverse_lazy('login')), name='dispatch')
class BonoRequestView(View):
    def get(self, request, *args, **kwargs):
        form = BonoRequestForm(user=request.user)
        return render(request, 'bonos/bono_request_form.html', {'form': form})

    def post(self, request, *args, **kwargs):
        form = BonoRequestForm(request.POST, user=request.user)
        if form.is_valid():
            bono = form.save(commit=False)
            bono.user = request.user
            bono.estado = 'Pedido'
            bono.save()
            return redirect('mis_bonos')  # Redirige a la lista de bonos del usuario
        return render(request, 'bonos/bono_request_form.html', {'form': form})
    

class BonoFechaRequestView(View):
    def get(self, request, *args, **kwargs):
        form = BonoFechaRequestForm(user=request.user)
        return render(request, 'bonos/bono_fecha_request.html', {'form': form})

    def post(self, request, *args, **kwargs):
        form = BonoFechaRequestForm(request.POST, user=request.user)
        if form.is_valid():
            bono = form.save(commit=False)
            bono.user = request.user
            bono.estado = 'Pedido'
            bono.save()
            return redirect('mis_bonos')  # Redirigir a una vista que liste los bonos
        return render(request, 'bonos/bono_fecha_request.html', {'form': form})
    
@login_required
def lista_instalaciones_reservas(request):
    user = request.user
    comunidades_usuario = Comunidad.objects.filter(comunidadusuariover__usuario=user).distinct()

    # 1. Instalaciones que requieren bono
    instalaciones_con_bonos = Instalaciones.objects.filter(
        comunidad__in=comunidades_usuario,
        es_reservable_con_bonos=True
    )

    bonos_cantidad_ids = BonoCantidad.objects.filter(
        user=user, estado='Activo', activado=True
    ).values_list('instalacion_id', flat=True)

    bonos_fecha_ids = BonoFecha.objects.filter(
        user=user, estado='Activo', activado=True
    ).values_list('instalacion_id', flat=True)

    instalaciones_usuario_bonos = instalaciones_con_bonos.filter(
        Q(id__in=bonos_cantidad_ids) | Q(id__in=bonos_fecha_ids)
    )

    # 2. Instalaciones gratuitas (sin bono)
    instalaciones_sin_bonos = Instalaciones.objects.filter(
        comunidad__in=comunidades_usuario,
        es_reservable_sin_bonos=True
    )

    # Combinar ambas
    instalaciones = instalaciones_usuario_bonos.union(instalaciones_sin_bonos)

    # Reservas futuras
    hoy = date.today()

    reservas = Evento.objects.filter(
        usuario=user,
        fecha_inicio__date__gte=hoy
    ).order_by('fecha_inicio')

    return render(request, 'reservas/lista_instalaciones.html', {
        'instalaciones': instalaciones,
        'reservas': reservas
    })

def to_str(t):
    return t.strftime('%H:%M') if t else None
    
@login_required
def calendario_instalacion_frontend(request, instalacion_id):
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

    return render(request, 'reservas/calendario_instalacion.html', {
        'instalacion': instalacion,
        'horarios_json': json.dumps(horarios),
        'max_reservas_dia': instalacion.max_dias_reserva_usuario or 0,
    })

@login_required
@require_POST
def crear_evento_frontend(request):
    data = json.loads(request.body)
    titulo = data.get('title')
    fecha_inicio = parse_datetime(data.get('start'))
    fecha_fin = parse_datetime(data.get('end'))
    instalacion_id = data.get('instalacion_id')
    usuario = request.user

    instalacion = get_object_or_404(Instalaciones, id=instalacion_id)


    fecha_inicio = parse_datetime(data.get('start'))
    fecha_fin = parse_datetime(data.get('end'))

    # Convertir a naive si vienen como aware (por ejemplo desde JS en ISO format con 'Z')
    if fecha_inicio and fecha_inicio.tzinfo is not None:
        fecha_inicio = fecha_inicio.replace(tzinfo=None)

    if fecha_fin and fecha_fin.tzinfo is not None:
        fecha_fin = fecha_fin.replace(tzinfo=None)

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


    # Validación: máximo reservas por día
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
                'message': f'Has alcanzado el máximo de {max_por_dia} reservas para este día. Ya tienes reservas a las: {horas}.'
            }, status=400)

    # Lógica diferenciada según tipo de instalación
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
                    'message': 'No tienes bonos activos suficientes para reservar esta instalación.'
                }, status=400)

    # Para instalaciones sin bonos no se aplica lógica de bonos

    Evento.objects.create(
        titulo=titulo,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        usuario=usuario,
        instalaciones=instalacion
    )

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
def eventos_json_frontend(request, instalacion_id):
    eventos = Evento.objects.filter(instalaciones_id=instalacion_id)
    data = [{
        'id': e.id,
        'title': e.titulo,
        'start': e.fecha_inicio.isoformat(),
        'end': e.fecha_fin.isoformat(),
        'usuario_id': e.usuario_id 
    } for e in eventos]
    return JsonResponse(data, safe=False)




@login_required
@require_http_methods(["DELETE"])
def eliminar_evento_frontend(request, evento_id):
    evento = get_object_or_404(Evento, id=evento_id)
    usuario = evento.usuario

    ahora = timezone.now()
    inicio = evento.fecha_inicio

    # Si la actividad ya ha empezado => no se puede borrar
    if ahora >= inicio:
        return JsonResponse(
            {'success': False, 'message': 'No puedes eliminar una reserva que ya ha comenzado.'},
            status=400
        )

    # Tiempo (en segundos) que falta para el inicio
    segundos_para_inicio = (inicio - ahora).total_seconds()

    # Si faltan menos de 30 minutos => no se puede borrar (salvo admin)
    if segundos_para_inicio <= 30 * 60 and segundos_para_inicio > 0:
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

from django.core.mail import EmailMultiAlternatives

def send_mail(self, subject_template_name, email_template_name,
              context, from_email, to_email, html_email_template_name=None):
    # Renderizar asunto sin saltos de línea
    subject = render_to_string(subject_template_name, context).strip()

    # Renderizar texto plano (fallback)
    text_content = render_to_string("contrasenya/password_reset_email.txt", context)

    # Renderizar HTML
    html_content = render_to_string(email_template_name, context)

    # Crear el objeto email con ambos cuerpos
    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=from_email,
        to=[to_email],
    )

    # Adjuntar la versión HTML
    email.attach_alternative(html_content, "text/html")

    # Enviar
    email.send()



from django.core.mail import EmailMultiAlternatives
from django.template.loader import get_template, render_to_string
from django.conf import settings

def send_html_email(subject, to_email, html_template, context, text_template=None):
    html_content = render_to_string(html_template, context)
    text_content = render_to_string(text_template, context) if text_template else 'Este es el respaldo en texto plano.'

    email = EmailMultiAlternatives(subject, text_content, settings.EMAIL_HOST_USER, [to_email])
    email.attach_alternative(html_content, 'text/html')
    email.send()

from django.contrib.auth.views import PasswordResetView
from django.urls import reverse_lazy
from django.template.loader import render_to_string

class MiPasswordResetView(PasswordResetView):
    template_name = 'contrasenya/restablecer_contrasena.html'
    html_email_template_name = 'contrasenya/password_reset_email.html'
    subject_template_name = 'contrasenya/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')
    from_email = 'avisos@controlacceso.es'

    def send_mail(self, subject_template_name, email_template_name,
                  context, from_email, to_email, html_email_template_name=None):
        # Renderizar el asunto
        subject = render_to_string(subject_template_name, context).strip()

        # Usar función reutilizable
        send_html_email(
            subject=subject,
            to_email=to_email,
            html_template=html_email_template_name,  # <- aquí lo importante
            context=context,
            text_template='contrasenya/password_reset_email.txt'  # fallback opcional
        )

    def get_initial(self):
        initial = super().get_initial()
        user = self.request.user
        if user.is_authenticated and user.email:
            initial['email'] = user.email
        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx['sin_email'] = user.is_authenticated and not user.email
        return ctx

    
