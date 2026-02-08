"""
Middleware do app core.
"""

from django.shortcuts import redirect
from django.urls import reverse


class TenantMiddleware:
    """
    Middleware para multi-tenancy.
    Garante que usuários só acessam dados da sua escola.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # URLs públicas que não precisam de escola
        public_urls = [
            reverse('login'),
            '/admin/',
            '/api/',
        ]
        
        # Verificar se é URL pública
        is_public = any(request.path.startswith(url) for url in public_urls)
        
        if not is_public and request.user.is_authenticated:
            # Superusuários podem acessar sem escola
            if not request.user.is_superuser and not request.user.escola:
                # Redirecionar para página de erro ou configuração
                if request.path != reverse('perfil'):
                    return redirect('perfil')
        
        response = self.get_response(request)
        return response


class LogAtividadeMiddleware:
    """
    Middleware para registrar atividades de usuários.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Log de atividades pode ser implementado aqui
        # para ações específicas como POST, PUT, DELETE
        
        return response


def get_client_ip(request):
    """Obtém o endereço IP do cliente."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
