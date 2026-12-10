from .base import *

SECRET_KEY = "django-insecure-automated-testing-only"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}