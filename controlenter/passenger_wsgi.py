import sys
import os
from django.core.wsgi import get_wsgi_application

# Agregar el directorio del proyecto a la ruta
sys.path.append('/home/gesalmac/apps_python/controlacceso')

# Establecer el módulo de configuración de Django
os.environ['DJANGO_SETTINGS_MODULE'] = 'controlenter.settings'

# Crear la aplicación WSGI
application = get_wsgi_application()
