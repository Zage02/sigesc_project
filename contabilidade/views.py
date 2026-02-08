# -*- coding: utf-8 -*-
"""
Views do Módulo de Contabilidade
Sistema de Gestão Escolar - Angola
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.generic import (
    ListView, CreateView, UpdateView, DetailView, DeleteView, TemplateView
)
from django.urls import reverse_lazy
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Q
from django.db.models.functions import Coalesce
from django.utils import timezone
from decimal import Decimal
from datetime import date, datetime
import json

from .models import (
    ClasseConta, GrupoConta, PlanoConta, CentroCusto,
    ExercicioFiscal, PeriodoContabil, TipoDocumento,
    Lancamento, LancamentoItem, SaldoConta, LancamentoModelo,
    LancamentoModeloItem, ConfiguracaoContabil
)
from .forms import (
    ClasseContaForm, GrupoContaForm, PlanoContaForm, CentroCustoForm,
    ExercicioFiscalForm, PeriodoContabilForm, TipoDocumentoForm,
    LancamentoForm, LancamentoItemForm, LancamentoItemFormSet,
    LancamentoModeloForm, LancamentoModeloItemFormSet,
    ConfiguracaoContabilForm, FiltroBalanceteForm, FiltroDREForm,
    FiltroBalancoForm, FiltroRazaoForm, FiltroDiarioForm
)


class ContabilidadeMixin(LoginRequiredMixin):
    """Mixin base para views de contabilidade"""
    
    def get_escola(self):
        return self.request.user.escola
    
    def get_queryset(self):
        return super().get_queryset().filter(escola=self.get_escola())


# =============================================================================
# Dashboard Contábil
# =============================================================================

class DashboardContabilidadeView(LoginRequiredMixin, TemplateView):
    """Dashboard do módulo de contabilidade"""
    template_name = 'contabilidade/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        # Exercício atual
        exercicio_atual = ExercicioFiscal.objects.filter(
            escola=escola, atual=True
        ).first()
        
        if exercicio_atual:
            # Período atual
            periodo_atual = PeriodoContabil.objects.filter(
                exercicio=exercicio_atual,
                status='aberto'
            ).first()
            
            # Total de lançamentos no período
            lancamentos_periodo = Lancamento.objects.filter(
                escola=escola,
                periodo=periodo_atual,
                status='confirmado'
            ).count() if periodo_atual else 0
            
            # Receitas do período (classe 6)
            receitas = LancamentoItem.objects.filter(
                lancamento__escola=escola,
                lancamento__periodo=periodo_atual,
                lancamento__status='confirmado',
                conta__codigo__startswith='6',
                tipo='C'
            ).aggregate(
                total=Coalesce(Sum('valor'), Decimal('0'))
            )['total'] if periodo_atual else Decimal('0')
            
            # Despesas do período (classe 7)
            despesas = LancamentoItem.objects.filter(
                lancamento__escola=escola,
                lancamento__periodo=periodo_atual,
                lancamento__status='confirmado',
                conta__codigo__startswith='7',
                tipo='D'
            ).aggregate(
                total=Coalesce(Sum('valor'), Decimal('0'))
            )['total'] if periodo_atual else Decimal('0')
            
            # Resultado do período
            resultado = receitas - despesas
            
            # Últimos lançamentos
            ultimos_lancamentos = Lancamento.objects.filter(
                escola=escola
            ).order_by('-data_lancamento', '-id')[:10]
            
            context.update({
                'exercicio_atual': exercicio_atual,
                'periodo_atual': periodo_atual,
                'lancamentos_periodo': lancamentos_periodo,
                'receitas': receitas,
                'despesas': despesas,
                'resultado': resultado,
                'ultimos_lancamentos': ultimos_lancamentos,
            })
        
        # Total de contas
        context['total_contas'] = PlanoConta.objects.filter(
            escola=escola, ativo=True
        ).count()
        
        # Lançamentos pendentes
        context['lancamentos_pendentes'] = Lancamento.objects.filter(
            escola=escola, status='rascunho'
        ).count()
        
        return context


# =============================================================================
# Plano de Contas
# =============================================================================

class PlanoContaListView(ContabilidadeMixin, ListView):
    """Lista de contas do plano de contas"""
    model = PlanoConta
    template_name = 'contabilidade/plano_conta_list.html'
    context_object_name = 'contas'
    
    def get_queryset(self):
        queryset = PlanoConta.objects.filter(
            escola=self.request.user.escola
        ).order_by('codigo')
        
        # Filtros
        busca = self.request.GET.get('busca')
        if busca:
            queryset = queryset.filter(
                Q(codigo__icontains=busca) |
                Q(nome__icontains=busca)
            )
        
        tipo = self.request.GET.get('tipo')
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        
        natureza = self.request.GET.get('natureza')
        if natureza:
            queryset = queryset.filter(natureza=natureza)
        
        classe = self.request.GET.get('classe')
        if classe:
            queryset = queryset.filter(codigo__startswith=classe)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['classes'] = ClasseConta.objects.all()
        return context


class PlanoContaCreateView(ContabilidadeMixin, CreateView):
    """Criar nova conta"""
    model = PlanoConta
    form_class = PlanoContaForm
    template_name = 'contabilidade/plano_conta_form.html'
    success_url = reverse_lazy('contabilidade:plano_conta_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Conta criada com sucesso!')
        return super().form_valid(form)


class PlanoContaUpdateView(ContabilidadeMixin, UpdateView):
    """Editar conta"""
    model = PlanoConta
    form_class = PlanoContaForm
    template_name = 'contabilidade/plano_conta_form.html'
    success_url = reverse_lazy('contabilidade:plano_conta_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Conta atualizada com sucesso!')
        return super().form_valid(form)


class PlanoContaDetailView(ContabilidadeMixin, DetailView):
    """Detalhes da conta"""
    model = PlanoConta
    template_name = 'contabilidade/plano_conta_detail.html'
    context_object_name = 'conta'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Últimos lançamentos da conta
        context['lancamentos'] = LancamentoItem.objects.filter(
            conta=self.object,
            lancamento__status='confirmado'
        ).order_by('-lancamento__data_lancamento')[:20]
        
        # Subcontas
        context['subcontas'] = PlanoConta.objects.filter(
            escola=self.request.user.escola,
            conta_pai=self.object
        ).order_by('codigo')
        
        return context


# =============================================================================
# Centro de Custo
# =============================================================================

class CentroCustoListView(ContabilidadeMixin, ListView):
    """Lista de centros de custo"""
    model = CentroCusto
    template_name = 'contabilidade/centro_custo_list.html'
    context_object_name = 'centros'


class CentroCustoCreateView(ContabilidadeMixin, CreateView):
    """Criar centro de custo"""
    model = CentroCusto
    form_class = CentroCustoForm
    template_name = 'contabilidade/centro_custo_form.html'
    success_url = reverse_lazy('contabilidade:centro_custo_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Centro de custo criado com sucesso!')
        return super().form_valid(form)


class CentroCustoUpdateView(ContabilidadeMixin, UpdateView):
    """Editar centro de custo"""
    model = CentroCusto
    form_class = CentroCustoForm
    template_name = 'contabilidade/centro_custo_form.html'
    success_url = reverse_lazy('contabilidade:centro_custo_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Centro de custo atualizado com sucesso!')
        return super().form_valid(form)


# =============================================================================
# Exercício Fiscal
# =============================================================================

class ExercicioFiscalListView(ContabilidadeMixin, ListView):
    """Lista de exercícios fiscais"""
    model = ExercicioFiscal
    template_name = 'contabilidade/exercicio_list.html'
    context_object_name = 'exercicios'


class ExercicioFiscalCreateView(ContabilidadeMixin, CreateView):
    """Criar exercício fiscal"""
    model = ExercicioFiscal
    form_class = ExercicioFiscalForm
    template_name = 'contabilidade/exercicio_form.html'
    success_url = reverse_lazy('contabilidade:exercicio_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Exercício fiscal criado com sucesso!')
        return super().form_valid(form)


class ExercicioFiscalDetailView(ContabilidadeMixin, DetailView):
    """Detalhes do exercício fiscal"""
    model = ExercicioFiscal
    template_name = 'contabilidade/exercicio_detail.html'
    context_object_name = 'exercicio'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['periodos'] = PeriodoContabil.objects.filter(
            exercicio=self.object
        ).order_by('numero')
        return context


@login_required
def gerar_periodos_exercicio(request, pk):
    """Gerar os 12 períodos do exercício automaticamente"""
    exercicio = get_object_or_404(
        ExercicioFiscal, pk=pk, escola=request.user.escola
    )
    
    if PeriodoContabil.objects.filter(exercicio=exercicio).exists():
        messages.warning(request, 'Este exercício já possui períodos criados.')
        return redirect('contabilidade:exercicio_detail', pk=pk)
    
    # Gerar 12 meses
    meses = [
        'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
        'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
    ]
    
    from calendar import monthrange
    
    for i, mes in enumerate(meses, 1):
        ano = exercicio.ano
        _, ultimo_dia = monthrange(ano, i)
        
        PeriodoContabil.objects.create(
            exercicio=exercicio,
            numero=i,
            nome=f'{mes}/{ano}',
            data_inicio=date(ano, i, 1),
            data_fim=date(ano, i, ultimo_dia),
            status='aberto' if i == 1 else 'aberto'
        )
    
    messages.success(request, 'Períodos gerados com sucesso!')
    return redirect('contabilidade:exercicio_detail', pk=pk)


# =============================================================================
# Lançamentos Contábeis
# =============================================================================

class LancamentoListView(ContabilidadeMixin, ListView):
    """Lista de lançamentos"""
    model = Lancamento
    template_name = 'contabilidade/lancamento_list.html'
    context_object_name = 'lancamentos'
    paginate_by = 50
    
    def get_queryset(self):
        queryset = Lancamento.objects.filter(
            escola=self.request.user.escola
        ).order_by('-data_lancamento', '-numero')
        
        # Filtros
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        periodo = self.request.GET.get('periodo')
        if periodo:
            queryset = queryset.filter(periodo_id=periodo)
        
        data_inicio = self.request.GET.get('data_inicio')
        data_fim = self.request.GET.get('data_fim')
        if data_inicio and data_fim:
            queryset = queryset.filter(
                data_lancamento__range=[data_inicio, data_fim]
            )
        
        busca = self.request.GET.get('busca')
        if busca:
            queryset = queryset.filter(
                Q(numero__icontains=busca) |
                Q(historico__icontains=busca)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        context['periodos'] = PeriodoContabil.objects.filter(
            exercicio__escola=escola,
            exercicio__atual=True
        ).order_by('numero')
        
        return context


class LancamentoCreateView(LoginRequiredMixin, CreateView):
    """Criar novo lançamento"""
    model = Lancamento
    form_class = LancamentoForm
    template_name = 'contabilidade/lancamento_form.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        if self.request.POST:
            context['itens_formset'] = LancamentoItemFormSet(
                self.request.POST,
                instance=self.object,
                form_kwargs={'escola': escola}
            )
        else:
            context['itens_formset'] = LancamentoItemFormSet(
                instance=self.object,
                form_kwargs={'escola': escola}
            )
        
        context['contas'] = PlanoConta.objects.filter(
            escola=escola, aceita_lancamento=True, ativo=True
        ).order_by('codigo')
        
        return context
    
    def form_valid(self, form):
        context = self.get_context_data()
        itens_formset = context['itens_formset']
        escola = self.request.user.escola
        
        if itens_formset.is_valid():
            # Salvar lançamento
            form.instance.escola = escola
            form.instance.criado_por = self.request.user
            
            # Buscar período correspondente
            data_lancamento = form.cleaned_data['data_lancamento']
            periodo = PeriodoContabil.objects.filter(
                exercicio__escola=escola,
                data_inicio__lte=data_lancamento,
                data_fim__gte=data_lancamento
            ).first()
            
            if not periodo:
                messages.error(
                    self.request,
                    'Não há período contábil aberto para esta data.'
                )
                return self.form_invalid(form)
            
            if periodo.status == 'fechado':
                messages.error(
                    self.request,
                    'O período contábil está fechado.'
                )
                return self.form_invalid(form)
            
            form.instance.periodo = periodo
            self.object = form.save()
            
            # Salvar itens
            itens_formset.instance = self.object
            itens_formset.save()
            
            # Verificar se débitos = créditos
            self.object.calcular_totais()
            
            if self.object.total_debito != self.object.total_credito:
                messages.warning(
                    self.request,
                    f'Lançamento salvo como rascunho. '
                    f'Débitos ({self.object.total_debito}) ≠ '
                    f'Créditos ({self.object.total_credito}).'
                )
            else:
                messages.success(self.request, 'Lançamento criado com sucesso!')
            
            return redirect('contabilidade:lancamento_detail', pk=self.object.pk)
        else:
            return self.form_invalid(form)
    
    def get_success_url(self):
        return reverse_lazy('contabilidade:lancamento_detail', kwargs={'pk': self.object.pk})


class LancamentoDetailView(ContabilidadeMixin, DetailView):
    """Detalhes do lançamento"""
    model = Lancamento
    template_name = 'contabilidade/lancamento_detail.html'
    context_object_name = 'lancamento'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['itens'] = LancamentoItem.objects.filter(
            lancamento=self.object
        ).order_by('tipo', 'id')
        return context


class LancamentoUpdateView(LoginRequiredMixin, UpdateView):
    """Editar lançamento"""
    model = Lancamento
    form_class = LancamentoForm
    template_name = 'contabilidade/lancamento_form.html'
    
    def get_queryset(self):
        return Lancamento.objects.filter(
            escola=self.request.user.escola,
            status='rascunho'
        )
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        if self.request.POST:
            context['itens_formset'] = LancamentoItemFormSet(
                self.request.POST,
                instance=self.object,
                form_kwargs={'escola': escola}
            )
        else:
            context['itens_formset'] = LancamentoItemFormSet(
                instance=self.object,
                form_kwargs={'escola': escola}
            )
        
        context['contas'] = PlanoConta.objects.filter(
            escola=escola, aceita_lancamento=True, ativo=True
        ).order_by('codigo')
        
        return context
    
    def form_valid(self, form):
        context = self.get_context_data()
        itens_formset = context['itens_formset']
        
        if itens_formset.is_valid():
            self.object = form.save()
            itens_formset.save()
            
            # Recalcular totais
            self.object.calcular_totais()
            
            messages.success(self.request, 'Lançamento atualizado com sucesso!')
            return redirect('contabilidade:lancamento_detail', pk=self.object.pk)
        else:
            return self.form_invalid(form)


@login_required
def confirmar_lancamento(request, pk):
    """Confirmar lançamento contábil"""
    lancamento = get_object_or_404(
        Lancamento,
        pk=pk,
        escola=request.user.escola,
        status='rascunho'
    )
    
    # Verificar se está balanceado
    if lancamento.total_debito != lancamento.total_credito:
        messages.error(
            request,
            'Não é possível confirmar. Débitos e créditos não estão balanceados.'
        )
        return redirect('contabilidade:lancamento_detail', pk=pk)
    
    lancamento.status = 'confirmado'
    lancamento.save()
    
    messages.success(request, 'Lançamento confirmado com sucesso!')
    return redirect('contabilidade:lancamento_detail', pk=pk)


@login_required
def estornar_lancamento(request, pk):
    """Estornar lançamento contábil"""
    lancamento = get_object_or_404(
        Lancamento,
        pk=pk,
        escola=request.user.escola,
        status='confirmado'
    )
    
    # Criar lançamento de estorno
    estorno = Lancamento.objects.create(
        escola=lancamento.escola,
        periodo=lancamento.periodo,
        tipo_documento=lancamento.tipo_documento,
        data_lancamento=date.today(),
        data_competencia=lancamento.data_competencia,
        historico=f'ESTORNO: {lancamento.historico}',
        documento_referencia=lancamento.numero,
        criado_por=request.user,
        status='confirmado'
    )
    
    # Inverter os itens (débito vira crédito e vice-versa)
    for item in lancamento.itens.all():
        LancamentoItem.objects.create(
            lancamento=estorno,
            conta=item.conta,
            tipo='C' if item.tipo == 'D' else 'D',
            valor=item.valor,
            historico=f'Estorno: {item.historico or ""}',
            centro_custo=item.centro_custo
        )
    
    estorno.calcular_totais()
    
    # Marcar original como estornado
    lancamento.status = 'estornado'
    lancamento.save()
    
    messages.success(
        request,
        f'Lançamento estornado. Novo lançamento: {estorno.numero}'
    )
    return redirect('contabilidade:lancamento_detail', pk=estorno.pk)


# =============================================================================
# Relatórios Contábeis
# =============================================================================

class BalanceteView(LoginRequiredMixin, TemplateView):
    """Balancete de Verificação"""
    template_name = 'contabilidade/relatorios/balancete.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        form = FiltroBalanceteForm(self.request.GET or None, escola=escola)
        context['form'] = form
        
        if form.is_valid():
            exercicio = form.cleaned_data['exercicio']
            periodo_inicio = form.cleaned_data['periodo_inicio']
            periodo_fim = form.cleaned_data['periodo_fim']
            nivel = form.cleaned_data['nivel']
            
            # Buscar contas
            contas = PlanoConta.objects.filter(
                escola=escola, ativo=True
            ).order_by('codigo')
            
            if nivel != '0':
                # Filtrar por nível
                contas = [c for c in contas if len(c.codigo.replace('.', '')) <= int(nivel)]
            
            balancete = []
            total_debitos = Decimal('0')
            total_creditos = Decimal('0')
            
            for conta in contas:
                # Calcular movimentação no período
                itens = LancamentoItem.objects.filter(
                    conta=conta,
                    lancamento__status='confirmado',
                    lancamento__periodo__numero__gte=periodo_inicio.numero,
                    lancamento__periodo__numero__lte=periodo_fim.numero,
                    lancamento__periodo__exercicio=exercicio
                )
                
                debitos = itens.filter(tipo='D').aggregate(
                    total=Coalesce(Sum('valor'), Decimal('0'))
                )['total']
                
                creditos = itens.filter(tipo='C').aggregate(
                    total=Coalesce(Sum('valor'), Decimal('0'))
                )['total']
                
                # Calcular saldo
                if conta.natureza == 'D':
                    saldo = debitos - creditos
                else:
                    saldo = creditos - debitos
                
                if debitos > 0 or creditos > 0:
                    balancete.append({
                        'conta': conta,
                        'debitos': debitos,
                        'creditos': creditos,
                        'saldo': saldo,
                        'saldo_devedor': saldo if saldo > 0 else Decimal('0'),
                        'saldo_credor': abs(saldo) if saldo < 0 else Decimal('0'),
                    })
                    
                    total_debitos += debitos
                    total_creditos += creditos
            
            context['balancete'] = balancete
            context['total_debitos'] = total_debitos
            context['total_creditos'] = total_creditos
            context['diferenca'] = total_debitos - total_creditos
        
        return context


class DREView(LoginRequiredMixin, TemplateView):
    """Demonstração do Resultado do Exercício"""
    template_name = 'contabilidade/relatorios/dre.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        form = FiltroDREForm(self.request.GET or None, escola=escola)
        context['form'] = form
        
        if form.is_valid():
            exercicio = form.cleaned_data['exercicio']
            
            # Filtro de período
            filtro_periodo = Q(
                lancamento__periodo__exercicio=exercicio,
                lancamento__status='confirmado'
            )
            
            # RECEITAS (Classe 6)
            receitas = []
            contas_receita = PlanoConta.objects.filter(
                escola=escola,
                codigo__startswith='6',
                tipo='A'
            ).order_by('codigo')
            
            total_receitas = Decimal('0')
            
            for conta in contas_receita:
                valor = LancamentoItem.objects.filter(
                    filtro_periodo,
                    conta=conta,
                    tipo='C'
                ).aggregate(
                    total=Coalesce(Sum('valor'), Decimal('0'))
                )['total']
                
                if valor > 0:
                    receitas.append({'conta': conta, 'valor': valor})
                    total_receitas += valor
            
            # CUSTOS E DESPESAS (Classe 7)
            despesas = []
            contas_despesa = PlanoConta.objects.filter(
                escola=escola,
                codigo__startswith='7',
                tipo='A'
            ).order_by('codigo')
            
            total_despesas = Decimal('0')
            
            for conta in contas_despesa:
                valor = LancamentoItem.objects.filter(
                    filtro_periodo,
                    conta=conta,
                    tipo='D'
                ).aggregate(
                    total=Coalesce(Sum('valor'), Decimal('0'))
                )['total']
                
                if valor > 0:
                    despesas.append({'conta': conta, 'valor': valor})
                    total_despesas += valor
            
            # Resultado
            resultado = total_receitas - total_despesas
            
            context.update({
                'exercicio': exercicio,
                'receitas': receitas,
                'despesas': despesas,
                'total_receitas': total_receitas,
                'total_despesas': total_despesas,
                'resultado': resultado,
                'lucro': resultado > 0,
            })
        
        return context


class BalancoPatrimonialView(LoginRequiredMixin, TemplateView):
    """Balanço Patrimonial"""
    template_name = 'contabilidade/relatorios/balanco.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        form = FiltroBalancoForm(self.request.GET or None, escola=escola)
        context['form'] = form
        
        if form.is_valid():
            exercicio = form.cleaned_data['exercicio']
            data_base = form.cleaned_data['data_base']
            
            # Função para calcular saldo de grupo de contas
            def calcular_grupo(prefixo):
                contas = PlanoConta.objects.filter(
                    escola=escola,
                    codigo__startswith=prefixo,
                    tipo='A'
                )
                
                itens = []
                total = Decimal('0')
                
                for conta in contas:
                    lancamentos = LancamentoItem.objects.filter(
                        conta=conta,
                        lancamento__status='confirmado',
                        lancamento__data_lancamento__lte=data_base
                    )
                    
                    debitos = lancamentos.filter(tipo='D').aggregate(
                        total=Coalesce(Sum('valor'), Decimal('0'))
                    )['total']
                    
                    creditos = lancamentos.filter(tipo='C').aggregate(
                        total=Coalesce(Sum('valor'), Decimal('0'))
                    )['total']
                    
                    if conta.natureza == 'D':
                        saldo = debitos - creditos
                    else:
                        saldo = creditos - debitos
                    
                    if saldo != 0:
                        itens.append({'conta': conta, 'saldo': abs(saldo)})
                        total += abs(saldo)
                
                return itens, total
            
            # ATIVO
            # Meios Fixos (1)
            meios_fixos, total_meios_fixos = calcular_grupo('1')
            # Existências (2)
            existencias, total_existencias = calcular_grupo('2')
            # Terceiros Devedores (3 - devedores)
            terceiros_dev, total_terceiros_dev = calcular_grupo('3')
            # Meios Monetários (4)
            meios_monetarios, total_meios_monetarios = calcular_grupo('4')
            
            total_ativo = (total_meios_fixos + total_existencias + 
                          total_terceiros_dev + total_meios_monetarios)
            
            # PASSIVO + CAPITAL PRÓPRIO
            # Capital (5)
            capital, total_capital = calcular_grupo('5')
            # Resultado do exercício (8)
            resultado_conta, total_resultado = calcular_grupo('8')
            
            total_passivo_cp = total_capital + total_resultado
            
            context.update({
                'data_base': data_base,
                'meios_fixos': meios_fixos,
                'total_meios_fixos': total_meios_fixos,
                'existencias': existencias,
                'total_existencias': total_existencias,
                'terceiros_dev': terceiros_dev,
                'total_terceiros_dev': total_terceiros_dev,
                'meios_monetarios': meios_monetarios,
                'total_meios_monetarios': total_meios_monetarios,
                'total_ativo': total_ativo,
                'capital': capital,
                'total_capital': total_capital,
                'total_passivo_cp': total_passivo_cp,
            })
        
        return context


class RazaoAnaliticoView(LoginRequiredMixin, TemplateView):
    """Razão Analítico de Conta"""
    template_name = 'contabilidade/relatorios/razao.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        form = FiltroRazaoForm(self.request.GET or None, escola=escola)
        context['form'] = form
        
        if form.is_valid():
            conta = form.cleaned_data['conta']
            data_inicio = form.cleaned_data['data_inicio']
            data_fim = form.cleaned_data['data_fim']
            
            # Saldo anterior
            saldo_anterior_itens = LancamentoItem.objects.filter(
                conta=conta,
                lancamento__status='confirmado',
                lancamento__data_lancamento__lt=data_inicio
            )
            
            debitos_ant = saldo_anterior_itens.filter(tipo='D').aggregate(
                total=Coalesce(Sum('valor'), Decimal('0'))
            )['total']
            
            creditos_ant = saldo_anterior_itens.filter(tipo='C').aggregate(
                total=Coalesce(Sum('valor'), Decimal('0'))
            )['total']
            
            if conta.natureza == 'D':
                saldo_anterior = debitos_ant - creditos_ant
            else:
                saldo_anterior = creditos_ant - debitos_ant
            
            # Movimentação do período
            movimentos = LancamentoItem.objects.filter(
                conta=conta,
                lancamento__status='confirmado',
                lancamento__data_lancamento__range=[data_inicio, data_fim]
            ).order_by('lancamento__data_lancamento', 'lancamento__numero')
            
            razao = []
            saldo = saldo_anterior
            
            for mov in movimentos:
                if conta.natureza == 'D':
                    if mov.tipo == 'D':
                        saldo += mov.valor
                    else:
                        saldo -= mov.valor
                else:
                    if mov.tipo == 'C':
                        saldo += mov.valor
                    else:
                        saldo -= mov.valor
                
                razao.append({
                    'data': mov.lancamento.data_lancamento,
                    'numero': mov.lancamento.numero,
                    'historico': mov.historico or mov.lancamento.historico,
                    'debito': mov.valor if mov.tipo == 'D' else None,
                    'credito': mov.valor if mov.tipo == 'C' else None,
                    'saldo': saldo,
                })
            
            context.update({
                'conta': conta,
                'data_inicio': data_inicio,
                'data_fim': data_fim,
                'saldo_anterior': saldo_anterior,
                'razao': razao,
                'saldo_final': saldo,
            })
        
        return context


class LivroDiarioView(LoginRequiredMixin, TemplateView):
    """Livro Diário"""
    template_name = 'contabilidade/relatorios/diario.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        
        form = FiltroDiarioForm(self.request.GET or None, escola=escola)
        context['form'] = form
        
        if form.is_valid():
            data_inicio = form.cleaned_data['data_inicio']
            data_fim = form.cleaned_data['data_fim']
            tipo_documento = form.cleaned_data.get('tipo_documento')
            
            lancamentos = Lancamento.objects.filter(
                escola=escola,
                status='confirmado',
                data_lancamento__range=[data_inicio, data_fim]
            ).order_by('data_lancamento', 'numero')
            
            if tipo_documento:
                lancamentos = lancamentos.filter(tipo_documento=tipo_documento)
            
            diario = []
            for lanc in lancamentos:
                itens = LancamentoItem.objects.filter(
                    lancamento=lanc
                ).order_by('tipo', 'id')
                
                diario.append({
                    'lancamento': lanc,
                    'itens': itens,
                })
            
            context.update({
                'data_inicio': data_inicio,
                'data_fim': data_fim,
                'diario': diario,
            })
        
        return context


# =============================================================================
# Configuração Contábil
# =============================================================================

@login_required
def configuracao_contabil(request):
    """Configuração contábil da escola"""
    escola = request.user.escola
    
    config, created = ConfiguracaoContabil.objects.get_or_create(escola=escola)
    
    if request.method == 'POST':
        form = ConfiguracaoContabilForm(request.POST, instance=config, escola=escola)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configurações salvas com sucesso!')
            return redirect('contabilidade:configuracao')
    else:
        form = ConfiguracaoContabilForm(instance=config, escola=escola)
    
    return render(request, 'contabilidade/configuracao.html', {'form': form})


# =============================================================================
# APIs JSON
# =============================================================================

@login_required
def api_contas_json(request):
    """API JSON para lista de contas"""
    escola = request.user.escola
    contas = PlanoConta.objects.filter(
        escola=escola, aceita_lancamento=True, ativo=True
    ).values('id', 'codigo', 'nome', 'natureza')
    
    return JsonResponse(list(contas), safe=False)


@login_required
def api_saldo_conta(request, pk):
    """API JSON para saldo de conta"""
    conta = get_object_or_404(PlanoConta, pk=pk, escola=request.user.escola)
    
    return JsonResponse({
        'codigo': conta.codigo,
        'nome': conta.nome,
        'saldo': float(conta.saldo),
        'natureza': conta.get_natureza_display()
    })
