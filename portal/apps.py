from django.apps import AppConfig


class PortalConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "portal"
    verbose_name = "WorldLink Staff Portal"

    def ready(self):
        from . import signals  # noqa: F401
