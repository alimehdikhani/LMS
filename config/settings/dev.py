from pathlib import Path

from decouple import Csv, config

from .base import *

DEBUG = config("DEBUG", cast=bool, default=True)
ALLOWED_HOSTS += ["127.0.0.1", "localhost"]


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "lms_daneshkhar",
        "USER": "postgres",
        "PASSWORD": "alimeh77",
        "HOST": "localhost",
        "PORT": "5432",
    }
}
