"""
URL configuration for escola_saas project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Apps principais
    path('', include('apps.core.urls')),
    path('pedagogico/', include('apps.pedagogico.urls')),
    path('financeiro/', include('apps.financeiro.urls')),
    path('contabilidade/', include('apps.contabilidade.urls')),
    path('rh/', include('apps.rh.urls')),
    
    # API
    path('api/', include('apps.api.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

# Servir media files em desenvolvimento
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Customizar admin
admin.site.site_header = 'Sistema de Gestão Escolar - Angola'
admin.site.site_title = 'Admin Escola'
admin.site.index_title = 'Painel de Administração'
