
import os
from pathlib import Path
from django.conf import settings

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-c3_j6vrjcelqpe(s)mion2p*hm#ka02^5hmzbh#wew(jrkpwda'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['localhost','127.0.0.1','control.gesalma.com', 'gesalma.com']


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'core',
    'frontend',
]

AUTHENTICATION_BACKENDS = [
    'core.backends.ClienteBackend',
    'django.contrib.auth.backends.ModelBackend',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'gesalma.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'gesalma.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': BASE_DIR / 'db.sqlite3',
#     }
# }


# DATABASES = {

#     'default': {

#         'ENGINE': 'django.db.backends.mysql',

#         'NAME': 'gesalma',

#         'USER': 'gesalma',

#         'PASSWORD': 'newci123',

#         'HOST': '192.168.0.19',

#         'PORT': '3306',

#         'OPTIONS': {

#             'charset': 'utf8',

#         },

#     }

# }

# DATABASES = {

#     'default': {

#         'ENGINE': 'django.db.backends.mysql',

#         'NAME': 'einatel',

#         'USER': 'gesalma',

#         'PASSWORD': 'newci123',

#         'HOST': '192.168.0.19',

#         'PORT': '3306',

#         'OPTIONS': {

#             'charset': 'utf8',

#         },

#     }

# }

DATABASES = {

    'default': {

        'ENGINE': 'django.db.backends.mysql',

        'NAME': 'einatel',

        'USER': 'gesalma',

        'PASSWORD': 'newci123',

        'HOST': 'einatelgps.com',

        'PORT': '3396',

        'OPTIONS': {

            'charset': 'utf8',

        },

    }

}




# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.mysql',
#         'NAME': 'gesalma',
#         'USER': 'AdBDCtrlEnt',
#         'PASSWORD': 'N81$4mc5z',
#         'HOST': 'localhost',
#         'PORT': '3306',
#     }
# }
# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles') 
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')] 



MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

LANGUAGE_CODE = 'es'
USE_L10N = True

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'profile'
LOGOUT_REDIRECT_URL = 'login'


# Si deseas, puedes definir una ruta para tus facturas
FACTURAS_PDF_ROOT = os.path.join(settings.BASE_DIR, 'facturas')

# Default primary key field type
# https://docs.djangoproject.com/en/5.1/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = '6i-misdns.net'  # Cambia esto según el servidor de correo que uses
EMAIL_PORT = 25
EMAIL_USE_TLS = False
EMAIL_HOST_USER = 'control@controlinformatico.com'  # Reemplaza con tu dirección de correo
EMAIL_HOST_PASSWORD = 'Newci724@Enter'  

# Configuración adicional de correo electrónico
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
