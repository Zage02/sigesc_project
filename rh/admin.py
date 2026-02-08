# -*- coding: utf-8 -*-
"""
Admin do módulo de Recursos Humanos
Sistema de Gestão Escolar - Angola
"""

from django.contrib import admin
from django.utils.html import format_html
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (
    Departamento, Cargo, TabelaIRT, Funcionario, Contrato,
    FolhaPagamento, ItemFolhaPagamento, TipoEvento, RegistroPonto,
    Ferias, Falta, Aviso, ConfiguracaoRH
)


# ============== Resources para Import/Export ==============

class DepartamentoResource(resources.ModelResource):
    class Meta:
        model = Departamento
        fields = ('id', 'nome', 'sigla', 'responsavel__nome_completo', 'ativo')
        export_order = fields


class CargoResource(resources.ModelResource):
    class Meta:
        model = Cargo
        fields = ('id', 'nome', 'nivel', 
                  'salario_base_minimo', 'salario_base_maximo', 'ativo')
        export_order = fields


class FuncionarioResource(resources.ModelResource):
    class Meta:
        model = Funcionario
        fields = ('id', 'numero_funcionario', 'nome_completo', 'bilhete_identidade', 'nif', 
                  'data_nascimento', 'genero', 'telefone', 'email',
                  'departamento__nome', 'cargo__nome', 'data_admissao', 'ativo')
        export_order = fields


class ContratoResource(resources.ModelResource):
    class Meta:
        model = Contrato
        fields = ('id', 'funcionario__nome_completo', 'tipo', 'data_inicio', 
                  'data_fim', 'salario_base', 'status')
        export_order = fields


class FolhaPagamentoResource(resources.ModelResource):
    class Meta:
        model = FolhaPagamento
        fields = ('id', 'referencia', 'mes', 'ano', 'total_bruto', 
                  'total_inss', 'total_irt', 'total_liquido', 'status')
        export_order = fields


class FeriasResource(resources.ModelResource):
    class Meta:
        model = Ferias
        fields = ('id', 'funcionario__nome_completo', 'data_inicio', 'data_fim',
                  'dias_totais', 'status')
        export_order = fields


class FaltaResource(resources.ModelResource):
    class Meta:
        model = Falta
        fields = ('id', 'funcionario__nome_completo', 'data', 'tipo', 'justificada', 'motivo')
        export_order = fields


# ============== Inlines ==============

class ContratoInline(admin.TabularInline):
    model = Contrato
    extra = 0
    fields = ('tipo', 'data_inicio', 'data_fim', 'salario_base', 'status')
    readonly_fields = ('status',)
    show_change_link = True


class ItemFolhaPagamentoInline(admin.TabularInline):
    model = ItemFolhaPagamento
    extra = 0
    fields = ('funcionario', 'salario_base', 'total_proventos', 
              'inss_funcionario', 'irt', 'total_descontos', 'salario_liquido')
    readonly_fields = ('total_proventos', 'total_descontos', 'salario_liquido')
    raw_id_fields = ('funcionario', 'contrato')


class FeriasInline(admin.TabularInline):
    model = Ferias
    extra = 0
    fields = ('data_inicio', 'data_fim', 'dias_totais', 'status')
    readonly_fields = ('dias_totais',)
    show_change_link = True


class FaltaInline(admin.TabularInline):
    model = Falta
    extra = 0
    fields = ('data', 'tipo', 'justificada', 'motivo')


class AvisoInline(admin.TabularInline):
    model = Aviso
    extra = 0
    fields = ('data', 'tipo', 'motivo')
    show_change_link = True


# ============== Model Admins ==============

@admin.register(Departamento)
class DepartamentoAdmin(ImportExportModelAdmin):
    resource_class = DepartamentoResource
    list_display = ('nome', 'sigla', 'responsavel', 'escola', 'ativo')
    list_filter = ('escola', 'ativo')
    search_fields = ('nome', 'sigla')
    raw_id_fields = ('responsavel',)
    ordering = ('nome',)


@admin.register(Cargo)
class CargoAdmin(ImportExportModelAdmin):
    resource_class = CargoResource
    list_display = ('nome', 'departamento', 'nivel', 
                    'faixa_salarial_display', 'ativo')
    list_filter = ('departamento', 'nivel', 'escola', 'ativo')
    search_fields = ('nome',)
    ordering = ('departamento', 'nivel', 'nome')
    
    fieldsets = (
        (None, {
            'fields': ('escola', 'nome', 'departamento', 'descricao')
        }),
        ('Nível e Remuneração', {
            'fields': ('nivel', 'salario_base_minimo', 'salario_base_maximo')
        }),
        ('Benefícios', {
            'fields': ('subsidio_alimentacao', 'subsidio_transporte', 
                       'outros_beneficios'),
            'classes': ('collapse',)
        }),
        ('Requisitos', {
            'fields': ('requisitos', 'ativo'),
            'classes': ('collapse',)
        }),
    )
    
    def faixa_salarial_display(self, obj):
        return f"Kz {obj.salario_base_minimo:,.2f} - {obj.salario_base_maximo:,.2f}"
    faixa_salarial_display.short_description = 'Faixa Salarial'


@admin.register(TabelaIRT)
class TabelaIRTAdmin(admin.ModelAdmin):
    list_display = ('escalao', 'limite_inferior_display', 'limite_superior_display', 
                    'taxa_display', 'parcela_abater_display', 'vigente')
    list_filter = ('vigente', 'ano_referencia')
    ordering = ('ano_referencia', 'escalao')
    
    fieldsets = (
        (None, {
            'fields': ('ano_referencia', 'escalao')
        }),
        ('Limites', {
            'fields': ('limite_inferior', 'limite_superior')
        }),
        ('Taxa e Parcela', {
            'fields': ('taxa', 'parcela_abater')
        }),
        ('Status', {
            'fields': ('vigente',)
        }),
    )
    
    def limite_inferior_display(self, obj):
        return f"Kz {obj.limite_inferior:,.2f}"
    limite_inferior_display.short_description = 'Limite Inferior'
    
    def limite_superior_display(self, obj):
        if obj.limite_superior:
            return f"Kz {obj.limite_superior:,.2f}"
        return "Sem limite"
    limite_superior_display.short_description = 'Limite Superior'
    
    def taxa_display(self, obj):
        return f"{obj.taxa}%"
    taxa_display.short_description = 'Taxa'
    
    def parcela_abater_display(self, obj):
        return f"Kz {obj.parcela_abater:,.2f}"
    parcela_abater_display.short_description = 'Parcela a Abater'


@admin.register(Funcionario)
class FuncionarioAdmin(ImportExportModelAdmin):
    resource_class = FuncionarioResource
    list_display = ('numero_funcionario', 'nome_completo', 'departamento', 'cargo', 
                    'data_admissao', 'ativo')
    list_filter = ('departamento', 'cargo', 'genero', 'estado_civil', 
                   'escola', 'ativo')
    search_fields = ('numero_funcionario', 'nome_completo', 'bilhete_identidade', 'nif', 'email')
    raw_id_fields = ('usuario',)
    date_hierarchy = 'data_admissao'
    ordering = ('nome_completo',)
    
    inlines = [ContratoInline, FeriasInline, FaltaInline, AvisoInline]
    
    fieldsets = (
        ('Identificação', {
            'fields': ('escola', 'numero_funcionario', 'nome_completo', 'foto', 'usuario')
        }),
        ('Dados Pessoais', {
            'fields': ('data_nascimento', 'genero', 'estado_civil', 
                       'nacionalidade', 'naturalidade')
        }),
        ('Documentos', {
            'fields': ('bilhete_identidade', 'data_emissao_bi', 'data_validade_bi',
                       'nif', 'numero_inss')
        }),
        ('Contactos', {
            'fields': ('telefone', 'telefone_alternativo', 'email', 'endereco')
        }),
        ('Vínculo', {
            'fields': ('departamento', 'cargo', 'data_admissao', 'data_demissao')
        }),
        ('Conta Bancária', {
            'fields': ('banco', 'iban', 'numero_conta'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
    )


@admin.register(Contrato)
class ContratoAdmin(ImportExportModelAdmin):
    resource_class = ContratoResource
    list_display = ('funcionario', 'tipo', 'data_inicio', 'data_fim', 
                    'salario_base_display', 'status')
    list_filter = ('tipo', 'status', 'escola')
    search_fields = ('funcionario__nome_completo', 'funcionario__numero_funcionario')
    raw_id_fields = ('funcionario',)
    date_hierarchy = 'data_inicio'
    ordering = ('-data_inicio',)
    
    fieldsets = (
        (None, {
            'fields': ('escola', 'funcionario', 'tipo')
        }),
        ('Período', {
            'fields': ('data_inicio', 'data_fim', 'periodo_experiencia')
        }),
        ('Remuneração', {
            'fields': ('salario_base', 'subsidio_alimentacao', 'subsidio_transporte',
                       'subsidio_comunicacao', 'outros_subsidios')
        }),
        ('Horário', {
            'fields': ('carga_horaria_semanal', 'turno')
        }),
        ('Status', {
            'fields': ('status', 'motivo_finalizacao')
        }),
    )
    
    def salario_base_display(self, obj):
        return f"Kz {obj.salario_base:,.2f}"
    salario_base_display.short_description = 'Salário Base'


@admin.register(FolhaPagamento)
class FolhaPagamentoAdmin(ImportExportModelAdmin):
    resource_class = FolhaPagamentoResource
    list_display = ('referencia', 'mes', 'ano', 'total_funcionarios',
                    'total_bruto_display', 'total_liquido_display', 'status')
    list_filter = ('status', 'ano', 'mes', 'escola')
    search_fields = ('referencia',)
    date_hierarchy = 'data_criacao'
    ordering = ('-ano', '-mes')
    
    inlines = [ItemFolhaPagamentoInline]
    
    fieldsets = (
        (None, {
            'fields': ('escola', 'referencia', 'mes', 'ano')
        }),
        ('Totais', {
            'fields': ('total_funcionarios', 'total_bruto', 'total_inss_funcionario',
                       'total_inss_empresa', 'total_irt', 'total_outros_descontos',
                       'total_liquido')
        }),
        ('Status', {
            'fields': ('status', 'data_calculo', 'data_aprovacao', 
                       'aprovado_por', 'data_pagamento')
        }),
        ('Observações', {
            'fields': ('observacoes',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('total_funcionarios', 'total_bruto', 'total_inss_funcionario',
                       'total_inss_empresa', 'total_irt', 'total_outros_descontos',
                       'total_liquido', 'data_calculo', 'data_aprovacao', 'data_pagamento')
    
    def total_bruto_display(self, obj):
        return f"Kz {obj.total_bruto:,.2f}"
    total_bruto_display.short_description = 'Total Bruto'
    
    def total_liquido_display(self, obj):
        return f"Kz {obj.total_liquido:,.2f}"
    total_liquido_display.short_description = 'Total Líquido'


@admin.register(ItemFolhaPagamento)
class ItemFolhaPagamentoAdmin(admin.ModelAdmin):
    list_display = ('folha', 'funcionario', 'salario_base_display', 
                    'total_proventos_display', 'total_descontos_display',
                    'salario_liquido_display')
    list_filter = ('folha__mes', 'folha__ano', 'folha__escola')
    search_fields = ('funcionario__nome_completo', 'funcionario__numero_funcionario')
    raw_id_fields = ('folha', 'funcionario', 'contrato')
    
    def salario_base_display(self, obj):
        return f"Kz {obj.salario_base:,.2f}"
    salario_base_display.short_description = 'Salário Base'
    
    def total_proventos_display(self, obj):
        return f"Kz {obj.total_proventos:,.2f}"
    total_proventos_display.short_description = 'Total Proventos'
    
    def total_descontos_display(self, obj):
        return f"Kz {obj.total_descontos:,.2f}"
    total_descontos_display.short_description = 'Total Descontos'
    
    def salario_liquido_display(self, obj):
        return f"Kz {obj.salario_liquido:,.2f}"
    salario_liquido_display.short_description = 'Salário Líquido'


@admin.register(TipoEvento)
class TipoEventoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'codigo', 'natureza', 'incide_inss', 
                    'incide_irt', 'ativo')
    list_filter = ('natureza', 'incide_inss', 'incide_irt', 'ativo')
    search_fields = ('nome', 'codigo')
    ordering = ('natureza', 'nome')


@admin.register(RegistroPonto)
class RegistroPontoAdmin(admin.ModelAdmin):
    list_display = ('funcionario', 'data', 'entrada', 'saida', 
                    'horas_trabalhadas', 'tipo_registro')
    list_filter = ('tipo_registro', 'data', 'escola')
    search_fields = ('funcionario__nome_completo', 'funcionario__numero_funcionario')
    raw_id_fields = ('funcionario',)
    date_hierarchy = 'data'
    ordering = ('-data', 'funcionario')
    
    def horas_trabalhadas(self, obj):
        if obj.entrada and obj.saida:
            from datetime import datetime, timedelta
            entrada = datetime.combine(obj.data, obj.entrada)
            saida = datetime.combine(obj.data, obj.saida)
            if saida < entrada:
                saida += timedelta(days=1)
            diferenca = saida - entrada
            horas = diferenca.seconds // 3600
            minutos = (diferenca.seconds % 3600) // 60
            return f"{horas}h{minutos:02d}m"
        return "-"
    horas_trabalhadas.short_description = 'Horas Trabalhadas'


@admin.register(Ferias)
class FeriasAdmin(ImportExportModelAdmin):
    resource_class = FeriasResource
    list_display = ('funcionario', 'data_inicio', 'data_fim', 'dias_totais',
                    'ano_referencia', 'status')
    list_filter = ('status', 'ano_referencia', 'escola')
    search_fields = ('funcionario__nome_completo', 'funcionario__numero_funcionario')
    raw_id_fields = ('funcionario', 'aprovado_por')
    date_hierarchy = 'data_inicio'
    ordering = ('-data_inicio',)
    
    fieldsets = (
        (None, {
            'fields': ('escola', 'funcionario', 'ano_referencia')
        }),
        ('Período', {
            'fields': ('data_inicio', 'data_fim', 'dias_totais', 'dias_gozados')
        }),
        ('Financeiro', {
            'fields': ('subsidio_ferias', 'antecipado')
        }),
        ('Status', {
            'fields': ('status', 'aprovado_por', 'data_aprovacao', 'observacoes')
        }),
    )


@admin.register(Falta)
class FaltaAdmin(ImportExportModelAdmin):
    resource_class = FaltaResource
    list_display = ('funcionario', 'data', 'tipo', 'justificada', 
                    'motivo_resumido', 'desconta_salario')
    list_filter = ('tipo', 'justificada', 'desconta_salario', 'escola')
    search_fields = ('funcionario__nome_completo', 'funcionario__numero_funcionario', 'motivo')
    raw_id_fields = ('funcionario',)
    date_hierarchy = 'data'
    ordering = ('-data',)
    
    def motivo_resumido(self, obj):
        if obj.motivo and len(obj.motivo) > 50:
            return obj.motivo[:50] + "..."
        return obj.motivo or "-"
    motivo_resumido.short_description = 'Motivo'


@admin.register(Aviso)
class AvisoAdmin(admin.ModelAdmin):
    list_display = ('funcionario', 'data', 'tipo', 'motivo_resumido', 
                    'aplicado_por')
    list_filter = ('tipo', 'data', 'escola')
    search_fields = ('funcionario__nome_completo', 'funcionario__numero_funcionario', 'motivo')
    raw_id_fields = ('funcionario', 'aplicado_por', 'testemunha1', 'testemunha2')
    date_hierarchy = 'data'
    ordering = ('-data',)
    
    def motivo_resumido(self, obj):
        if len(obj.motivo) > 50:
            return obj.motivo[:50] + "..."
        return obj.motivo
    motivo_resumido.short_description = 'Motivo'


@admin.register(ConfiguracaoRH)
class ConfiguracaoRHAdmin(admin.ModelAdmin):
    list_display = ('escola', 'hora_entrada_padrao', 'hora_saida_padrao',
                    'dias_ferias_anuais', 'percentual_subsidio_ferias')
    list_filter = ('escola',)
    
    fieldsets = (
        (None, {
            'fields': ('escola',)
        }),
        ('Horários', {
            'fields': ('hora_entrada_padrao', 'hora_saida_padrao',
                       'tolerancia_atraso', 'intervalo_almoco')
        }),
        ('Férias', {
            'fields': ('dias_ferias_anuais', 'meses_para_ferias', 
                       'percentual_subsidio_ferias')
        }),
        ('Encargos', {
            'fields': ('percentual_inss_funcionario', 'percentual_inss_empresa')
        }),
        ('Horas Extras', {
            'fields': ('percentual_hora_extra_normal', 'percentual_hora_extra_noturna',
                       'percentual_hora_extra_feriado')
        }),
        ('Descontos', {
            'fields': ('desconto_por_falta', 'desconto_por_atraso')
        }),
    )
