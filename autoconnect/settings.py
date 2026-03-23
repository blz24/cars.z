import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-your-secret-key-change-in-production'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['*']

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party apps
    'crispy_forms',
    'crispy_bootstrap5',
    
    # Local apps
    'accounts.apps.AccountsConfig',
    'cars.apps.CarsConfig',
    'mechanics.apps.MechanicsConfig',
    'spareparts.apps.SparepartsConfig',
    'messaging.apps.MessagingConfig',
    'payments.apps.PaymentsConfig',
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

ROOT_URLCONF = 'autoconnect.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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

WSGI_APPLICATION = 'autoconnect.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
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
LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Crispy Forms
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# Login URLs
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'home'

# -----------------------------------------------------------------------------
# Daraja (M-Pesa) STK Push Settings
# -----------------------------------------------------------------------------
# Fill these in using your Daraja developer credentials.
# Daraja will call your callback URL with the STK Push result.
#
# TIP: For local development you usually need an HTTPS tunnel (e.g. ngrok)
# so Daraja can reach your callback URL.

DARAJA_ENVIRONMENT = 'sandbox'  # 'sandbox' or 'production'

# Sandbox/production base URLs (usually no need to change)
DARAJA_SANDBOX_BASE_URL = 'https://sandbox.safaricom.co.ke'
DARAJA_PRODUCTION_BASE_URL = 'https://api.safaricom.co.ke'

# Credentials from Daraja -> My Apps
DARAJA_CONSUMER_KEY = ''
DARAJA_CONSUMER_SECRET = ''
DARAJA_PASSKEY = ''
DARAJA_SHORTCODE = ''  # e.g. 174379 (sandbox example)

# Where Daraja should POST callback payloads after STK push completion
DARAJA_CALLBACK_URL = ''  # e.g. 'https://your-domain.com/payments/daraja/callback/'

# Typical values:
# - 'CustomerBuyGoodsOnline' (common for e-commerce STK push)
# - 'CustomerPayBillOnline' (use PayBill integration)
DARAJA_TRANSACTION_TYPE = 'CustomerBuyGoodsOnline'
