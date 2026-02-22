from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        import sys
        if 'runserver' in sys.argv:
            from core.scheduler import start_scheduler
            start_scheduler()
