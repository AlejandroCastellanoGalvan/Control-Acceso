from django.urls import path
from . import views
from .views import login_user, logout_user
from django.urls import path, include


urlpatterns = [
    path('frontend/', include('frontend.urls')),


    path('', views.home, name='home'),


    path('login/', login_user, name='login'),
    path('logout/', logout_user, name='logout'),
]
