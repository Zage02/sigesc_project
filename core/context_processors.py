"""
Context processors do app core.
"""

from django.conf import settings
from .models import AnoLetivo


def escola_context(request):
    """
    Adiciona informações da escola ao contexto de todos os templates.
    """
    context = {
        'CURRENCY_CODE': settings.CURRENCY_CODE,
        'CURRENCY_SYMBOL': settings.CURRENCY_SYMBOL,
    }
    
    if request.user.is_authenticated and request.user.escola:
        escola = request.user.escola
        context['escola'] = escola
        context['ano_letivo_atual'] = AnoLetivo.objects.filter(
            escola=escola, atual=True
        ).first()
    
    return context
