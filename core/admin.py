"""
Configuração do admin para o app core.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from import_export.admin import ImportExportModelAdmin
from .models import (
    Provincia, Municipio, Escola, Usuario, AnoLetivo, 
    Trimestre, ConfiguracaoSistema, LogAtividade
)


@admin.register(Provincia)
class ProvinciaAdmin(ImportExportModelAdmin):
    list_display = ['codigo', 'nome']
    search_fields = ['nome', 'codigo']
    ordering = ['nome']


@admin.register(Municipio)
class MunicipioAdmin(ImportExportModelAdmin):
    list_display = ['nome', 'provincia']
    list_filter = ['provincia']
    search_fields = ['nome']
    ordering = ['provincia', 'nome']


@admin.register(Escola)
class EscolaAdmin(ImportExportModelAdmin):
    list_display = ['nome', 'tipo', 'nivel_ensino', 'provincia', 'municipio', 'plano', 'ativo']
    list_filter = ['tipo', 'nivel_ensino', 'provincia', 'plano', 'ativo']
    search_fields = ['nome', 'nif', 'codigo_med']
    readonly_fields = ['id', 'criado_em', 'atualizado_em']
    
    fieldsets = (
        ('Identificação', {
            'fields': ('nome', 'nome_curto', 'codigo_med', 'nif', 'logo')
        }),
        ('Classificação', {
            'fields': ('tipo', 'nivel_ensino')
        }),
        ('Localização', {
            'fields': ('provincia', 'municipio', 'endereco')
        }),
        ('Contactos', {
            'fields': ('telefone', 'telefone_alternativo', 'email', 'website')
        }),
        ('Plano SaaS', {
            'fields': ('plano', 'limite_alunos', 'data_expiracao')
        }),
        ('Configurações Pedagógicas', {
            'fields': ('nota_minima_aprovacao',)
        }),
        ('Sistema', {
            'fields': ('ativo', 'id', 'criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ['email', 'nome_completo', 'tipo', 'escola', 'is_active']
    list_filter = ['tipo', 'escola', 'is_active', 'is_staff']
    search_fields = ['email', 'nome_completo', 'bilhete_identidade']
    ordering = ['nome_completo']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informações Pessoais', {
            'fields': ('nome_completo', 'genero', 'data_nascimento', 
                      'bilhete_identidade', 'telefone', 'endereco', 'foto')
        }),
        ('Vínculo', {
            'fields': ('escola', 'tipo')
        }),
        ('Permissões', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Datas Importantes', {
            'fields': ('last_login', 'date_joined')
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nome_completo', 'tipo', 'escola', 'password1', 'password2'),
        }),
    )


@admin.register(AnoLetivo)
class AnoLetivoAdmin(admin.ModelAdmin):
    list_display = ['ano', 'escola', 'data_inicio', 'data_fim', 'atual', 'ativo']
    list_filter = ['escola', 'atual', 'ativo']
    search_fields = ['ano', 'escola__nome']
    ordering = ['-ano']


@admin.register(Trimestre)
class TrimestreAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'ano_letivo', 'data_inicio', 'data_fim', 'encerrado']
    list_filter = ['ano_letivo__escola', 'numero', 'encerrado']
    ordering = ['ano_letivo', 'numero']


@admin.register(ConfiguracaoSistema)
class ConfiguracaoSistemaAdmin(admin.ModelAdmin):
    list_display = ['escola', 'nota_maxima', 'nota_minima', 'dia_vencimento_propina']
    list_filter = ['escola']


@admin.register(LogAtividade)
class LogAtividadeAdmin(admin.ModelAdmin):
    list_display = ['criado_em', 'usuario', 'escola', 'acao', 'modelo']
    list_filter = ['acao', 'modelo', 'escola', 'criado_em']
    search_fields = ['usuario__nome_completo', 'objeto_id']
    readonly_fields = ['usuario', 'escola', 'acao', 'modelo', 'objeto_id', 
                      'dados_anteriores', 'dados_novos', 'ip', 'criado_em']
    ordering = ['-criado_em']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
