# -*- coding: utf-8 -*-
"""
Views do Módulo de Recursos Humanos
Sistema de Gestão Escolar - Angola
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.generic import (
    ListView, CreateView, UpdateView, DetailView, TemplateView
)
from django.urls import reverse_lazy
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Q, Avg
from django.db.models.functions import Coalesce
from django.utils import timezone
from decimal import Decimal
from datetime import date, datetime

from .models import (
    Departamento, Cargo, TabelaIRT, Funcionario, Contrato,
    FolhaPagamento, ItemFolhaPagamento, TipoEvento,
    RegistroPonto, Ferias, Falta, Aviso, ConfiguracaoRH
)
from .forms import (
    DepartamentoForm, CargoForm, FuncionarioForm, ContratoForm,
    FolhaPagamentoForm, ItemFolhaPagamentoForm, RegistroPontoForm,
    FeriasForm, FaltaForm, AvisoForm, ConfiguracaoRHForm,
    TabelaIRTForm, FiltroFolhaPagamentoForm, FiltroFuncionarioForm
)


class RHMixin(LoginRequiredMixin):
    """Mixin base para views de RH"""
    
    def get_escola(self):
        return self.request.user.escola
    
    def get_queryset(self):
        qs = super().get_queryset()
        if hasattr(self.model, 'escola'):
            return qs.filter(escola=self.get_escola())
        return qs


# =============================================================================
# Dashboard RH
# =============================================================================

class DashboardRHView(LoginRequiredMixin, TemplateView):
    """Dashboard do módulo de RH"""
    template_name = 'rh/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        hoje = date.today()
        
        # Total de funcionários
        context['total_funcionarios'] = Funcionario.objects.filter(
            escola=escola, ativo=True
        ).count()
        
        # Por tipo
        context['funcionarios_por_tipo'] = Funcionario.objects.filter(
            escola=escola, ativo=True
        ).values('tipo').annotate(total=Count('id'))
        
        # Por departamento
        context['funcionarios_por_departamento'] = Funcionario.objects.filter(
            escola=escola, ativo=True
        ).values('departamento__nome').annotate(total=Count('id'))
        
        # Aniversariantes do mês
        context['aniversariantes'] = Funcionario.objects.filter(
            escola=escola,
            ativo=True,
            data_nascimento__month=hoje.month
        ).order_by('data_nascimento__day')[:10]
        
        # Férias em andamento
        context['ferias_andamento'] = Ferias.objects.filter(
            funcionario__escola=escola,
            status='em_gozo',
            data_inicio__lte=hoje,
            data_fim__gte=hoje
        ).count()
        
        # Contratos a vencer (próximos 30 dias)
        from datetime import timedelta
        data_limite = hoje + timedelta(days=30)
        context['contratos_vencer'] = Contrato.objects.filter(
            funcionario__escola=escola,
            ativo=True,
            data_fim__isnull=False,
            data_fim__lte=data_limite,
            data_fim__gte=hoje
        ).select_related('funcionario')[:5]
        
        # Última folha de pagamento
        context['ultima_folha'] = FolhaPagamento.objects.filter(
            escola=escola
        ).order_by('-ano', '-mes').first()
        
        # Custo total com salários (última folha paga)
        ultima_folha_paga = FolhaPagamento.objects.filter(
            escola=escola, status='paga'
        ).order_by('-ano', '-mes').first()
        
        if ultima_folha_paga:
            context['custo_salarios'] = ultima_folha_paga.total_liquido
            context['custo_encargos'] = (
                ultima_folha_paga.total_inss_trabalhador +
                ultima_folha_paga.total_inss_entidade +
                ultima_folha_paga.total_irt
            )
        
        return context


# =============================================================================
# Funcionários
# =============================================================================

class FuncionarioListView(RHMixin, ListView):
    """Lista de funcionários"""
    model = Funcionario
    template_name = 'rh/funcionario_list.html'
    context_object_name = 'funcionarios'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Funcionario.objects.filter(
            escola=self.request.user.escola
        ).select_related('cargo', 'departamento').order_by('nome_completo')
        
        # Filtros
        busca = self.request.GET.get('busca')
        if busca:
            queryset = queryset.filter(
                Q(nome_completo__icontains=busca) |
                Q(numero_funcionario__icontains=busca) |
                Q(bi_numero__icontains=busca)
            )
        
        departamento = self.request.GET.get('departamento')
        if departamento:
            queryset = queryset.filter(departamento_id=departamento)
        
        cargo = self.request.GET.get('cargo')
        if cargo:
            queryset = queryset.filter(cargo_id=cargo)
        
        tipo = self.request.GET.get('tipo')
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        
        ativo = self.request.GET.get('ativo')
        if ativo:
            queryset = queryset.filter(ativo=(ativo == '1'))
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        context['form_filtro'] = FiltroFuncionarioForm(
            self.request.GET, escola=escola
        )
        return context


class FuncionarioCreateView(RHMixin, CreateView):
    """Criar funcionário"""
    model = Funcionario
    form_class = FuncionarioForm
    template_name = 'rh/funcionario_form.html'
    success_url = reverse_lazy('rh:funcionario_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Funcionário cadastrado com sucesso!')
        return super().form_valid(form)


class FuncionarioUpdateView(RHMixin, UpdateView):
    """Editar funcionário"""
    model = Funcionario
    form_class = FuncionarioForm
    template_name = 'rh/funcionario_form.html'
    success_url = reverse_lazy('rh:funcionario_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Funcionário atualizado com sucesso!')
        return super().form_valid(form)


class FuncionarioDetailView(RHMixin, DetailView):
    """Detalhes do funcionário"""
    model = Funcionario
    template_name = 'rh/funcionario_detail.html'
    context_object_name = 'funcionario'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Contratos
        context['contratos'] = Contrato.objects.filter(
            funcionario=self.object
        ).order_by('-data_inicio')
        
        # Férias
        context['ferias'] = Ferias.objects.filter(
            funcionario=self.object
        ).order_by('-ano_referencia')[:5]
        
        # Faltas recentes
        context['faltas'] = Falta.objects.filter(
            funcionario=self.object
        ).order_by('-data')[:10]
        
        # Avisos
        context['avisos'] = Aviso.objects.filter(
            funcionario=self.object
        ).order_by('-data')[:5]
        
        # Últimos pagamentos
        context['pagamentos'] = ItemFolhaPagamento.objects.filter(
            funcionario=self.object
        ).select_related('folha').order_by('-folha__ano', '-folha__mes')[:6]
        
        return context


# =============================================================================
# Contratos
# =============================================================================

@login_required
def contrato_create(request, funcionario_id):
    """Criar contrato para funcionário"""
    funcionario = get_object_or_404(
        Funcionario, pk=funcionario_id, escola=request.user.escola
    )
    
    if request.method == 'POST':
        form = ContratoForm(request.POST)
        if form.is_valid():
            contrato = form.save(commit=False)
            contrato.funcionario = funcionario
            contrato.save()
            messages.success(request, 'Contrato criado com sucesso!')
            return redirect('rh:funcionario_detail', pk=funcionario_id)
    else:
        # Pré-preencher com dados do cargo
        initial = {}
        if funcionario.cargo:
            initial = {
                'salario_base': funcionario.cargo.salario_minimo,
                'subsidio_alimentacao': funcionario.cargo.subsidio_alimentacao,
                'subsidio_transporte': funcionario.cargo.subsidio_transporte,
                'carga_horaria_semanal': funcionario.cargo.carga_horaria_semanal,
            }
        form = ContratoForm(initial=initial)
    
    return render(request, 'rh/contrato_form.html', {
        'form': form,
        'funcionario': funcionario
    })


@login_required
def contrato_update(request, pk):
    """Editar contrato"""
    contrato = get_object_or_404(
        Contrato, pk=pk, funcionario__escola=request.user.escola
    )
    
    if request.method == 'POST':
        form = ContratoForm(request.POST, instance=contrato)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contrato atualizado com sucesso!')
            return redirect('rh:funcionario_detail', pk=contrato.funcionario_id)
    else:
        form = ContratoForm(instance=contrato)
    
    return render(request, 'rh/contrato_form.html', {
        'form': form,
        'funcionario': contrato.funcionario,
        'contrato': contrato
    })


# =============================================================================
# Departamentos
# =============================================================================

class DepartamentoListView(RHMixin, ListView):
    """Lista de departamentos"""
    model = Departamento
    template_name = 'rh/departamento_list.html'
    context_object_name = 'departamentos'
    
    def get_queryset(self):
        return Departamento.objects.filter(
            escola=self.request.user.escola
        ).annotate(
            total_funcionarios=Count('funcionarios', filter=Q(funcionarios__ativo=True))
        ).order_by('nome')


class DepartamentoCreateView(RHMixin, CreateView):
    """Criar departamento"""
    model = Departamento
    form_class = DepartamentoForm
    template_name = 'rh/departamento_form.html'
    success_url = reverse_lazy('rh:departamento_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Departamento criado com sucesso!')
        return super().form_valid(form)


class DepartamentoUpdateView(RHMixin, UpdateView):
    """Editar departamento"""
    model = Departamento
    form_class = DepartamentoForm
    template_name = 'rh/departamento_form.html'
    success_url = reverse_lazy('rh:departamento_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs


# =============================================================================
# Cargos
# =============================================================================

class CargoListView(RHMixin, ListView):
    """Lista de cargos"""
    model = Cargo
    template_name = 'rh/cargo_list.html'
    context_object_name = 'cargos'
    
    def get_queryset(self):
        return Cargo.objects.filter(
            escola=self.request.user.escola
        ).annotate(
            total_funcionarios=Count('funcionarios', filter=Q(funcionarios__ativo=True))
        ).order_by('nivel', 'nome')


class CargoCreateView(RHMixin, CreateView):
    """Criar cargo"""
    model = Cargo
    form_class = CargoForm
    template_name = 'rh/cargo_form.html'
    success_url = reverse_lazy('rh:cargo_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Cargo criado com sucesso!')
        return super().form_valid(form)


class CargoUpdateView(RHMixin, UpdateView):
    """Editar cargo"""
    model = Cargo
    form_class = CargoForm
    template_name = 'rh/cargo_form.html'
    success_url = reverse_lazy('rh:cargo_list')


# =============================================================================
# Folha de Pagamento
# =============================================================================

class FolhaPagamentoListView(RHMixin, ListView):
    """Lista de folhas de pagamento"""
    model = FolhaPagamento
    template_name = 'rh/folha_list.html'
    context_object_name = 'folhas'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = FolhaPagamento.objects.filter(
            escola=self.request.user.escola
        ).order_by('-ano', '-mes')
        
        mes = self.request.GET.get('mes')
        if mes:
            queryset = queryset.filter(mes=mes)
        
        ano = self.request.GET.get('ano')
        if ano:
            queryset = queryset.filter(ano=ano)
        
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_filtro'] = FiltroFolhaPagamentoForm(self.request.GET)
        return context


class FolhaPagamentoCreateView(RHMixin, CreateView):
    """Criar folha de pagamento"""
    model = FolhaPagamento
    form_class = FolhaPagamentoForm
    template_name = 'rh/folha_form.html'
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Folha de pagamento criada com sucesso!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('rh:folha_detail', kwargs={'pk': self.object.pk})


class FolhaPagamentoDetailView(RHMixin, DetailView):
    """Detalhes da folha de pagamento"""
    model = FolhaPagamento
    template_name = 'rh/folha_detail.html'
    context_object_name = 'folha'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['itens'] = ItemFolhaPagamento.objects.filter(
            folha=self.object
        ).select_related('funcionario', 'contrato').order_by('funcionario__nome_completo')
        return context


@login_required
def gerar_itens_folha(request, pk):
    """Gerar itens da folha de pagamento"""
    folha = get_object_or_404(
        FolhaPagamento, pk=pk, escola=request.user.escola
    )
    
    if folha.status != 'rascunho':
        messages.error(request, 'Só é possível gerar itens para folhas em rascunho.')
        return redirect('rh:folha_detail', pk=pk)
    
    # Buscar funcionários ativos com contrato
    funcionarios = Funcionario.objects.filter(
        escola=request.user.escola,
        ativo=True
    ).select_related('cargo')
    
    criados = 0
    for func in funcionarios:
        contrato = func.contrato_atual
        if not contrato:
            continue
        
        # Verificar se já existe item
        if ItemFolhaPagamento.objects.filter(folha=folha, funcionario=func).exists():
            continue
        
        # Criar item
        item = ItemFolhaPagamento.objects.create(
            folha=folha,
            funcionario=func,
            contrato=contrato,
            salario_base=contrato.salario_base,
            subsidio_alimentacao=contrato.subsidio_alimentacao,
            subsidio_transporte=contrato.subsidio_transporte,
            salario_bruto=Decimal('0'),
            total_descontos=Decimal('0'),
            salario_liquido=Decimal('0'),
        )
        criados += 1
    
    messages.success(request, f'{criados} itens gerados para a folha de pagamento.')
    return redirect('rh:folha_detail', pk=pk)


@login_required
def calcular_folha(request, pk):
    """Calcular todos os valores da folha"""
    folha = get_object_or_404(
        FolhaPagamento, pk=pk, escola=request.user.escola
    )
    
    if folha.status not in ['rascunho', 'calculada']:
        messages.error(request, 'Não é possível recalcular esta folha.')
        return redirect('rh:folha_detail', pk=pk)
    
    # Calcular cada item
    itens = ItemFolhaPagamento.objects.filter(folha=folha)
    for item in itens:
        item.calcular()
    
    # Calcular totais
    folha.calcular_totais()
    folha.status = 'calculada'
    folha.data_calculo = timezone.now()
    folha.save()
    
    messages.success(request, 'Folha de pagamento calculada com sucesso!')
    return redirect('rh:folha_detail', pk=pk)


@login_required
def aprovar_folha(request, pk):
    """Aprovar folha de pagamento"""
    folha = get_object_or_404(
        FolhaPagamento, pk=pk, escola=request.user.escola
    )
    
    if folha.status != 'calculada':
        messages.error(request, 'Só é possível aprovar folhas calculadas.')
        return redirect('rh:folha_detail', pk=pk)
    
    folha.status = 'aprovada'
    folha.data_aprovacao = timezone.now()
    folha.aprovado_por = request.user
    folha.save()
    
    messages.success(request, 'Folha de pagamento aprovada!')
    return redirect('rh:folha_detail', pk=pk)


@login_required
def pagar_folha(request, pk):
    """Marcar folha como paga"""
    folha = get_object_or_404(
        FolhaPagamento, pk=pk, escola=request.user.escola
    )
    
    if folha.status != 'aprovada':
        messages.error(request, 'Só é possível pagar folhas aprovadas.')
        return redirect('rh:folha_detail', pk=pk)
    
    folha.status = 'paga'
    folha.data_pagamento = date.today()
    folha.save()
    
    # Marcar todos os itens como pagos
    folha.itens.update(pago=True, data_pagamento=date.today())
    
    messages.success(request, 'Folha de pagamento marcada como paga!')
    return redirect('rh:folha_detail', pk=pk)


@login_required
def editar_item_folha(request, pk):
    """Editar item da folha de pagamento"""
    item = get_object_or_404(
        ItemFolhaPagamento, pk=pk, folha__escola=request.user.escola
    )
    
    if item.folha.status not in ['rascunho', 'calculada']:
        messages.error(request, 'Não é possível editar este item.')
        return redirect('rh:folha_detail', pk=item.folha_id)
    
    if request.method == 'POST':
        form = ItemFolhaPagamentoForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            # Recalcular
            item.calcular()
            item.folha.calcular_totais()
            messages.success(request, 'Item atualizado com sucesso!')
            return redirect('rh:folha_detail', pk=item.folha_id)
    else:
        form = ItemFolhaPagamentoForm(instance=item)
    
    return render(request, 'rh/item_folha_form.html', {
        'form': form,
        'item': item
    })


# =============================================================================
# Férias
# =============================================================================

class FeriasListView(RHMixin, ListView):
    """Lista de férias"""
    model = Ferias
    template_name = 'rh/ferias_list.html'
    context_object_name = 'ferias_list'
    paginate_by = 20
    
    def get_queryset(self):
        return Ferias.objects.filter(
            funcionario__escola=self.request.user.escola
        ).select_related('funcionario').order_by('-ano_referencia', '-data_inicio')


class FeriasCreateView(LoginRequiredMixin, CreateView):
    """Solicitar férias"""
    model = Ferias
    form_class = FeriasForm
    template_name = 'rh/ferias_form.html'
    success_url = reverse_lazy('rh:ferias_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Solicitação de férias registrada!')
        return super().form_valid(form)


@login_required
def aprovar_ferias(request, pk):
    """Aprovar férias"""
    ferias = get_object_or_404(
        Ferias, pk=pk, funcionario__escola=request.user.escola
    )
    
    if ferias.status != 'solicitada':
        messages.error(request, 'Esta solicitação não pode ser aprovada.')
        return redirect('rh:ferias_list')
    
    ferias.status = 'aprovada'
    ferias.aprovado_por = request.user
    ferias.data_aprovacao = timezone.now()
    ferias.save()
    
    messages.success(request, 'Férias aprovadas!')
    return redirect('rh:ferias_list')


@login_required
def rejeitar_ferias(request, pk):
    """Rejeitar férias"""
    ferias = get_object_or_404(
        Ferias, pk=pk, funcionario__escola=request.user.escola
    )
    
    if ferias.status != 'solicitada':
        messages.error(request, 'Esta solicitação não pode ser rejeitada.')
        return redirect('rh:ferias_list')
    
    ferias.status = 'rejeitada'
    ferias.save()
    
    messages.success(request, 'Férias rejeitadas.')
    return redirect('rh:ferias_list')


# =============================================================================
# Faltas
# =============================================================================

class FaltaListView(RHMixin, ListView):
    """Lista de faltas"""
    model = Falta
    template_name = 'rh/falta_list.html'
    context_object_name = 'faltas'
    paginate_by = 30
    
    def get_queryset(self):
        return Falta.objects.filter(
            funcionario__escola=self.request.user.escola
        ).select_related('funcionario').order_by('-data')


class FaltaCreateView(LoginRequiredMixin, CreateView):
    """Registrar falta"""
    model = Falta
    form_class = FaltaForm
    template_name = 'rh/falta_form.html'
    success_url = reverse_lazy('rh:falta_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Falta registrada com sucesso!')
        return super().form_valid(form)


# =============================================================================
# Ponto
# =============================================================================

class RegistroPontoListView(RHMixin, ListView):
    """Lista de registros de ponto"""
    model = RegistroPonto
    template_name = 'rh/ponto_list.html'
    context_object_name = 'registros'
    paginate_by = 50
    
    def get_queryset(self):
        queryset = RegistroPonto.objects.filter(
            funcionario__escola=self.request.user.escola
        ).select_related('funcionario').order_by('-data', '-hora')
        
        data = self.request.GET.get('data')
        if data:
            queryset = queryset.filter(data=data)
        
        funcionario = self.request.GET.get('funcionario')
        if funcionario:
            queryset = queryset.filter(funcionario_id=funcionario)
        
        return queryset


@login_required
def registrar_ponto(request):
    """Registrar ponto (manual)"""
    escola = request.user.escola
    
    if request.method == 'POST':
        form = RegistroPontoForm(request.POST, escola=escola)
        if form.is_valid():
            registro = form.save(commit=False)
            registro.manual = True
            registro.registrado_por = request.user
            registro.save()
            messages.success(request, 'Ponto registrado com sucesso!')
            return redirect('rh:ponto_list')
    else:
        form = RegistroPontoForm(escola=escola)
    
    return render(request, 'rh/ponto_form.html', {'form': form})


# =============================================================================
# Avisos/Advertências
# =============================================================================

class AvisoListView(RHMixin, ListView):
    """Lista de avisos/advertências"""
    model = Aviso
    template_name = 'rh/aviso_list.html'
    context_object_name = 'avisos'
    paginate_by = 20
    
    def get_queryset(self):
        return Aviso.objects.filter(
            funcionario__escola=self.request.user.escola
        ).select_related('funcionario').order_by('-data')


class AvisoCreateView(LoginRequiredMixin, CreateView):
    """Registrar aviso"""
    model = Aviso
    form_class = AvisoForm
    template_name = 'rh/aviso_form.html'
    success_url = reverse_lazy('rh:aviso_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        form.instance.aplicado_por = self.request.user
        messages.success(self.request, 'Aviso registrado com sucesso!')
        return super().form_valid(form)


# =============================================================================
# Tabela IRT
# =============================================================================

class TabelaIRTListView(RHMixin, ListView):
    """Lista de tabelas IRT"""
    model = TabelaIRT
    template_name = 'rh/tabela_irt_list.html'
    context_object_name = 'tabelas'
    
    def get_queryset(self):
        return TabelaIRT.objects.filter(
            escola=self.request.user.escola
        ).order_by('-ano', 'escalao')


@login_required
def criar_tabela_irt_2024(request):
    """Criar tabela IRT 2024 padrão"""
    escola = request.user.escola
    ano = 2024
    
    # Verificar se já existe
    if TabelaIRT.objects.filter(escola=escola, ano=ano).exists():
        messages.warning(request, f'Tabela IRT {ano} já existe.')
        return redirect('rh:tabela_irt_list')
    
    # Tabela IRT Angola 2024
    escaloes = [
        (1, Decimal('0'), Decimal('70000'), Decimal('0'), Decimal('0')),
        (2, Decimal('70001'), Decimal('100000'), Decimal('10'), Decimal('7000')),
        (3, Decimal('100001'), Decimal('150000'), Decimal('13'), Decimal('10000')),
        (4, Decimal('150001'), Decimal('200000'), Decimal('16'), Decimal('14500')),
        (5, Decimal('200001'), Decimal('300000'), Decimal('18'), Decimal('18500')),
        (6, Decimal('300001'), Decimal('500000'), Decimal('19'), Decimal('21500')),
        (7, Decimal('500001'), Decimal('1000000'), Decimal('20'), Decimal('26500')),
        (8, Decimal('1000001'), Decimal('1500000'), Decimal('21'), Decimal('36500')),
        (9, Decimal('1500001'), Decimal('2000000'), Decimal('22'), Decimal('51500')),
        (10, Decimal('2000001'), None, Decimal('25'), Decimal('111500')),
    ]
    
    for escalao, lim_inf, lim_sup, taxa, parcela in escaloes:
        TabelaIRT.objects.create(
            escola=escola,
            ano=ano,
            escalao=escalao,
            limite_inferior=lim_inf,
            limite_superior=lim_sup,
            taxa=taxa,
            parcela_abater=parcela
        )
    
    messages.success(request, f'Tabela IRT {ano} criada com sucesso!')
    return redirect('rh:tabela_irt_list')


# =============================================================================
# Configurações
# =============================================================================

@login_required
def configuracao_rh(request):
    """Configurações de RH"""
    escola = request.user.escola
    
    config, created = ConfiguracaoRH.objects.get_or_create(escola=escola)
    
    if request.method == 'POST':
        form = ConfiguracaoRHForm(request.POST, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configurações salvas com sucesso!')
            return redirect('rh:configuracao')
    else:
        form = ConfiguracaoRHForm(instance=config)
    
    return render(request, 'rh/configuracao.html', {'form': form})


# =============================================================================
# Relatórios
# =============================================================================

class RelatorioFuncionariosView(LoginRequiredMixin, TemplateView):
    """Relatório de funcionários"""
    template_name = 'rh/relatorios/funcionarios.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        context['total'] = Funcionario.objects.filter(escola=escola, ativo=True).count()
        
        context['por_tipo'] = Funcionario.objects.filter(
            escola=escola, ativo=True
        ).values('tipo').annotate(total=Count('id'))
        
        context['por_genero'] = Funcionario.objects.filter(
            escola=escola, ativo=True
        ).values('genero').annotate(total=Count('id'))
        
        context['por_departamento'] = Funcionario.objects.filter(
            escola=escola, ativo=True
        ).values('departamento__nome').annotate(total=Count('id'))
        
        # Média salarial por cargo
        context['media_salarial'] = Contrato.objects.filter(
            funcionario__escola=escola, ativo=True
        ).values('funcionario__cargo__nome').annotate(
            media=Avg('salario_base')
        )
        
        return context


class RelatorioFolhaPagamentoView(LoginRequiredMixin, TemplateView):
    """Relatório consolidado de folhas de pagamento"""
    template_name = 'rh/relatorios/folha_consolidado.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        ano = self.request.GET.get('ano', date.today().year)
        
        context['ano'] = ano
        context['folhas'] = FolhaPagamento.objects.filter(
            escola=escola, ano=ano
        ).order_by('mes')
        
        # Totais do ano
        totais = FolhaPagamento.objects.filter(
            escola=escola, ano=ano, status='paga'
        ).aggregate(
            total_bruto=Coalesce(Sum('total_bruto'), Decimal('0')),
            total_inss_trab=Coalesce(Sum('total_inss_trabalhador'), Decimal('0')),
            total_inss_ent=Coalesce(Sum('total_inss_entidade'), Decimal('0')),
            total_irt=Coalesce(Sum('total_irt'), Decimal('0')),
            total_liquido=Coalesce(Sum('total_liquido'), Decimal('0')),
        )
        
        context.update(totais)
        
        return context


# =============================================================================
# API JSON
# =============================================================================

@login_required
def api_funcionarios_json(request):
    """API JSON de funcionários"""
    escola = request.user.escola
    funcionarios = Funcionario.objects.filter(
        escola=escola, ativo=True
    ).values('id', 'numero_funcionario', 'nome_completo', 'cargo__nome')
    
    return JsonResponse(list(funcionarios), safe=False)


@login_required
def api_calcular_irt(request):
    """API para calcular IRT"""
    escola = request.user.escola
    salario = Decimal(request.GET.get('salario', '0'))
    ano = int(request.GET.get('ano', date.today().year))
    
    irt = TabelaIRT.calcular_irt(escola, ano, salario)
    
    return JsonResponse({
        'salario': float(salario),
        'irt': float(irt),
        'liquido': float(salario - irt)
    })
