"""
Views do app core - Dashboard, autenticação e configurações.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DetailView
from django.urls import reverse_lazy
from django.db.models import Count, Sum, Avg
from django.utils import timezone
from datetime import timedelta

from .models import Escola, Usuario, AnoLetivo, Trimestre, ConfiguracaoSistema
from .forms import LoginForm, UsuarioForm, EscolaForm, ConfiguracaoForm
from apps.pedagogico.models import Aluno, Turma, Matricula
from apps.financeiro.models import Pagamento, Propina
from apps.rh.models import Funcionario


class DashboardView(LoginRequiredMixin, TemplateView):
    """Dashboard principal do sistema."""
    template_name = 'dashboard/index.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        if not escola:
            context['sem_escola'] = True
            return context
        
        # Ano letivo atual
        ano_atual = AnoLetivo.objects.filter(escola=escola, atual=True).first()
        context['ano_letivo'] = ano_atual
        
        # Estatísticas de alunos
        if ano_atual:
            matriculas = Matricula.objects.filter(
                turma__ano_letivo=ano_atual,
                ativa=True
            )
            context['total_alunos'] = matriculas.count()
            context['alunos_masculino'] = matriculas.filter(aluno__genero='M').count()
            context['alunos_feminino'] = matriculas.filter(aluno__genero='F').count()
            
            # Turmas
            context['total_turmas'] = Turma.objects.filter(ano_letivo=ano_atual).count()
        else:
            context['total_alunos'] = 0
            context['total_turmas'] = 0
        
        # Estatísticas de funcionários
        context['total_funcionarios'] = Funcionario.objects.filter(
            escola=escola, ativo=True
        ).count()
        context['total_professores'] = Funcionario.objects.filter(
            escola=escola, ativo=True, cargo__tipo='PROFESSOR'
        ).count()
        
        # Estatísticas financeiras do mês
        hoje = timezone.now().date()
        inicio_mes = hoje.replace(day=1)
        
        pagamentos_mes = Pagamento.objects.filter(
            escola=escola,
            data_pagamento__gte=inicio_mes,
            data_pagamento__lte=hoje,
            confirmado=True
        )
        context['receita_mes'] = pagamentos_mes.aggregate(
            total=Sum('valor_pago')
        )['total'] or 0
        
        # Propinas em atraso
        context['propinas_atrasadas'] = Propina.objects.filter(
            escola=escola,
            pago=False,
            data_vencimento__lt=hoje
        ).count()
        
        # Últimas atividades
        context['ultimas_matriculas'] = Matricula.objects.filter(
            turma__ano_letivo__escola=escola
        ).order_by('-criado_em')[:5]
        
        context['ultimos_pagamentos'] = Pagamento.objects.filter(
            escola=escola
        ).order_by('-criado_em')[:5]
        
        # Gráfico de matrículas por turma
        if ano_atual:
            turmas_data = Turma.objects.filter(ano_letivo=ano_atual).annotate(
                num_alunos=Count('matriculas')
            ).values('nome', 'num_alunos')
            context['turmas_data'] = list(turmas_data)
        
        return context


def login_view(request):
    """View de login."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, email=email, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Bem-vindo(a), {user.primeiro_nome}!')
                
                # Redirecionar baseado no tipo de usuário
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Email ou senha inválidos.')
    else:
        form = LoginForm()
    
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    """View de logout."""
    logout(request)
    messages.info(request, 'Sessão encerrada com sucesso.')
    return redirect('login')


@login_required
def perfil_view(request):
    """View do perfil do usuário."""
    if request.method == 'POST':
        form = UsuarioForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil atualizado com sucesso!')
            return redirect('perfil')
    else:
        form = UsuarioForm(instance=request.user)
    
    return render(request, 'auth/perfil.html', {'form': form})


class EscolaDetailView(LoginRequiredMixin, DetailView):
    """Detalhes da escola."""
    model = Escola
    template_name = 'core/escola_detail.html'
    context_object_name = 'escola'
    
    def get_object(self):
        return self.request.user.escola


class EscolaUpdateView(LoginRequiredMixin, UpdateView):
    """Editar dados da escola."""
    model = Escola
    form_class = EscolaForm
    template_name = 'core/escola_form.html'
    success_url = reverse_lazy('escola_detail')
    
    def get_object(self):
        return self.request.user.escola
    
    def form_valid(self, form):
        messages.success(self.request, 'Dados da escola atualizados com sucesso!')
        return super().form_valid(form)


class ConfiguracaoView(LoginRequiredMixin, UpdateView):
    """Configurações do sistema."""
    model = ConfiguracaoSistema
    form_class = ConfiguracaoForm
    template_name = 'core/configuracao_form.html'
    success_url = reverse_lazy('configuracao')
    
    def get_object(self):
        config, created = ConfiguracaoSistema.objects.get_or_create(
            escola=self.request.user.escola
        )
        return config
    
    def form_valid(self, form):
        messages.success(self.request, 'Configurações salvas com sucesso!')
        return super().form_valid(form)


class AnoLetivoListView(LoginRequiredMixin, ListView):
    """Lista de anos letivos."""
    model = AnoLetivo
    template_name = 'core/ano_letivo_list.html'
    context_object_name = 'anos_letivos'
    
    def get_queryset(self):
        return AnoLetivo.objects.filter(escola=self.request.user.escola)


class AnoLetivoCreateView(LoginRequiredMixin, CreateView):
    """Criar novo ano letivo."""
    model = AnoLetivo
    fields = ['ano', 'data_inicio', 'data_fim', 'atual']
    template_name = 'core/ano_letivo_form.html'
    success_url = reverse_lazy('ano_letivo_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Ano letivo criado com sucesso!')
        return super().form_valid(form)


class UsuarioListView(LoginRequiredMixin, ListView):
    """Lista de usuários da escola."""
    model = Usuario
    template_name = 'core/usuario_list.html'
    context_object_name = 'usuarios'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Usuario.objects.filter(escola=self.request.user.escola)
        
        # Filtros
        tipo = self.request.GET.get('tipo')
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        
        busca = self.request.GET.get('busca')
        if busca:
            queryset = queryset.filter(nome_completo__icontains=busca)
        
        return queryset


class UsuarioCreateView(LoginRequiredMixin, CreateView):
    """Criar novo usuário."""
    model = Usuario
    form_class = UsuarioForm
    template_name = 'core/usuario_form.html'
    success_url = reverse_lazy('usuario_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Usuário criado com sucesso!')
        return super().form_valid(form)


class RelatorioGeralView(LoginRequiredMixin, TemplateView):
    """Relatórios gerais do sistema."""
    template_name = 'core/relatorios.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        ano_atual = AnoLetivo.objects.filter(escola=escola, atual=True).first()
        
        if ano_atual:
            # Resumo por classe
            context['resumo_turmas'] = Turma.objects.filter(
                ano_letivo=ano_atual
            ).annotate(
                total_alunos=Count('matriculas'),
                masculino=Count('matriculas', filter=models.Q(matriculas__aluno__genero='M')),
                feminino=Count('matriculas', filter=models.Q(matriculas__aluno__genero='F')),
            )
        
        return context
