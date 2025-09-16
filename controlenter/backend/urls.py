from django.urls import path
from . import views                    
from .views import *
from django.urls import path, include

urlpatterns = [
    path('panel/', views.panel, name="panel"),

    # path('usuarios/', UsuarioListView.as_view(), name='usuario_list'),
    # path('usuarios/create/', UsuarioCreateView.as_view(), name='usuario_create'),
    # path('usuarios/<int:pk>/update/', UsuarioUpdateView.as_view(), name='usuario_update'),
    # path('usuarios/<int:pk>/delete/', UsuarioDeleteView.as_view(), name='usuario_delete'),

    path('dispositivos/', DispositivosListView.as_view(), name='dispositivo_list'),
    path('dispositivos/create/', DispositivosCreateView.as_view(), name='dispositivo_create'),
    path('dispositivos/<str:pk>/update/', DispositivosUpdateView.as_view(), name='dispositivo_update'),
    path('dispositivos/<str:pk>/delete/', DispositivosDeleteView.as_view(), name='dispositivo_delete'),

    path('puertas/', PuertasListView.as_view(), name='puertas_list'),
    path('puertas/create/', PuertasCreateView.as_view(), name='puertas_create'),
    path('puertas/<str:pk>/update/', PuertasUpdateView.as_view(), name='puertas_update'),
    path('puertas/<str:pk>/delete/', PuertasDeleteView.as_view(), name='puertas_delete'),
    path('puertas/historico/', PuertaHistoricoListView.as_view(), name='puertas_historico_list'),

    # path('puertasbloques/', PuertasBloquesListView.as_view(), name='puertasbloques_list'),
    # path('puertasbloques/create/', PuertasBloquesCreateView.as_view(), name='puertasbloques_create'),
    # path('puertasbloques/<int:pk>/update/', PuertasBloquesUpdateView.as_view(), name='puertasbloques_update'),
    # path('puertasbloques/<int:pk>/delete/', PuertasBloquesDeleteView.as_view(), name='puertasbloques_delete'),

    path('puertas/<str:pk>/historico/', PuertaHistoricoDetailView.as_view(), name='puerta_historico'),


    path('bloques/', BloqueListView.as_view(), name='bloque_list'),
    path('bloques/create/', BloqueCreateView.as_view(), name='bloque_create'),
    path('bloques/<str:pk>/update/', BloqueUpdateView.as_view(), name='bloque_update'),
    path('bloques/<str:pk>/delete/', BloqueDeleteView.as_view(), name='bloque_delete'),

    path('comunidades/', ComunidadListView.as_view(), name='comunidad_list'),
    path('comunidades/create/', ComunidadCreateView.as_view(), name='comunidad_create'),
    path('comunidades/<str:pk>/update/', ComunidadUpdateView.as_view(), name='comunidad_update'),
    path('comunidades/<str:pk>/delete/', ComunidadDeleteView.as_view(), name='comunidad_delete'),

    path('comunidadusuariov/', ComunidadUsuarioVerListView.as_view(), name='comunidadusuariov_list'),
    path('comunidadusuariov/create/', ComunidadUsuarioVerCreateView.as_view(), name='comunidadusuariov_create'),
    path('comunidadusuariov/update/<str:pk>/', ComunidadUsuarioVerUpdateView.as_view(), name='comunidadusuariov_update'),
    path('comunidadusuariov/<str:pk>/eliminar/<str:user_id>/', ComunidadUsuarioVerDeleteView.as_view(), name='comunidadusuariov_delete'),

    path('zonas/', ZonaListView.as_view(), name='zona_list'),
    path('zonas/create/', ZonaCreateView.as_view(), name='zona_create'),
    path('zonas/<str:pk>/update/', ZonaUpdateView.as_view(), name='zona_update'),
    path('zonas/<str:pk>/delete/', ZonaDeleteView.as_view(), name='zona_delete'),

    path('llaves/', LlavesListView.as_view(), name='llaves_list'),
    path('llaves/nueva/', LlavesCreateView.as_view(), name='llaves_create'),
    path('llaves/<str:pk>/editar/', LlavesUpdateView.as_view(), name='llaves_update'),
    path('llaves/<str:pk>/eliminar/', LlaveSoftDeleteView.as_view(), name='llaves_delete'),



    path('llave/<str:pk>/historico/', LlaveHistoricoDetailView.as_view(), name='llave_historico_list'),
    path('buscar-llave/', BuscarLlaveView.as_view(), name='buscar_llave'),
    path('llaves/bulk-delete/', views.llaves_bulk_delete, name='llaves_bulk_delete'),
    path('usuarios/<int:user_id>/llaves/', LlavesUsuarioListView.as_view(), name='llaves_usuario'),

    path('usuarios/<int:user_id>/llaves/<int:pk>/activar/', activar_llave_backend, name='activar_llave_backend'),
    path('usuarios/<int:user_id>/llaves/<int:pk>/desactivar/', desactivar_llave_backend, name='desactivar_llave_backend'),



    path('llaves/<int:pk>/activar/', activar_llave_sin_usuario, name='activar_llave_sin_usuario'),
    path('llaves/<int:pk>/desactivar/', desactivar_llave_sin_usuario, name='desactivar_llave_sin_usuario'),

    
    path('permisos/', PermisosListView.as_view(), name='permisos_list'),
    path('permisos/nuevo/', PermisosCreateView.as_view(), name='permisos_create'),
    path('permisos/<str:pk>/editar/', PermisosUpdateView.as_view(), name='permisos_update'),
    path('permisos/<str:pk>/eliminar/', PermisosDeleteView.as_view(), name='permisos_delete'),

    path('viviendas/', ViviendaListView.as_view(), name='vivienda_list'),
    path('viviendas/nueva/', ViviendaCreateView.as_view(), name='vivienda_create'),
    path('viviendas/<str:pk>/editar/', ViviendaUpdateView.as_view(), name='vivienda_update'),
    path('viviendas/<str:pk>/eliminar/', ViviendaDeleteView.as_view(), name='vivienda_delete'),

    path('viviendausuarios/', ViviendaUsuarioListView.as_view(), name='viviendausuario_list'),
    path('viviendausuarios/nueva/', ViviendaUsuarioCreateView.as_view(), name='viviendausuario_create'),
    path('viviendausuarios/<str:pk>/editar/', ViviendaUsuarioUpdateView.as_view(), name='viviendausuario_update'),
    path('viviendausuarios/<str:pk>/eliminar/', ViviendaUsuarioDeleteView.as_view(), name='viviendausuario_delete'),


    path('users/', UserListView.as_view(), name='user_list'),
    path('user/<int:user_id>/profile/create/', UserProfileCreateView.as_view(), name='user_profile_create'),
    path('users/nuevo/', UserCreateView.as_view(), name='user_create'),
    path('users/<str:pk>/editar/', UserUpdateView.as_view(), name='user_update'),
    path('users/<str:pk>/eliminar/', UserDeleteView.as_view(), name='user_delete'),
    path('users/<int:user_id>/copy/', views.user_copy_view, name='user_copy'),
    path('users/<int:user_id>/move/', views.user_move_view, name='user_move'),

    path('horarios/', views.HorariosListView.as_view(), name='horarios_list'),
    path('horarios/create/', views.HorariosCreateView.as_view(), name='horarios_create'),
    path('horarios/<int:pk>/update/', views.HorariosUpdateView.as_view(), name='horarios_update'),
    path('horarios/delete/<int:pk>/', HorariosDeleteView.as_view(), name='horarios_delete'),

    path('horarios/<int:pk>/horarios_secundarios/', Horarios2ListView.as_view(), name='horarios2_list'),
    path('horarios/<int:padre_pk>/horarios_secundarios/crear/', Horarios2CreateView.as_view(), name='horario2_create'),
    path('horarios_secundarios/<int:pk>/editar/', Horarios2UpdateView.as_view(), name='horario2_update'),
    path('horarios_secundarios/<int:pk>/eliminar/', Horarios2DeleteView.as_view(), name='horario2_delete'),


    path('apertura-pin-horarios/', views.AperturaPinHorarioListView.as_view(), name='AperturaPinHorario_list'),
    path('apertura-pin-horarios/create/', views.AperturaPinHorarioCreateView.as_view(), name='AperturaPinHorario_create'),
    path('apertura-pin-horarios/<int:pk>/update/', views.AperturaPinHorarioUpdateView.as_view(), name='AperturaPinHorario_update'),
    path('apertura_pin_horarios/<int:pk>/delete/', AperturaPinHorarioDeleteView.as_view(), name='AperturaPinHorario_delete'),


    path('peticiones/', PeticionesListView.as_view(), name='peticiones_list'),
    path('peticiones/create/', PeticionesCreateView.as_view(), name='peticiones_create'),
    path('peticiones/update/<int:pk>/', PeticionesUpdateView.as_view(), name='peticiones_update'),
    path('peticiones/delete/<int:pk>/', PeticionesDeleteView.as_view(), name='peticiones_delete'),


    # URLs para TipoHistorico
    path('tipo-historico/', TipoHistoricoListView.as_view(), name='tipohistorico_list'),
    path('tipo-historico/create/', TipoHistoricoCreateView.as_view(), name='tipohistorico_create'),
    path('tipo-historico/update/<pk>/', TipoHistoricoUpdateView.as_view(), name='tipohistorico_update'),
    path('tipo-historico/delete/<pk>/', TipoHistoricoDeleteView.as_view(), name='tipohistorico_delete'),

    # URLs para Historico
    path('historico/', HistoricoListView.as_view(), name='historico_list'),
    path('historico/create/', HistoricoCreateView.as_view(), name='historico_create'),
    path('historico/update/<pk>/', HistoricoUpdateView.as_view(), name='historico_update'),
    path('historico/delete/<pk>/', HistoricoDeleteView.as_view(), name='historico_delete'),
    path('historico/<int:pk>/ver/', HistoricoDetailView.as_view(), name='historico_detail'),


   # URLs para PermisosTiposUsuarios
    path('permisos_tipousuario/', PermisosTiposUsuariosListView.as_view(), name='permisos_tipousuario_list'),
    path('permisos_tipousuario/crear/', PermisosTiposUsuariosCreateView.as_view(), name='permisos_tipousuario_create'),
    path('permisos_tipousuario/<int:pk>/editar/', PermisosTiposUsuariosUpdateView.as_view(), name='permisos_tipousuario_update'),
    path('permisos_tipousuario/<int:pk>/eliminar/', PermisosTiposUsuariosDeleteView.as_view(), name='permisos_tipousuario_delete'),

    # URLs para TipoUsuario
    path('tipo_usuario/', TipoUsuarioListView.as_view(), name='tipo_usuario_list'),
    path('tipo_usuario/crear/', TipoUsuarioCreateView.as_view(), name='tipo_usuario_create'),
    path('tipo_usuario/<str:pk>/editar/', TipoUsuarioUpdateView.as_view(), name='tipo_usuario_update'),
    path('tipo_usuario/delete/<int:pk>/', TipoUsuarioDeleteView.as_view(), name='tipo_usuario_delete'),

    path('instalaciones/', InstalacionesListView.as_view(), name='instalaciones_list'),
    path('instalaciones/create/', InstalacionesCreateView.as_view(), name='instalaciones_create'),
    path('instalaciones/update/<int:pk>/', InstalacionesUpdateView.as_view(), name='instalaciones_update'),
    path('instalaciones/delete/<int:pk>/', InstalacionesDeleteView.as_view(), name='instalaciones_delete'),

    path('bonos/', BonoCantidadListView.as_view(), name='bono_list'),
    path('bonos/create/', BonoCantidadCreateView.as_view(), name='bono_create'),
    path('bonos/update/<int:pk>/', BonoCantidadUpdateView.as_view(), name='bono_update'),
    path('bonos/delete/<int:pk>/', BonoCantidadDeleteView.as_view(), name='bono_delete'),


    path('bonos-fecha/', BonoFechaListView.as_view(), name='bono_fecha_list'),
    path('bonos-fecha/crear/', BonoFechaCreateView.as_view(), name='bono_fecha_create'),
    path('bonos-fecha/editar/<int:pk>/', BonoFechaUpdateView.as_view(), name='bono_fecha_update'),
    path('bonos-fecha/eliminar/<int:pk>/', BonoFechaDeleteView.as_view(), name='bono_fecha_delete'),

    
    path('verificar_bono_fecha/', views.verificar_bono_fecha, name='verificar_bono_fecha'),

    path('verificar_bono_cantidad/', views.verificar_bono_cantidad, name='verificar_bono_cantidad'),

    
    path('permisos/llaves/', PermisosIntalacionesLlavesListView.as_view(), name='permisos_llaves_list'),
    path('permisos/llaves/create/', PermisosIntalacionesLlavesCreateView.as_view(), name='permisos_llaves_create'),
    path('permisos/llaves/<int:pk>/update/', PermisosIntalacionesLlavesUpdateView.as_view(), name='permisos_llaves_update'),
    path('permisos/llaves/<int:pk>/delete/', PermisosIntalacionesLlavesDeleteView.as_view(), name='permisos_llaves_delete'),

    path('permisos/tipo-usuarios/', PermisosIntalacionesTipoUsuariosListView.as_view(), name='permisos_tipo_usuarios_list'),
    path('permisos/tipo-usuarios/create/', PermisosIntalacionesTipoUsuariosCreateView.as_view(), name='permisos_tipo_usuarios_create'),
    path('permisos/tipo-usuarios/<int:pk>/update/', PermisosIntalacionesTipoUsuariosUpdateView.as_view(), name='permisos_tipo_usuarios_update'),
    path('permisos/tipo-usuarios/<int:pk>/delete/', PermisosIntalacionesTipoUsuariosDeleteView.as_view(), name='permisos_tipo_usuarios_delete'),

    path('get_bloques/', get_bloques, name='get_bloques'),
    path('get_viviendas/', get_viviendas, name='get_viviendas'),
    path('get_dispositivos/', get_dispositivos, name='get_dispositivos'),
    path('get_instalaciones/', get_instalaciones, name='get_instalaciones'),
    path('get_instalaciones_fecha/', get_instalaciones_fecha, name='get_instalaciones_fecha'),
    path('get_instalaciones_cantidad/', get_instalaciones_cantidad, name='get_instalaciones_cantidad'),

    path('vacaciones/', VacacionesListView.as_view(), name='vacaciones_list'),
    path('vacaciones/crear/', VacacionesCreateView.as_view(), name='vacaciones_create'),
    path('vacaciones/<int:pk>/editar/', VacacionesUpdateView.as_view(), name='vacaciones_update'),
    path('vacaciones/<int:pk>/eliminar/', VacacionesDeleteView.as_view(), name='vacaciones_delete'),

    path('reservas/', views.lista_instalaciones_reservas_backend, name='lista_instalaciones_reservas_backend'),
    path('reservas/<int:instalacion_id>/calendario/', views.calendario_instalacion_backend, name='calendario_instalacion_backend'),
    
    path('eventos-crear/', views.crear_evento, name='crear_evento'),
    path('eventos-json/<int:instalacion_id>/', views.eventos_json, name='eventos_json'),
    path('eventos-eliminar/<int:evento_id>/', views.eliminar_evento, name='eliminar_evento'),

    path('eliminar-link/<int:pk>/', views.eliminar_link_apertura_panel, name='eliminar_link_apertura_panel'),


    path('get_usuarios/', get_usuarios, name='get_usuarios'),
    path('get_tipos_usuario/', get_tipos_usuario, name='get_tipos_usuario'),
    path('get_tipo_usuario_defecto/', get_tipo_usuario_defecto, name='get_tipo_usuario_defecto'),
    path('get_tipos_usuario_comunidad/<int:comunidad_id>/', views.get_tipos_usuario_comunidad, name='get_tipos_usuario_comunidad'),

    path('get_horarios/', get_horarios, name='get_horarios'),

    path('get_horarios_simple/', get_horarios_simple, name='get_horarios_simple'),

    path('check-unique-apertura-pin/', check_unique_apertura_pin, name='check_unique_apertura_pin'),
    path('check_user_pin_exists/', views.check_user_pin_exists, name='check_user_pin_exists'),

    path('check_puerta_horario/', views.check_puerta_horario, name='check_puerta_horario'),
    path('check_permiso_exists/', views.check_permiso_exists, name='check_permiso_exists'),
    path('check_permiso_instalacion_exists/', views.check_permiso_instalacion_exists, name='check_permiso_instalacion_exists'),

    path('get_llaves/', get_llaves, name='get_llaves'),

    path('verificar_comunidades_usuario/<int:usuario_id>/', views.verificar_comunidades_usuario, name='verificar_comunidades_usuario'),

    path('dispositivos_por_comunidad/<int:comunidad_id>/', views.dispositivos_por_comunidad, name='dispositivos_por_comunidad'),
    path('ver_historico_dispositivo/<int:dispositivo_id>/', views.ver_historico_dispositivo, name='ver_historico_dispositivo'),
    path('crear_peticion_historico/<int:dispositivo_id>/', views.crear_peticion_historico, name='crear_peticion_historico'),

    # path('eliminar_permiso_tipo_usuario/<int:permiso_id>/', views.eliminar_permiso_tipo_usuario, name='eliminar_permiso_tipo_usuario'),

    # path('get_puertas', get_puertas, name='get_puertas'),

    path('get-tipos-usuario/', get_tipos_usuario, name='get_tipos_usuario'),

    path('verificar_puerta_instalacion/', views.verificar_puerta_instalacion, name='verificar_puerta_instalacion'),
    path('check-user-keys/<int:user_id>/', views.check_user_keys, name='check_user_keys'),


    path('avisos/',       AvisoListView.as_view(),    name='aviso_list'),
    path('avisos/new/',   AvisoCreateView.as_view(),  name='aviso_create'),
    path('avisos/<int:pk>/edit/',   AvisoUpdateView.as_view(),  name='aviso_update'),
    path('avisos/<int:pk>/delete/', AvisoDeleteView.as_view(),  name='aviso_delete'),


    path('verificar_llaves_usuario/<int:usuario_id>/', views.verificar_llaves_usuario, name='verificar_llaves_usuario'),

    path('api/horarios2_intersecciones/', views.horarios2_intersecciones, name='horarios2_intersecciones'),


    path('codificarsha', views.codificar_password, name='codificar_password'),

    path('get_puertas/', views.get_puertas, name='get_puertas'),

    path('puertas/apertura/<int:puerta_id>/', views.apertura_puerta_backend, name='puerta_apertura_backend'),

    path('dispositivo/historico/<int:dispositivo_id>/', views.crear_peticion_historico_lista, name='crear_peticion_historico_lista'),
    
]
