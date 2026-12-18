from pathlib import Path

from decouple import Csv, config

from .base import *

D0EBUG = config("DEBUG", cast=bool, default=False)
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
