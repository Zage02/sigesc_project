"""
Views do módulo pedagógico.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.generic import (
    ListView, CreateView, UpdateView, DeleteView, DetailView, TemplateView
)
from django.urls import reverse_lazy
from django.db.models import Count, Avg, Q
from django.http import HttpResponse, JsonResponse
from django.utils import timezone

from .models import (
    Aluno, Turma, Matricula, Disciplina, Classe, NivelEnsino,
    Turno, Sala, TurmaDisciplina, Avaliacao, Nota, TipoAvaliacao,
    MediaTrimestral, MediaFinal, Presenca, CurriculoClasse
)
from .forms import (
    AlunoForm, TurmaForm, MatriculaForm, DisciplinaForm, ClasseForm,
    TurnoForm, SalaForm, AvaliacaoForm, NotaForm, PresencaForm
)
from apps.core.models import AnoLetivo, Trimestre


# ===== ALUNOS =====

class AlunoListView(LoginRequiredMixin, ListView):
    """Lista de alunos."""
    model = Aluno
    template_name = 'pedagogico/aluno_list.html'
    context_object_name = 'alunos'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Aluno.objects.filter(escola=self.request.user.escola, ativo=True)
        
        # Filtros
        busca = self.request.GET.get('busca')
        if busca:
            queryset = queryset.filter(
                Q(nome_completo__icontains=busca) | 
                Q(numero_matricula__icontains=busca)
            )
        
        genero = self.request.GET.get('genero')
        if genero:
            queryset = queryset.filter(genero=genero)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_alunos'] = self.get_queryset().count()
        return context


class AlunoCreateView(LoginRequiredMixin, CreateView):
    """Cadastro de novo aluno."""
    model = Aluno
    form_class = AlunoForm
    template_name = 'pedagogico/aluno_form.html'
    success_url = reverse_lazy('aluno_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Aluno cadastrado com sucesso!')
        return super().form_valid(form)


class AlunoUpdateView(LoginRequiredMixin, UpdateView):
    """Edição de aluno."""
    model = Aluno
    form_class = AlunoForm
    template_name = 'pedagogico/aluno_form.html'
    success_url = reverse_lazy('aluno_list')
    
    def get_queryset(self):
        return Aluno.objects.filter(escola=self.request.user.escola)
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Aluno atualizado com sucesso!')
        return super().form_valid(form)


class AlunoDetailView(LoginRequiredMixin, DetailView):
    """Detalhes do aluno."""
    model = Aluno
    template_name = 'pedagogico/aluno_detail.html'
    context_object_name = 'aluno'
    
    def get_queryset(self):
        return Aluno.objects.filter(escola=self.request.user.escola)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        aluno = self.object
        
        # Matrículas do aluno
        context['matriculas'] = aluno.matriculas.select_related(
            'turma', 'turma__classe', 'turma__ano_letivo'
        ).order_by('-turma__ano_letivo__ano')
        
        # Matrícula atual
        ano_atual = AnoLetivo.objects.filter(
            escola=self.request.user.escola, atual=True
        ).first()
        if ano_atual:
            context['matricula_atual'] = aluno.matriculas.filter(
                turma__ano_letivo=ano_atual, ativa=True
            ).first()
        
        return context


# ===== TURMAS =====

class TurmaListView(LoginRequiredMixin, ListView):
    """Lista de turmas."""
    model = Turma
    template_name = 'pedagogico/turma_list.html'
    context_object_name = 'turmas'
    
    def get_queryset(self):
        ano_atual = AnoLetivo.objects.filter(
            escola=self.request.user.escola, atual=True
        ).first()
        
        if ano_atual:
            queryset = Turma.objects.filter(ano_letivo=ano_atual)
        else:
            queryset = Turma.objects.filter(
                ano_letivo__escola=self.request.user.escola
            )
        
        # Filtros
        classe_id = self.request.GET.get('classe')
        if classe_id:
            queryset = queryset.filter(classe_id=classe_id)
        
        turno_id = self.request.GET.get('turno')
        if turno_id:
            queryset = queryset.filter(turno_id=turno_id)
        
        return queryset.annotate(
            total_alunos=Count('matriculas', filter=Q(matriculas__ativa=True))
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        context['classes'] = Classe.objects.filter(escola=escola)
        context['turnos'] = Turno.objects.filter(escola=escola)
        return context


class TurmaCreateView(LoginRequiredMixin, CreateView):
    """Criar turma."""
    model = Turma
    form_class = TurmaForm
    template_name = 'pedagogico/turma_form.html'
    success_url = reverse_lazy('turma_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Turma criada com sucesso!')
        return super().form_valid(form)


class TurmaDetailView(LoginRequiredMixin, DetailView):
    """Detalhes da turma."""
    model = Turma
    template_name = 'pedagogico/turma_detail.html'
    context_object_name = 'turma'
    
    def get_queryset(self):
        return Turma.objects.filter(ano_letivo__escola=self.request.user.escola)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        turma = self.object
        
        # Alunos matriculados
        context['matriculas'] = turma.matriculas.filter(ativa=True).select_related(
            'aluno'
        ).order_by('numero_ordem', 'aluno__nome_completo')
        
        # Disciplinas da turma
        context['disciplinas'] = turma.turma_disciplinas.select_related(
            'disciplina', 'professor'
        )
        
        # Estatísticas
        context['total_alunos'] = context['matriculas'].count()
        context['masculino'] = context['matriculas'].filter(aluno__genero='M').count()
        context['feminino'] = context['matriculas'].filter(aluno__genero='F').count()
        
        return context


# ===== MATRÍCULAS =====

class MatriculaCreateView(LoginRequiredMixin, CreateView):
    """Realizar matrícula."""
    model = Matricula
    form_class = MatriculaForm
    template_name = 'pedagogico/matricula_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def get_success_url(self):
        return reverse_lazy('turma_detail', kwargs={'pk': self.object.turma.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Matrícula realizada com sucesso!')
        return super().form_valid(form)


@login_required
def matricular_em_turma(request, turma_pk):
    """Matricular aluno em turma específica."""
    turma = get_object_or_404(Turma, pk=turma_pk, ano_letivo__escola=request.user.escola)
    
    if request.method == 'POST':
        aluno_id = request.POST.get('aluno')
        aluno = get_object_or_404(Aluno, pk=aluno_id, escola=request.user.escola)
        
        # Verificar se já está matriculado
        if Matricula.objects.filter(aluno=aluno, turma=turma).exists():
            messages.error(request, 'Este aluno já está matriculado nesta turma.')
        elif turma.vagas_disponiveis <= 0:
            messages.error(request, 'Esta turma não tem vagas disponíveis.')
        else:
            Matricula.objects.create(aluno=aluno, turma=turma)
            messages.success(request, f'{aluno.nome_completo} matriculado com sucesso!')
        
        return redirect('turma_detail', pk=turma_pk)
    
    # Alunos disponíveis (não matriculados em turmas do mesmo ano letivo)
    alunos_matriculados = Matricula.objects.filter(
        turma__ano_letivo=turma.ano_letivo, ativa=True
    ).values_list('aluno_id', flat=True)
    
    alunos_disponiveis = Aluno.objects.filter(
        escola=request.user.escola, ativo=True
    ).exclude(id__in=alunos_matriculados)
    
    return render(request, 'pedagogico/matricula_turma.html', {
        'turma': turma,
        'alunos': alunos_disponiveis
    })


# ===== NOTAS E AVALIAÇÕES =====

class AvaliacaoListView(LoginRequiredMixin, ListView):
    """Lista de avaliações."""
    model = Avaliacao
    template_name = 'pedagogico/avaliacao_list.html'
    context_object_name = 'avaliacoes'
    
    def get_queryset(self):
        queryset = Avaliacao.objects.filter(
            turma_disciplina__turma__ano_letivo__escola=self.request.user.escola
        ).select_related(
            'turma_disciplina__turma', 'turma_disciplina__disciplina', 
            'trimestre', 'tipo'
        )
        
        # Filtros
        turma_id = self.request.GET.get('turma')
        if turma_id:
            queryset = queryset.filter(turma_disciplina__turma_id=turma_id)
        
        trimestre_id = self.request.GET.get('trimestre')
        if trimestre_id:
            queryset = queryset.filter(trimestre_id=trimestre_id)
        
        return queryset.order_by('-data')


class AvaliacaoCreateView(LoginRequiredMixin, CreateView):
    """Criar avaliação."""
    model = Avaliacao
    form_class = AvaliacaoForm
    template_name = 'pedagogico/avaliacao_form.html'
    success_url = reverse_lazy('avaliacao_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Avaliação criada com sucesso!')
        return super().form_valid(form)


@login_required
def lancar_notas(request, avaliacao_pk):
    """Lançar notas de uma avaliação."""
    avaliacao = get_object_or_404(
        Avaliacao, 
        pk=avaliacao_pk,
        turma_disciplina__turma__ano_letivo__escola=request.user.escola
    )
    turma = avaliacao.turma_disciplina.turma
    
    if request.method == 'POST':
        for matricula in turma.matriculas.filter(ativa=True):
            nota_valor = request.POST.get(f'nota_{matricula.id}')
            faltou = request.POST.get(f'faltou_{matricula.id}') == 'on'
            
            if nota_valor or faltou:
                nota, created = Nota.objects.update_or_create(
                    matricula=matricula,
                    avaliacao=avaliacao,
                    defaults={
                        'valor': float(nota_valor) if nota_valor and not faltou else 0,
                        'faltou': faltou
                    }
                )
        
        messages.success(request, 'Notas salvas com sucesso!')
        return redirect('avaliacao_list')
    
    # Obter matrículas e notas existentes
    matriculas = turma.matriculas.filter(ativa=True).select_related('aluno')
    notas_existentes = {
        n.matricula_id: n for n in avaliacao.notas.all()
    }
    
    alunos_notas = []
    for matricula in matriculas.order_by('numero_ordem'):
        nota = notas_existentes.get(matricula.id)
        alunos_notas.append({
            'matricula': matricula,
            'nota': nota.valor if nota and not nota.faltou else '',
            'faltou': nota.faltou if nota else False
        })
    
    return render(request, 'pedagogico/lancar_notas.html', {
        'avaliacao': avaliacao,
        'alunos_notas': alunos_notas
    })


# ===== PAUTAS E RELATÓRIOS =====

class PautaTrimestreView(LoginRequiredMixin, TemplateView):
    """Pauta trimestral."""
    template_name = 'pedagogico/pauta_trimestre.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        turma_id = self.kwargs.get('turma_pk')
        trimestre_id = self.kwargs.get('trimestre_pk')
        
        turma = get_object_or_404(
            Turma, pk=turma_id, ano_letivo__escola=self.request.user.escola
        )
        trimestre = get_object_or_404(Trimestre, pk=trimestre_id)
        
        context['turma'] = turma
        context['trimestre'] = trimestre
        context['disciplinas'] = turma.turma_disciplinas.select_related('disciplina')
        
        # Construir dados da pauta
        matriculas = turma.matriculas.filter(ativa=True).select_related(
            'aluno'
        ).order_by('numero_ordem')
        
        pauta_data = []
        for matricula in matriculas:
            aluno_data = {
                'matricula': matricula,
                'medias': {}
            }
            
            for td in context['disciplinas']:
                media = MediaTrimestral.objects.filter(
                    matricula=matricula,
                    turma_disciplina=td,
                    trimestre=trimestre
                ).first()
                
                aluno_data['medias'][td.disciplina.id] = {
                    'mac': media.media_mac if media else '-',
                    'prova': media.nota_prova if media else '-',
                    'mt': media.media_trimestral if media else '-',
                    'faltas': media.faltas if media else 0
                }
            
            pauta_data.append(aluno_data)
        
        context['pauta_data'] = pauta_data
        return context


class PautaFinalView(LoginRequiredMixin, TemplateView):
    """Pauta final do ano."""
    template_name = 'pedagogico/pauta_final.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        turma_id = self.kwargs.get('turma_pk')
        
        turma = get_object_or_404(
            Turma, pk=turma_id, ano_letivo__escola=self.request.user.escola
        )
        
        context['turma'] = turma
        context['disciplinas'] = turma.turma_disciplinas.select_related('disciplina')
        
        matriculas = turma.matriculas.filter(ativa=True).select_related(
            'aluno'
        ).order_by('numero_ordem')
        
        pauta_data = []
        for matricula in matriculas:
            aluno_data = {
                'matricula': matricula,
                'medias': {},
                'media_geral': None,
                'resultado': None
            }
            
            medias_finais = []
            for td in context['disciplinas']:
                media = MediaFinal.objects.filter(
                    matricula=matricula,
                    turma_disciplina=td
                ).first()
                
                aluno_data['medias'][td.disciplina.id] = {
                    't1': media.media_t1 if media else '-',
                    't2': media.media_t2 if media else '-',
                    't3': media.media_t3 if media else '-',
                    'mf': media.media_final if media else '-',
                    'aprovado': media.aprovado if media else None
                }
                
                if media and media.media_final:
                    medias_finais.append(float(media.media_final))
            
            if medias_finais:
                aluno_data['media_geral'] = sum(medias_finais) / len(medias_finais)
                # Verificar se passou em todas as disciplinas
                reprovado = MediaFinal.objects.filter(
                    matricula=matricula,
                    aprovado=False
                ).exists()
                aluno_data['resultado'] = 'REPROVADO' if reprovado else 'APROVADO'
            
            pauta_data.append(aluno_data)
        
        context['pauta_data'] = pauta_data
        return context


# ===== PRESENÇAS =====

@login_required
def registrar_presenca(request, turma_disciplina_pk):
    """Registrar presença dos alunos."""
    turma_disciplina = get_object_or_404(
        TurmaDisciplina,
        pk=turma_disciplina_pk,
        turma__ano_letivo__escola=request.user.escola
    )
    turma = turma_disciplina.turma
    
    if request.method == 'POST':
        data = request.POST.get('data')
        
        for matricula in turma.matriculas.filter(ativa=True):
            tipo = request.POST.get(f'presenca_{matricula.id}', 'P')
            
            Presenca.objects.update_or_create(
                matricula=matricula,
                turma_disciplina=turma_disciplina,
                data=data,
                defaults={'tipo': tipo}
            )
        
        messages.success(request, 'Presenças registradas com sucesso!')
        return redirect('turma_detail', pk=turma.pk)
    
    matriculas = turma.matriculas.filter(ativa=True).select_related(
        'aluno'
    ).order_by('numero_ordem')
    
    return render(request, 'pedagogico/registrar_presenca.html', {
        'turma_disciplina': turma_disciplina,
        'matriculas': matriculas,
        'data_hoje': timezone.now().date()
    })


# ===== DISCIPLINAS =====

class DisciplinaListView(LoginRequiredMixin, ListView):
    """Lista de disciplinas."""
    model = Disciplina
    template_name = 'pedagogico/disciplina_list.html'
    context_object_name = 'disciplinas'
    
    def get_queryset(self):
        return Disciplina.objects.filter(escola=self.request.user.escola, ativo=True)


class DisciplinaCreateView(LoginRequiredMixin, CreateView):
    """Criar disciplina."""
    model = Disciplina
    form_class = DisciplinaForm
    template_name = 'pedagogico/disciplina_form.html'
    success_url = reverse_lazy('disciplina_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Disciplina criada com sucesso!')
        return super().form_valid(form)


# ===== CLASSES =====

class ClasseListView(LoginRequiredMixin, ListView):
    """Lista de classes."""
    model = Classe
    template_name = 'pedagogico/classe_list.html'
    context_object_name = 'classes'
    
    def get_queryset(self):
        return Classe.objects.filter(
            escola=self.request.user.escola
        ).select_related('nivel')


class ClasseCreateView(LoginRequiredMixin, CreateView):
    """Criar classe."""
    model = Classe
    form_class = ClasseForm
    template_name = 'pedagogico/classe_form.html'
    success_url = reverse_lazy('classe_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Classe criada com sucesso!')
        return super().form_valid(form)


# ===== CÁLCULO DE MÉDIAS =====

@login_required
def calcular_medias_trimestre(request, turma_pk, trimestre_pk):
    """Calcular médias trimestrais de uma turma."""
    turma = get_object_or_404(
        Turma, pk=turma_pk, ano_letivo__escola=request.user.escola
    )
    trimestre = get_object_or_404(Trimestre, pk=trimestre_pk)
    
    # Para cada matrícula e disciplina
    for matricula in turma.matriculas.filter(ativa=True):
        for td in turma.turma_disciplinas.all():
            # Obter notas do trimestre
            notas_mac = Nota.objects.filter(
                matricula=matricula,
                avaliacao__turma_disciplina=td,
                avaliacao__trimestre=trimestre,
                avaliacao__tipo__codigo='MAC',
                faltou=False
            ).values_list('valor', flat=True)
            
            nota_prova = Nota.objects.filter(
                matricula=matricula,
                avaliacao__turma_disciplina=td,
                avaliacao__trimestre=trimestre,
                avaliacao__tipo__codigo='PROVA',
                faltou=False
            ).first()
            
            # Calcular MAC
            media_mac = sum(notas_mac) / len(notas_mac) if notas_mac else None
            
            # Faltas
            faltas = Presenca.objects.filter(
                matricula=matricula,
                turma_disciplina=td,
                data__range=(trimestre.data_inicio, trimestre.data_fim),
                tipo__in=['F', 'FJ']
            ).count()
            
            # Criar ou atualizar média
            media, created = MediaTrimestral.objects.update_or_create(
                matricula=matricula,
                turma_disciplina=td,
                trimestre=trimestre,
                defaults={
                    'media_mac': media_mac,
                    'nota_prova': nota_prova.valor if nota_prova else None,
                    'faltas': faltas
                }
            )
            media.calcular_media()
            media.save()
    
    messages.success(request, 'Médias trimestrais calculadas com sucesso!')
    return redirect('pauta_trimestre', turma_pk=turma_pk, trimestre_pk=trimestre_pk)


@login_required
def calcular_medias_finais(request, turma_pk):
    """Calcular médias finais de uma turma."""
    turma = get_object_or_404(
        Turma, pk=turma_pk, ano_letivo__escola=request.user.escola
    )
    trimestres = turma.ano_letivo.trimestres.all()
    
    for matricula in turma.matriculas.filter(ativa=True):
        for td in turma.turma_disciplinas.all():
            medias_trim = MediaTrimestral.objects.filter(
                matricula=matricula,
                turma_disciplina=td,
                trimestre__in=trimestres
            ).order_by('trimestre__numero')
            
            media_final, created = MediaFinal.objects.update_or_create(
                matricula=matricula,
                turma_disciplina=td,
                defaults={
                    'media_t1': medias_trim.filter(trimestre__numero=1).first().media_trimestral if medias_trim.filter(trimestre__numero=1).exists() else None,
                    'media_t2': medias_trim.filter(trimestre__numero=2).first().media_trimestral if medias_trim.filter(trimestre__numero=2).exists() else None,
                    'media_t3': medias_trim.filter(trimestre__numero=3).first().media_trimestral if medias_trim.filter(trimestre__numero=3).exists() else None,
                    'total_faltas': sum(m.faltas for m in medias_trim)
                }
            )
            media_final.calcular_media_final()
            media_final.save()
    
    messages.success(request, 'Médias finais calculadas com sucesso!')
    return redirect('pedagogico:pauta_final', turma_pk=turma_pk)


# ===== VIEWS ADICIONAIS =====

class TurmaUpdateView(LoginRequiredMixin, UpdateView):
    """Editar turma."""
    model = Turma
    form_class = TurmaForm
    template_name = 'pedagogico/turma_form.html'
    
    def get_queryset(self):
        return Turma.objects.filter(ano_letivo__escola=self.request.user.escola)
    
    def get_success_url(self):
        return reverse_lazy('pedagogico:turma_detail', kwargs={'pk': self.object.pk})


class MatriculaListView(LoginRequiredMixin, ListView):
    """Lista de matrículas."""
    model = Matricula
    template_name = 'pedagogico/matricula_list.html'
    context_object_name = 'matriculas'
    paginate_by = 20
    
    def get_queryset(self):
        return Matricula.objects.filter(
            turma__ano_letivo__escola=self.request.user.escola
        ).select_related('aluno', 'turma', 'turma__classe')


class MatriculaDetailView(LoginRequiredMixin, DetailView):
    """Detalhes da matrícula."""
    model = Matricula
    template_name = 'pedagogico/matricula_detail.html'
    context_object_name = 'matricula'
    
    def get_queryset(self):
        return Matricula.objects.filter(
            turma__ano_letivo__escola=self.request.user.escola
        )


class MatriculaUpdateView(LoginRequiredMixin, UpdateView):
    """Editar matrícula."""
    model = Matricula
    form_class = MatriculaForm
    template_name = 'pedagogico/matricula_form.html'
    
    def get_queryset(self):
        return Matricula.objects.filter(
            turma__ano_letivo__escola=self.request.user.escola
        )
    
    def get_success_url(self):
        return reverse_lazy('pedagogico:matricula_detail', kwargs={'pk': self.object.pk})


class NotaListView(LoginRequiredMixin, ListView):
    """Lista de notas."""
    model = Nota
    template_name = 'pedagogico/nota_list.html'
    context_object_name = 'notas'
    paginate_by = 50
    
    def get_queryset(self):
        return Nota.objects.filter(
            matricula__turma__ano_letivo__escola=self.request.user.escola
        ).select_related('matricula__aluno', 'avaliacao', 'turma_disciplina__disciplina')


class PresencaListView(LoginRequiredMixin, ListView):
    """Lista de presenças."""
    model = Presenca
    template_name = 'pedagogico/presenca_list.html'
    context_object_name = 'presencas'
    paginate_by = 50
    
    def get_queryset(self):
        return Presenca.objects.filter(
            matricula__turma__ano_letivo__escola=self.request.user.escola
        ).select_related('matricula__aluno', 'turma_disciplina__disciplina')
