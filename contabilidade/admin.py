# -*- coding: utf-8 -*-
"""
Admin do Módulo de Contabilidade
Sistema de Gestão Escolar - Angola
"""

from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from import_export import resources

from .models import (
    ClasseConta, GrupoConta, PlanoConta, CentroCusto,
    ExercicioFiscal, PeriodoContabil, TipoDocumento,
    Lancamento, LancamentoItem, SaldoConta,
    LancamentoModelo, LancamentoModeloItem, ConfiguracaoContabil
)


# =============================================================================
# Resources para Import/Export
# =============================================================================

class ClasseContaResource(resources.ModelResource):
    class Meta:
        model = ClasseConta
        fields = ('codigo', 'nome', 'descricao')


class PlanoContaResource(resources.ModelResource):
    class Meta:
        model = PlanoConta
        fields = ('codigo', 'nome', 'natureza', 'tipo', 'aceita_lancamento', 'ativo')


class CentroCustoResource(resources.ModelResource):
    class Meta:
        model = CentroCusto
        fields = ('codigo', 'nome', 'descricao', 'ativo')


# =============================================================================
# Admin Classes
# =============================================================================

@admin.register(ClasseConta)
class ClasseContaAdmin(ImportExportModelAdmin):
    resource_class = ClasseContaResource
    list_display = ['codigo', 'nome']
    search_fields = ['codigo', 'nome']
    ordering = ['codigo']


@admin.register(GrupoConta)
class GrupoContaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'classe']
    list_filter = ['classe']
    search_fields = ['codigo', 'nome']
    ordering = ['codigo']


@admin.register(PlanoConta)
class PlanoContaAdmin(ImportExportModelAdmin):
    resource_class = PlanoContaResource
    list_display = ['codigo', 'nome', 'natureza', 'tipo', 'aceita_lancamento', 'ativo', 'escola']
    list_filter = ['escola', 'natureza', 'tipo', 'ativo']
    search_fields = ['codigo', 'nome']
    ordering = ['escola', 'codigo']
    raw_id_fields = ['conta_pai', 'centro_custo']
    
    fieldsets = (
        ('Identificação', {
            'fields': ('escola', 'codigo', 'nome', 'descricao')
        }),
        ('Hierarquia', {
            'fields': ('conta_pai',)
        }),
        ('Classificação', {
            'fields': ('natureza', 'tipo', 'aceita_lancamento', 'ativo')
        }),
        ('Vinculações', {
            'fields': ('centro_custo', 'codigo_fiscal'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CentroCusto)
class CentroCustoAdmin(ImportExportModelAdmin):
    resource_class = CentroCustoResource
    list_display = ['codigo', 'nome', 'responsavel', 'ativo', 'escola']
    list_filter = ['escola', 'ativo']
    search_fields = ['codigo', 'nome']
    ordering = ['escola', 'codigo']
    raw_id_fields = ['responsavel']


@admin.register(ExercicioFiscal)
class ExercicioFiscalAdmin(admin.ModelAdmin):
    list_display = ['ano', 'data_inicio', 'data_fim', 'status', 'atual', 'escola']
    list_filter = ['escola', 'status', 'atual']
    ordering = ['escola', '-ano']


@admin.register(PeriodoContabil)
class PeriodoContabilAdmin(admin.ModelAdmin):
    list_display = ['nome', 'numero', 'data_inicio', 'data_fim', 'status', 'exercicio']
    list_filter = ['exercicio__escola', 'exercicio', 'status']
    ordering = ['exercicio', 'numero']


@admin.register(TipoDocumento)
class TipoDocumentoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'prefixo', 'proximo_numero', 'ativo', 'escola']
    list_filter = ['escola', 'ativo']
    search_fields = ['codigo', 'nome']
    ordering = ['escola', 'codigo']


class LancamentoItemInline(admin.TabularInline):
    model = LancamentoItem
    extra = 2
    raw_id_fields = ['conta', 'centro_custo']


@admin.register(Lancamento)
class LancamentoAdmin(admin.ModelAdmin):
    list_display = ['numero', 'data_lancamento', 'historico_resumido', 'total_debito', 
                   'total_credito', 'status', 'escola']
    list_filter = ['escola', 'status', 'periodo', 'tipo_documento']
    search_fields = ['numero', 'historico']
    ordering = ['-data_lancamento', '-numero']
    raw_id_fields = ['periodo', 'tipo_documento', 'criado_por']
    inlines = [LancamentoItemInline]
    date_hierarchy = 'data_lancamento'
    
    def historico_resumido(self, obj):
        return obj.historico[:50] + '...' if len(obj.historico) > 50 else obj.historico
    historico_resumido.short_description = 'Histórico'
    
    fieldsets = (
        ('Identificação', {
            'fields': ('escola', 'numero', 'tipo_documento', 'documento_referencia')
        }),
        ('Datas', {
            'fields': ('data_lancamento', 'data_competencia', 'periodo')
        }),
        ('Conteúdo', {
            'fields': ('historico', 'observacoes')
        }),
        ('Status', {
            'fields': ('status', 'total_debito', 'total_credito')
        }),
        ('Auditoria', {
            'fields': ('criado_por', 'data_criacao'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['numero', 'total_debito', 'total_credito', 'data_criacao']


@admin.register(LancamentoItem)
class LancamentoItemAdmin(admin.ModelAdmin):
    list_display = ['lancamento', 'conta', 'tipo', 'valor', 'centro_custo']
    list_filter = ['tipo', 'lancamento__escola']
    search_fields = ['conta__codigo', 'conta__nome', 'historico']
    raw_id_fields = ['lancamento', 'conta', 'centro_custo']


@admin.register(SaldoConta)
class SaldoContaAdmin(admin.ModelAdmin):
    list_display = ['conta', 'periodo', 'saldo_anterior', 'debitos', 'creditos', 'saldo_final']
    list_filter = ['periodo__exercicio__escola', 'periodo']
    raw_id_fields = ['conta', 'periodo']


class LancamentoModeloItemInline(admin.TabularInline):
    model = LancamentoModeloItem
    extra = 2
    raw_id_fields = ['conta']


@admin.register(LancamentoModelo)
class LancamentoModeloAdmin(admin.ModelAdmin):
    list_display = ['nome', 'tipo_documento', 'ativo', 'escola']
    list_filter = ['escola', 'ativo']
    search_fields = ['nome']
    inlines = [LancamentoModeloItemInline]


@admin.register(ConfiguracaoContabil)
class ConfiguracaoContabilAdmin(admin.ModelAdmin):
    list_display = ['escola', 'gerar_lancamento_automatico']
    raw_id_fields = [
        'conta_caixa', 'conta_banco', 'conta_propinas',
        'conta_receita_propinas', 'conta_salarios',
        'conta_despesa_salarios', 'conta_inss_pagar', 'conta_irt_pagar'
    ]
