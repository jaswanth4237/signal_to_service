from django.apps import AppConfig

class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'orders'

    def ready(self):
        pass
        # Intentionally removed to fulfill Phase 3 service layer refactoring
        # import orders.signals
