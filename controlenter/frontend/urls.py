from django.urls import path
from . import views
from .views import *
from django.contrib.auth import views as auth_views


urlpatterns = [
    path('perfil/', UserProfileView.as_view(), name='user_profile'),


    path('mis-llaves/', LlavesUsuarioView.as_view(), name='mis_llaves'),
    path('llave/<str:pk>/historico-master/', LlaveHistoricoMasterView.as_view(), name='llave_historico_master'),

    path('puerta/<int:pk>/link-apertura/', views.LinkAperturaView.as_view(), name='link_apertura'),
    
    path('generar-link-apertura/<int:pk>/', views.crear_link_apertura, name='crear_link_apertura'),
    path('usar-link/', views.usar_link_apertura, name='usar_link_apertura'),
    path('puertas/enlace-expirado/<str:token>/', views.enlace_expirado, name='enlace_expirado'),
    path('eliminar-link/<int:pk>/', views.eliminar_link_apertura, name='eliminar_link_apertura'),

    path('activar_llave/<int:pk>/', views.activar_llave, name='activar_llave'),
    path('desactivar_llave/<int:pk>/', views.desactivar_llave, name='desactivar_llave'),

    path('vivienda/<str:vivienda_id>/usuarios/', ver_usuarios_vivienda, name='ver_usuarios_vivienda'),
    path('usuario/<int:usuario_id>/llaves/', ver_llaves_usuario, name='ver_llaves_usuario'),


    path('mis-viviendas/', ViviendasUsuarioView.as_view(), name='mis_viviendas'),
    path('mis-bonos/', BonoUsuarioListView.as_view(), name='mis_bonos'),
    path('bonos/crear/', BonoRequestView.as_view(), name='bono_request'),
    path('bono-fecha-request/', BonoFechaRequestView.as_view(), name='bono_fecha_request'),

    path('reservas/', views.lista_instalaciones_reservas, name='lista_instalaciones_reservas'),
    path('reservas/<int:instalacion_id>/calendario/', views.calendario_instalacion_frontend, name='calendario_instalacion'),

    path('eventos-crear/', views.crear_evento_frontend, name='crear_evento'),
    path('eventos-json/<int:instalacion_id>/', views.eventos_json_frontend, name='eventos_json'),
    path('eventos-eliminar/<int:evento_id>/', views.eliminar_evento_frontend, name='eliminar_evento'),

    path('ajax/ver-usuarios-vivienda/', ajax_ver_usuarios_vivienda, name='ajax_ver_usuarios_vivienda'),
    path('ajax/ver-llaves-usuario/', ajax_ver_llaves_usuario, name='ajax_ver_llaves_usuario'),


    path('cambiar-contrasena/', auth_views.PasswordChangeView.as_view(template_name='contrasenya/cambiar_contrasena.html'), name='password_change'),
    path('cambiar-contrasena/hecho/', auth_views.PasswordChangeDoneView.as_view(template_name='contrasenya/cambiar_contrasena_done.html'), name='password_change_done'),
    path('restablecer-contrasena/', MiPasswordResetView.as_view(), name='password_reset'),
    path('restablecer-contrasena/done/', auth_views.PasswordResetDoneView.as_view(template_name='contrasenya/restablecer_contrasena_done.html'), name='password_reset_done'),
    path('restablecer-contrasena/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='contrasenya/restablecer_contrasena_confirm.html'), name='password_reset_confirm'),
    path('restablecer-contrasena/completado/', auth_views.PasswordResetCompleteView.as_view(template_name='contrasenya/restablecer_contrasena_complete.html'), name='password_reset_complete'),
]
