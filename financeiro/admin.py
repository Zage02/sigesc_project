# -*- coding: utf-8 -*-
"""
Admin do Módulo Financeiro
Sistema de Gestão Escolar - Angola
"""

from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin

from .models import (
    TipoReceita, TabelaPropina, Propina, TaxaExtra, Cobranca,
    FormaPagamento, Pagamento, PagamentoPropina, PagamentoCobranca,
    DescontoAluno, ContaReceber, CaixaDiario
)


# ============== RESOURCES PARA IMPORT/EXPORT ==============

class TabelaPropinaResource(resources.ModelResource):
    class Meta:
        model = TabelaPropina
        fields = ('id', 'escola__nome', 'classe__nome', 'ano_letivo__ano',
                  'valor_matricula', 'valor_propina', 'valor_material', 'valor_uniforme')


class PropinaResource(resources.ModelResource):
    class Meta:
        model = Propina
        fields = ('id', 'matricula__aluno__nome_completo', 'matricula__turma__nome',
                  'mes', 'ano', 'valor', 'desconto', 'multa', 'valor_final', 'pago')


class PagamentoResource(resources.ModelResource):
    class Meta:
        model = Pagamento
        fields = ('id', 'numero_recibo', 'aluno__nome_completo',
                  'valor_pago', 'forma_pagamento__nome', 'data_pagamento', 'confirmado')


# ============== ADMINS ==============

@admin.register(TipoReceita)
class TipoReceitaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'ativo']
    list_filter = ['ativo']
    search_fields = ['codigo', 'nome']


@admin.register(TabelaPropina)
class TabelaPropinaAdmin(ImportExportModelAdmin):
    resource_class = TabelaPropinaResource
    list_display = ['escola', 'classe', 'ano_letivo', 'valor_matricula', 
                    'valor_propina', 'valor_material', 'valor_uniforme']
    list_filter = ['escola', 'ano_letivo', 'classe']
    search_fields = ['escola__nome', 'classe__nome']
    raw_id_fields = ['escola', 'classe', 'ano_letivo']


@admin.register(Propina)
class PropinaAdmin(ImportExportModelAdmin):
    resource_class = PropinaResource
    list_display = ['matricula', 'mes', 'ano', 'valor', 'desconto', 
                    'multa', 'valor_final', 'data_vencimento', 'pago']
    list_filter = ['pago', 'mes', 'ano', 'matricula__turma__classe']
    search_fields = ['matricula__aluno__nome_completo']
    raw_id_fields = ['matricula']
    date_hierarchy = 'data_vencimento'
    
    fieldsets = (
        ('Aluno', {
            'fields': ('escola', 'matricula',)
        }),
        ('Período', {
            'fields': ('mes', 'ano', 'data_vencimento')
        }),
        ('Valores', {
            'fields': ('valor', 'desconto', 'multa', 'valor_final')
        }),
        ('Status', {
            'fields': ('pago', 'data_pagamento', 'observacao')
        }),
    )
    readonly_fields = ['valor_final']


@admin.register(TaxaExtra)
class TaxaExtraAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'valor', 'escola', 'ativo']
    list_filter = ['escola', 'ativo']
    search_fields = ['codigo', 'nome']


@admin.register(Cobranca)
class CobrancaAdmin(admin.ModelAdmin):
    list_display = ['aluno', 'tipo_receita', 'descricao', 'valor', 'data_vencimento', 'pago']
    list_filter = ['pago', 'tipo_receita']
    search_fields = ['aluno__nome_completo', 'descricao']
    raw_id_fields = ['aluno', 'taxa']
    date_hierarchy = 'data_vencimento'


@admin.register(FormaPagamento)
class FormaPagamentoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'taxa_transacao', 'requer_comprovativo', 'ativo']
    list_filter = ['escola', 'ativo', 'requer_comprovativo']
    search_fields = ['codigo', 'nome']


@admin.register(Pagamento)
class PagamentoAdmin(ImportExportModelAdmin):
    resource_class = PagamentoResource
    list_display = ['numero_recibo', 'aluno', 'valor_pago', 'forma_pagamento',
                    'data_pagamento', 'recebido_por', 'confirmado', 'cancelado']
    list_filter = ['confirmado', 'cancelado', 'forma_pagamento', 'data_pagamento']
    search_fields = ['numero_recibo', 'aluno__nome_completo', 'referencia_pagamento']
    raw_id_fields = ['aluno', 'recebido_por']
    date_hierarchy = 'data_pagamento'
    readonly_fields = ['numero_recibo']
    
    fieldsets = (
        ('Identificação', {
            'fields': ('numero_recibo', 'escola', 'aluno')
        }),
        ('Pagamento', {
            'fields': ('valor_pago', 'troco', 'forma_pagamento', 'referencia_pagamento', 'comprovativo')
        }),
        ('Registro', {
            'fields': ('data_pagamento', 'recebido_por')
        }),
        ('Status', {
            'fields': ('confirmado', 'cancelado', 'motivo_cancelamento', 'observacao')
        }),
    )


@admin.register(PagamentoPropina)
class PagamentoPropinaAdmin(admin.ModelAdmin):
    list_display = ['pagamento', 'propina', 'valor']
    raw_id_fields = ['pagamento', 'propina']


@admin.register(PagamentoCobranca)
class PagamentoCobrancaAdmin(admin.ModelAdmin):
    list_display = ['pagamento', 'cobranca', 'valor']
    raw_id_fields = ['pagamento', 'cobranca']


@admin.register(DescontoAluno)
class DescontoAlunoAdmin(admin.ModelAdmin):
    list_display = ['aluno', 'nome', 'tipo', 'valor',
                    'data_inicio', 'data_fim', 'ativo']
    list_filter = ['tipo', 'ativo']
    search_fields = ['aluno__nome_completo', 'motivo']
    raw_id_fields = ['aluno']


@admin.register(ContaReceber)
class ContaReceberAdmin(admin.ModelAdmin):
    list_display = ['aluno', 'descricao', 'valor', 'valor_recebido', 
                    'data_vencimento', 'quitada']
    list_filter = ['quitada', 'data_vencimento']
    search_fields = ['aluno__nome_completo', 'descricao']
    raw_id_fields = ['aluno', 'propina', 'cobranca']
    date_hierarchy = 'data_vencimento'


@admin.register(CaixaDiario)
class CaixaDiarioAdmin(admin.ModelAdmin):
    list_display = ['data', 'escola', 'saldo_inicial', 'total_entradas', 
                    'total_saidas', 'saldo_final', 'aberto']
    list_filter = ['escola', 'aberto']
    date_hierarchy = 'data'
    raw_id_fields = ['escola', 'aberto_por', 'fechado_por']
    
    fieldsets = (
        ('Identificação', {
            'fields': ('escola', 'data')
        }),
        ('Saldos', {
            'fields': ('saldo_inicial', 'total_entradas', 'total_saidas', 'saldo_final')
        }),
        ('Abertura/Fechamento', {
            'fields': ('aberto', 'aberto_por', 'fechado_por', 'data_fechamento')
        }),
        ('Observações', {
            'fields': ('observacao',)
        }),
    )
    readonly_fields = ['total_entradas', 'total_saidas', 'saldo_final']
