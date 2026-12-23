from django.apps import AppConfig


class AppClassesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app_classes'

    def ready(self):
        import app_classes.signals
