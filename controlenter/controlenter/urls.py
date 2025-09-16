from django.contrib import admin
from django.urls import path, include
from . import settings
from django.conf.urls.static import static
from core import views as core_views  # Importa las vistas de la aplicación core

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', core_views.home, name='home'),  # Dirige la raíz del sitio a la vista 'home'
    path('backend/', include('backend.urls')),
    path('', include('core.urls')),
    path('frontend/', include('frontend.urls')),

]


