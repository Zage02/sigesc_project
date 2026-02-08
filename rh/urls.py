# -*- coding: utf-8 -*-
"""
URLs do módulo de Recursos Humanos
Sistema de Gestão Escolar - Angola
"""

from django.urls import path
from . import views

app_name = 'rh'

urlpatterns = [
    # Dashboard RH
    path('', views.DashboardRHView.as_view(), name='dashboard'),
    
    # Departamentos
    path('departamentos/', views.DepartamentoListView.as_view(), name='departamento_list'),
    path('departamentos/criar/', views.DepartamentoCreateView.as_view(), name='departamento_create'),
    path('departamentos/<int:pk>/editar/', views.DepartamentoUpdateView.as_view(), name='departamento_update'),
    
    # Cargos
    path('cargos/', views.CargoListView.as_view(), name='cargo_list'),
    path('cargos/criar/', views.CargoCreateView.as_view(), name='cargo_create'),
    path('cargos/<int:pk>/editar/', views.CargoUpdateView.as_view(), name='cargo_update'),
    
    # Funcionários
    path('funcionarios/', views.FuncionarioListView.as_view(), name='funcionario_list'),
    path('funcionarios/criar/', views.FuncionarioCreateView.as_view(), name='funcionario_create'),
    path('funcionarios/<int:pk>/', views.FuncionarioDetailView.as_view(), name='funcionario_detail'),
    path('funcionarios/<int:pk>/editar/', views.FuncionarioUpdateView.as_view(), name='funcionario_update'),
    
    # Contratos
    path('funcionarios/<int:funcionario_id>/contratos/criar/', views.contrato_create, name='contrato_create'),
    path('contratos/<int:pk>/editar/', views.contrato_update, name='contrato_update'),
    
    # Folha de Pagamento
    path('folha-pagamento/', views.FolhaPagamentoListView.as_view(), name='folha_list'),
    path('folha-pagamento/criar/', views.FolhaPagamentoCreateView.as_view(), name='folha_create'),
    path('folha-pagamento/<int:pk>/', views.FolhaPagamentoDetailView.as_view(), name='folha_detail'),
    path('folha-pagamento/<int:pk>/gerar-itens/', views.gerar_itens_folha, name='folha_gerar_itens'),
    path('folha-pagamento/<int:pk>/calcular/', views.calcular_folha, name='folha_calcular'),
    path('folha-pagamento/<int:pk>/aprovar/', views.aprovar_folha, name='folha_aprovar'),
    path('folha-pagamento/<int:pk>/pagar/', views.pagar_folha, name='folha_pagar'),
    path('folha-pagamento/item/<int:pk>/editar/', views.editar_item_folha, name='item_folha_edit'),
    
    # Férias
    path('ferias/', views.FeriasListView.as_view(), name='ferias_list'),
    path('ferias/criar/', views.FeriasCreateView.as_view(), name='ferias_create'),
    path('ferias/<int:pk>/aprovar/', views.aprovar_ferias, name='ferias_aprovar'),
    path('ferias/<int:pk>/rejeitar/', views.rejeitar_ferias, name='ferias_rejeitar'),
    
    # Faltas
    path('faltas/', views.FaltaListView.as_view(), name='falta_list'),
    path('faltas/criar/', views.FaltaCreateView.as_view(), name='falta_create'),
    
    # Registro de Ponto
    path('ponto/', views.RegistroPontoListView.as_view(), name='ponto_list'),
    path('ponto/registrar/', views.registrar_ponto, name='ponto_registrar'),
    
    # Avisos/Advertências
    path('avisos/', views.AvisoListView.as_view(), name='aviso_list'),
    path('avisos/criar/', views.AvisoCreateView.as_view(), name='aviso_create'),
    
    # Tabela IRT
    path('tabela-irt/', views.TabelaIRTListView.as_view(), name='tabela_irt_list'),
    path('tabela-irt/', views.TabelaIRTListView.as_view(), name='tabela_irt'),  # Alias
    path('tabela-irt/criar-2024/', views.criar_tabela_irt_2024, name='tabela_irt_criar_2024'),
    
    # Configurações
    path('configuracoes/', views.configuracao_rh, name='configuracao'),
    
    # Relatórios
    path('relatorios/funcionarios/', views.RelatorioFuncionariosView.as_view(), name='relatorio_funcionarios'),
    path('relatorios/folha-pagamento/', views.RelatorioFolhaPagamentoView.as_view(), name='relatorio_folha'),
    
    # APIs JSON
    path('api/calcular-irt/', views.api_calcular_irt, name='api_calcular_irt'),
]
