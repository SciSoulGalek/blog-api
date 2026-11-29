import os

from settings.conf import BLOG_ENV_ID

os.environ.setdefault('DJANGO_SETTINGS_MODULE', f'settings.env.{BLOG_ENV_ID}')

from .celery import app as celery_app

__all__ = ('celery_app',)