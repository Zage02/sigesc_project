# -*- coding: utf-8 -*-
"""
URLs do Módulo de Contabilidade
Sistema de Gestão Escolar - Angola
"""

from django.urls import path
from . import views

app_name = 'contabilidade'

urlpatterns = [
    # Dashboard
    path('', views.DashboardContabilidadeView.as_view(), name='dashboard'),
    
    # Plano de Contas
    path('contas/', views.PlanoContaListView.as_view(), name='plano_conta_list'),
    path('contas/nova/', views.PlanoContaCreateView.as_view(), name='plano_conta_create'),
    path('contas/<int:pk>/', views.PlanoContaDetailView.as_view(), name='plano_conta_detail'),
    path('contas/<int:pk>/editar/', views.PlanoContaUpdateView.as_view(), name='plano_conta_update'),
    
    # Centro de Custo
    path('centros-custo/', views.CentroCustoListView.as_view(), name='centro_custo_list'),
    path('centros-custo/novo/', views.CentroCustoCreateView.as_view(), name='centro_custo_create'),
    path('centros-custo/<int:pk>/editar/', views.CentroCustoUpdateView.as_view(), name='centro_custo_update'),
    
    # Exercício Fiscal
    path('exercicios/', views.ExercicioFiscalListView.as_view(), name='exercicio_list'),
    path('exercicios/novo/', views.ExercicioFiscalCreateView.as_view(), name='exercicio_create'),
    path('exercicios/<int:pk>/', views.ExercicioFiscalDetailView.as_view(), name='exercicio_detail'),
    path('exercicios/<int:pk>/gerar-periodos/', views.gerar_periodos_exercicio, name='gerar_periodos'),
    
    # Lançamentos
    path('lancamentos/', views.LancamentoListView.as_view(), name='lancamento_list'),
    path('lancamentos/novo/', views.LancamentoCreateView.as_view(), name='lancamento_create'),
    path('lancamentos/<int:pk>/', views.LancamentoDetailView.as_view(), name='lancamento_detail'),
    path('lancamentos/<int:pk>/editar/', views.LancamentoUpdateView.as_view(), name='lancamento_update'),
    path('lancamentos/<int:pk>/confirmar/', views.confirmar_lancamento, name='lancamento_confirmar'),
    path('lancamentos/<int:pk>/estornar/', views.estornar_lancamento, name='lancamento_estornar'),
    
    # Relatórios
    path('relatorios/balancete/', views.BalanceteView.as_view(), name='balancete'),
    path('relatorios/dre/', views.DREView.as_view(), name='dre'),
    path('relatorios/balanco/', views.BalancoPatrimonialView.as_view(), name='balanco'),
    path('relatorios/razao/', views.RazaoAnaliticoView.as_view(), name='razao'),
    path('relatorios/diario/', views.LivroDiarioView.as_view(), name='diario'),
    
    # Configuração
    path('configuracao/', views.configuracao_contabil, name='configuracao'),
    
    # APIs
    path('api/contas/', views.api_contas_json, name='api_contas'),
    path('api/contas/<int:pk>/saldo/', views.api_saldo_conta, name='api_saldo_conta'),
]
