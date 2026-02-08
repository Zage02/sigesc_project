# -*- coding: utf-8 -*-
"""
URLs da API REST
Sistema de Gestão Escolar - Angola
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

from . import views

app_name = 'api'

# Router para ViewSets
router = DefaultRouter()

# Core
router.register(r'escolas', views.EscolaViewSet, basename='escola')
router.register(r'usuarios', views.UsuarioViewSet, basename='usuario')
router.register(r'anos-letivos', views.AnoLetivoViewSet, basename='ano-letivo')
router.register(r'trimestres', views.TrimestreViewSet, basename='trimestre')
router.register(r'provincias', views.ProvinciaViewSet, basename='provincia')
router.register(r'municipios', views.MunicipioViewSet, basename='municipio')

# Pedagógico
router.register(r'niveis-ensino', views.NivelEnsinoViewSet, basename='nivel-ensino')
router.register(r'classes', views.ClasseViewSet, basename='classe')
router.register(r'disciplinas', views.DisciplinaViewSet, basename='disciplina')
router.register(r'turnos', views.TurnoViewSet, basename='turno')
router.register(r'salas', views.SalaViewSet, basename='sala')
router.register(r'turmas', views.TurmaViewSet, basename='turma')
router.register(r'alunos', views.AlunoViewSet, basename='aluno')
router.register(r'matriculas', views.MatriculaViewSet, basename='matricula')
router.register(r'avaliacoes', views.AvaliacaoViewSet, basename='avaliacao')
router.register(r'notas', views.NotaViewSet, basename='nota')
router.register(r'medias-trimestrais', views.MediaTrimestralViewSet, basename='media-trimestral')
router.register(r'medias-finais', views.MediaFinalViewSet, basename='media-final')
router.register(r'presencas', views.PresencaViewSet, basename='presenca')

# Financeiro
router.register(r'tipos-receita', views.TipoReceitaViewSet, basename='tipo-receita')
router.register(r'tabelas-propina', views.TabelaPropinaViewSet, basename='tabela-propina')
router.register(r'propinas', views.PropinaViewSet, basename='propina')
router.register(r'pagamentos', views.PagamentoViewSet, basename='pagamento')
router.register(r'caixas-diarios', views.CaixaDiarioViewSet, basename='caixa-diario')

# Contabilidade
router.register(r'plano-contas', views.PlanoContaViewSet, basename='plano-conta')
router.register(r'centros-custo', views.CentroCustoViewSet, basename='centro-custo')
router.register(r'exercicios-fiscais', views.ExercicioFiscalViewSet, basename='exercicio-fiscal')
router.register(r'lancamentos', views.LancamentoViewSet, basename='lancamento')

# RH
router.register(r'departamentos', views.DepartamentoViewSet, basename='departamento')
router.register(r'cargos', views.CargoViewSet, basename='cargo')
router.register(r'tabela-irt', views.TabelaIRTViewSet, basename='tabela-irt')
router.register(r'funcionarios', views.FuncionarioViewSet, basename='funcionario')
router.register(r'contratos', views.ContratoViewSet, basename='contrato')
router.register(r'folhas-pagamento', views.FolhaPagamentoViewSet, basename='folha-pagamento')
router.register(r'ferias', views.FeriasViewSet, basename='ferias')
router.register(r'faltas', views.FaltaViewSet, basename='falta')
router.register(r'registros-ponto', views.RegistroPontoViewSet, basename='registro-ponto')
router.register(r'avisos', views.AvisoViewSet, basename='aviso')

urlpatterns = [
    # JWT Authentication
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    
    # Autenticação customizada
    path('auth/login/', views.CustomTokenObtainPairView.as_view(), name='api-login'),
    path('auth/logout/', views.LogoutView.as_view(), name='api-logout'),
    path('auth/me/', views.MeView.as_view(), name='api-me'),
    path('auth/change-password/', views.ChangePasswordView.as_view(), name='api-change-password'),
    
    # Router URLs (ViewSets)
    path('', include(router.urls)),
]
