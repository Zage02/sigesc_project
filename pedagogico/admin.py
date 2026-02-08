"""
Configuração do admin para o módulo pedagógico.
"""

from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import (
    NivelEnsino, Classe, Disciplina, CurriculoClasse, Turno, Sala,
    Turma, Aluno, Matricula, TurmaDisciplina, TipoAvaliacao,
    Avaliacao, Nota, MediaTrimestral, MediaFinal, Presenca, OcorrenciaDisciplinar
)


@admin.register(NivelEnsino)
class NivelEnsinoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'codigo', 'escola', 'ordem']
    list_filter = ['escola']
    search_fields = ['nome', 'codigo']


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ['nome', 'nivel', 'numero', 'escola']
    list_filter = ['escola', 'nivel']
    search_fields = ['nome']


@admin.register(Disciplina)
class DisciplinaAdmin(ImportExportModelAdmin):
    list_display = ['nome', 'codigo', 'abreviatura', 'carga_horaria_semanal', 'escola']
    list_filter = ['escola']
    search_fields = ['nome', 'codigo']


@admin.register(CurriculoClasse)
class CurriculoClasseAdmin(admin.ModelAdmin):
    list_display = ['classe', 'disciplina', 'obrigatoria', 'peso']
    list_filter = ['classe__escola', 'classe', 'obrigatoria']


@admin.register(Turno)
class TurnoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'hora_inicio', 'hora_fim', 'escola']
    list_filter = ['escola']


@admin.register(Sala)
class SalaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'codigo', 'capacidade', 'bloco', 'escola']
    list_filter = ['escola', 'bloco']
    search_fields = ['nome', 'codigo']


@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'classe', 'ano_letivo', 'turno', 'capacidade_maxima']
    list_filter = ['ano_letivo__escola', 'ano_letivo', 'classe', 'turno']
    search_fields = ['nome']
    raw_id_fields = ['diretor_turma']


@admin.register(Aluno)
class AlunoAdmin(ImportExportModelAdmin):
    list_display = ['numero_matricula', 'nome_completo', 'genero', 'data_nascimento', 'escola']
    list_filter = ['escola', 'genero', 'ativo']
    search_fields = ['nome_completo', 'numero_matricula', 'numero_documento']
    readonly_fields = ['id', 'criado_em', 'atualizado_em']
    
    fieldsets = (
        ('Identificação', {
            'fields': ('escola', 'numero_matricula', 'nome_completo', 'foto')
        }),
        ('Dados Pessoais', {
            'fields': ('genero', 'data_nascimento', 'naturalidade', 'nacionalidade',
                      'tipo_documento', 'numero_documento')
        }),
        ('Filiação', {
            'fields': ('nome_pai', 'nome_mae')
        }),
        ('Encarregado de Educação', {
            'fields': ('encarregado_nome', 'encarregado_parentesco', 'encarregado_telefone',
                      'encarregado_email', 'encarregado_profissao')
        }),
        ('Endereço', {
            'fields': ('endereco', 'bairro', 'municipio', 'provincia')
        }),
        ('Informações Médicas', {
            'fields': ('tipo_sanguineo', 'alergias', 'condicoes_medicas'),
            'classes': ('collapse',)
        }),
        ('Observações', {
            'fields': ('observacoes',),
            'classes': ('collapse',)
        }),
        ('Sistema', {
            'fields': ('ativo', 'usuario', 'id', 'criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Matricula)
class MatriculaAdmin(admin.ModelAdmin):
    list_display = ['aluno', 'turma', 'numero_ordem', 'situacao', 'ativa', 'data_matricula']
    list_filter = ['turma__ano_letivo__escola', 'turma__ano_letivo', 'situacao', 'ativa']
    search_fields = ['aluno__nome_completo', 'aluno__numero_matricula']
    raw_id_fields = ['aluno', 'turma']


@admin.register(TurmaDisciplina)
class TurmaDisciplinaAdmin(admin.ModelAdmin):
    list_display = ['turma', 'disciplina', 'professor']
    list_filter = ['turma__ano_letivo__escola', 'turma__ano_letivo', 'disciplina']
    raw_id_fields = ['professor']


@admin.register(TipoAvaliacao)
class TipoAvaliacaoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'codigo', 'peso', 'quantidade_por_trimestre', 'escola']
    list_filter = ['escola']


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'turma_disciplina', 'trimestre', 'data', 'publicada']
    list_filter = ['turma_disciplina__turma__ano_letivo__escola', 'trimestre', 'tipo', 'publicada']
    date_hierarchy = 'data'


@admin.register(Nota)
class NotaAdmin(admin.ModelAdmin):
    list_display = ['matricula', 'avaliacao', 'valor', 'faltou']
    list_filter = ['avaliacao__turma_disciplina__turma__ano_letivo__escola', 'faltou']
    search_fields = ['matricula__aluno__nome_completo']
    raw_id_fields = ['matricula', 'avaliacao']


@admin.register(MediaTrimestral)
class MediaTrimestralAdmin(admin.ModelAdmin):
    list_display = ['matricula', 'turma_disciplina', 'trimestre', 'media_mac', 
                   'nota_prova', 'media_trimestral', 'faltas']
    list_filter = ['trimestre', 'turma_disciplina__disciplina']
    raw_id_fields = ['matricula', 'turma_disciplina']


@admin.register(MediaFinal)
class MediaFinalAdmin(admin.ModelAdmin):
    list_display = ['matricula', 'turma_disciplina', 'media_t1', 'media_t2', 
                   'media_t3', 'media_final', 'aprovado']
    list_filter = ['aprovado', 'turma_disciplina__disciplina']
    raw_id_fields = ['matricula', 'turma_disciplina']


@admin.register(Presenca)
class PresencaAdmin(admin.ModelAdmin):
    list_display = ['matricula', 'turma_disciplina', 'data', 'tipo']
    list_filter = ['tipo', 'data']
    date_hierarchy = 'data'
    raw_id_fields = ['matricula', 'turma_disciplina']


@admin.register(OcorrenciaDisciplinar)
class OcorrenciaDisciplinarAdmin(admin.ModelAdmin):
    list_display = ['matricula', 'data', 'gravidade', 'encarregado_notificado']
    list_filter = ['gravidade', 'encarregado_notificado']
    date_hierarchy = 'data'
