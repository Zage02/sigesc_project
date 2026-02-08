"""
Configuração do app core.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'
    verbose_name = 'Core - Sistema Base'
    
    def ready(self):
        # Importar signals quando o app estiver pronto
        pass
