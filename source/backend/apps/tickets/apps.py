from django.apps import AppConfig


class TicketsConfig(AppConfig):
    name = "apps.tickets"

    def ready(self):
        from . import activity, signals  # noqa: F401 (register audit and background handlers)
