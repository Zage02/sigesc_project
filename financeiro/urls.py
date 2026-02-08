# -*- coding: utf-8 -*-
"""
URLs do Módulo Financeiro
Sistema de Gestão Escolar - Angola
"""

from django.urls import path
from . import views

app_name = 'financeiro'

urlpatterns = [
    # Dashboard
    path('', views.DashboardFinanceiroView.as_view(), name='dashboard'),
    
    # Tabela de Propinas
    path('tabela-propinas/', views.TabelaPropinaListView.as_view(), name='tabela_propina_list'),
    path('tabela-propinas/nova/', views.TabelaPropinaCreateView.as_view(), name='tabela_propina_create'),
    path('tabela-propinas/<int:pk>/editar/', views.TabelaPropinaUpdateView.as_view(), name='tabela_propina_update'),
    
    # Propinas
    path('propinas/', views.PropinaListView.as_view(), name='propina_list'),
    path('propinas/<int:pk>/', views.PropinaDetailView.as_view(), name='propina_detail'),
    path('propinas/gerar/', views.gerar_propinas, name='propina_gerar'),
    path('propinas/aplicar-multa/', views.aplicar_multa_atraso, name='propina_aplicar_multa'),
    
    # Pagamentos
    path('pagamentos/', views.PagamentoListView.as_view(), name='pagamento_list'),
    path('pagamentos/novo/', views.PagamentoCreateView.as_view(), name='pagamento_create'),
    path('pagamentos/<int:pk>/', views.PagamentoDetailView.as_view(), name='pagamento_detail'),
    path('pagamentos/<int:pk>/recibo/', views.imprimir_recibo, name='pagamento_recibo'),
    path('pagamentos/<int:pk>/confirmar/', views.confirmar_pagamento, name='pagamento_confirmar'),
    path('pagamentos/<int:pk>/cancelar/', views.cancelar_pagamento, name='pagamento_cancelar'),
    
    # Caixa Diário
    path('caixa/', views.CaixaDiarioListView.as_view(), name='caixa_list'),
    path('caixa/abrir/', views.abrir_caixa, name='caixa_abrir'),
    path('caixa/<int:pk>/', views.CaixaDiarioDetailView.as_view(), name='caixa_detail'),
    path('caixa/<int:pk>/fechar/', views.fechar_caixa, name='caixa_fechar'),
    
    # Taxas Extras
    path('taxas/', views.TaxaExtraListView.as_view(), name='taxa_extra_list'),
    path('taxas/nova/', views.TaxaExtraCreateView.as_view(), name='taxa_extra_create'),
    
    # Cobranças
    path('cobrancas/', views.CobrancaListView.as_view(), name='cobranca_list'),
    path('cobrancas/nova/', views.CobrancaCreateView.as_view(), name='cobranca_create'),
    
    # Descontos
    path('descontos/', views.DescontoAlunoListView.as_view(), name='desconto_list'),
    path('descontos/novo/', views.DescontoAlunoCreateView.as_view(), name='desconto_create'),
    
    # Relatórios
    path('relatorios/propinas/', views.relatorio_propinas, name='relatorio_propinas'),
    path('relatorios/recebimentos/', views.relatorio_recebimentos, name='relatorio_recebimentos'),
    path('relatorios/inadimplencia/', views.relatorio_inadimplencia, name='relatorio_inadimplencia'),
    
    # API AJAX
    path('api/propinas-aluno/', views.buscar_propinas_aluno, name='api_propinas_aluno'),
    path('api/calcular-total/', views.calcular_total_pagamento, name='api_calcular_total'),
]
