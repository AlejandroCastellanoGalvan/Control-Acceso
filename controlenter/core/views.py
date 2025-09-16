# views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm, UpdateProfileForm, UsuarioLoginForm
from .models import Perfil
from backend .models import ViviendaUsuario
from django.shortcuts import render, get_object_or_404
from backend .models import UserProfile
from django.contrib.auth.models import AnonymousUser
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect

def acceso_staff_administrador_gestor_avanzado(user):
    return user.is_staff or user.is_superuser or (
        hasattr(user, 'userprofile') and 
        user.userprofile.nivel_usuario in ['Administrador', 'Gestor Avanzado', 'Gestor']
    )

@login_required
def home(request):
    # Asigna un valor por defecto para el tipo de usuario
    tipo_usuario = None
    
    # Verifica si el usuario está autenticado
    if not isinstance(request.user, AnonymousUser):
        try:
            # Intenta obtener el perfil del usuario
            user_profile = UserProfile.objects.get(user=request.user)
            tipo_usuario = user_profile.nivel_usuario
        except UserProfile.DoesNotExist:
            tipo_usuario = 'Usuario Desconocido'  # O cualquier valor por defecto

    context = {
        'tipo_usuario': tipo_usuario,
    }
    return render(request, 'home.html', context)


@csrf_protect
@never_cache
def login_user(request):
    if request.method == 'POST':
        form = UsuarioLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                # Si cumple tu función, al panel; si no, a home
                if acceso_staff_administrador_gestor_avanzado(user):
                    return redirect('comunidad_list')
                return redirect('home')
            else:
                messages.error(request, 'Nombre de usuario o contraseña incorrectos.')
    else:
        form = UsuarioLoginForm()
    return render(request, 'login.html', {'form': form})

@never_cache
def logout_user(request):
    logout(request)
    messages.success(request, 'Has cerrado sesión correctamente.')
    return redirect('home')

@login_required
def profile(request):
    user = request.user
    perfil = Perfil.objects.get(user=user.username)
    if perfil is None:
        messages.error(request, 'Perfil no encontrado.')
        return redirect('home')
    vivienda_usuario = ViviendaUsuario.objects.filter(usuario=user).first()
    context = {
        'perfil': perfil,
        'vivienda_usuario': vivienda_usuario,
    }
    return render(request, 'profile.html', context)


