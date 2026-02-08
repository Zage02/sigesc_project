"""
URLs do módulo pedagógico.
"""

from django.urls import path
from . import views

app_name = 'pedagogico'

urlpatterns = [
    # Alunos
    path('alunos/', views.AlunoListView.as_view(), name='aluno_list'),
    path('alunos/novo/', views.AlunoCreateView.as_view(), name='aluno_create'),
    path('alunos/<uuid:pk>/', views.AlunoDetailView.as_view(), name='aluno_detail'),
    path('alunos/<uuid:pk>/editar/', views.AlunoUpdateView.as_view(), name='aluno_update'),
    
    # Turmas
    path('turmas/', views.TurmaListView.as_view(), name='turma_list'),
    path('turmas/nova/', views.TurmaCreateView.as_view(), name='turma_create'),
    path('turmas/<uuid:pk>/', views.TurmaDetailView.as_view(), name='turma_detail'),
    path('turmas/<uuid:pk>/editar/', views.TurmaUpdateView.as_view(), name='turma_update'),
    
    # Matrículas
    path('matriculas/', views.MatriculaListView.as_view(), name='matricula_list'),
    path('matriculas/nova/', views.MatriculaCreateView.as_view(), name='matricula_create'),
    path('matriculas/<uuid:pk>/', views.MatriculaDetailView.as_view(), name='matricula_detail'),
    path('matriculas/<uuid:pk>/editar/', views.MatriculaUpdateView.as_view(), name='matricula_update'),
    path('turmas/<uuid:turma_pk>/matricular/', views.matricular_em_turma, name='matricula_turma'),
    
    # Disciplinas
    path('disciplinas/', views.DisciplinaListView.as_view(), name='disciplina_list'),
    path('disciplinas/nova/', views.DisciplinaCreateView.as_view(), name='disciplina_create'),
    
    # Classes
    path('classes/', views.ClasseListView.as_view(), name='classe_list'),
    path('classes/nova/', views.ClasseCreateView.as_view(), name='classe_create'),
    
    # Avaliações e Notas
    path('avaliacoes/', views.AvaliacaoListView.as_view(), name='avaliacao_list'),
    path('avaliacoes/nova/', views.AvaliacaoCreateView.as_view(), name='avaliacao_create'),
    path('avaliacoes/<uuid:avaliacao_pk>/notas/', views.lancar_notas, name='lancar_notas'),
    path('notas/', views.NotaListView.as_view(), name='nota_list'),
    
    # Presenças
    path('presencas/', views.PresencaListView.as_view(), name='presenca_list'),
    path('presencas/<uuid:turma_disciplina_pk>/', views.registrar_presenca, name='registrar_presenca'),
    
    # Pautas
    path('turmas/<uuid:turma_pk>/pauta/<uuid:trimestre_pk>/', 
         views.PautaTrimestreView.as_view(), name='pauta_trimestre'),
    path('turmas/<uuid:turma_pk>/pauta-final/', 
         views.PautaFinalView.as_view(), name='pauta_final'),
    
    # Cálculo de médias
    path('turmas/<uuid:turma_pk>/calcular-medias/<uuid:trimestre_pk>/', 
         views.calcular_medias_trimestre, name='calcular_medias_trimestre'),
    path('turmas/<uuid:turma_pk>/calcular-medias-finais/', 
         views.calcular_medias_finais, name='calcular_medias_finais'),
]
