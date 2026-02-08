"""
URLs do app core.
"""

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Dashboard
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # Autenticação
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('perfil/', views.perfil_view, name='perfil'),
    
    # Escola
    path('escola/', views.EscolaDetailView.as_view(), name='escola_detail'),
    path('escola/editar/', views.EscolaUpdateView.as_view(), name='escola_update'),
    
    # Configurações (view única com abas)
    path('configuracoes/', views.ConfiguracaoView.as_view(), name='configuracao'),
    path('configuracoes/', views.ConfiguracaoView.as_view(), name='configuracoes'),  # Alias
    
    # Anos Letivos
    path('anos-letivos/', views.AnoLetivoListView.as_view(), name='ano_letivo_list'),
    path('anos-letivos/novo/', views.AnoLetivoCreateView.as_view(), name='ano_letivo_create'),
    
    # Usuários
    path('usuarios/', views.UsuarioListView.as_view(), name='usuario_list'),
    path('usuarios/novo/', views.UsuarioCreateView.as_view(), name='usuario_create'),
    
    # Relatórios
    path('relatorios/', views.RelatorioGeralView.as_view(), name='relatorios'),
]
