from pathlib import Path
import os
from dotenv import load_dotenv
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-secret-key-change-me")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",

    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",

    "core.apps.CoreConfig",
    "widget_tweaks",
]

SITE_ID = 2


MIDDLEWARE = [
    "core.middleware.ProfileCompletionMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "kitapalem.urls"



TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.nav_counts",
            ],
        },
    },
]

WSGI_APPLICATION = "kitapalem.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "kitapalem"),
        "USER": os.environ.get("POSTGRES_USER", "postgres"),
        "PASSWORD": "25893010",
        "HOST": os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "core.validators.KZUserAttributeSimilarityValidator",
    },
    {
        "NAME": "core.validators.KZMinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {
        "NAME": "core.validators.KZCommonPasswordValidator",
    },
    {
        "NAME": "core.validators.KZNumericPasswordValidator",
    },
]


LANGUAGE_CODE = "ru"

LANGUAGES = [
    ("ru", "Русский"),
    ("kk", "Қазақша"),
]

TIME_ZONE = "Asia/Almaty"

USE_I18N = True
USE_TZ = True

LOCALE_PATHS = [BASE_DIR / "locale"]


STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "core.User"

LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = True
ACCOUNT_AUTHENTICATION_METHOD = "username_email"
ACCOUNT_EMAIL_VERIFICATION = "none"

SOCIALACCOUNT_LOGIN_ON_GET = True

ACCOUNT_FORMS = {
    "signup": "core.forms.CustomSignupForm",
}


DEFAULT_COMMUNITY_RULES = """1) Уважайте участников и их мнения.
2) Без спама, рекламы и оскорблений.
3) Обмен — по договоренности, соблюдайте честность и подтверждайте статус.
4) Не публикуйте личные данные других пользователей.
"""

ASSISTANT_PROMPT = (
    "Ты — ассистент сайта KitapAlem. "
    "Помогаешь пользователям отвечать на вопросы о книгах, жанрах, обмене и работе сообществ. "
    "Отвечай кратко и по делу."
)
