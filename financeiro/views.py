# -*- coding: utf-8 -*-
"""
Views do Módulo Financeiro
Sistema de Gestão Escolar - Angola
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.generic import ListView, CreateView, UpdateView, DetailView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.db.models import Sum, Count, Q, F
from django.db.models.functions import Coalesce
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.core.paginator import Paginator
from decimal import Decimal
from datetime import date, timedelta
import json

from .models import (
    TipoReceita, TabelaPropina, Propina, TaxaExtra, Cobranca,
    FormaPagamento, Pagamento, PagamentoPropina, PagamentoCobranca,
    DescontoAluno, ContaReceber, CaixaDiario
)
from .forms import (
    TabelaPropinaForm, PropinaForm, TaxaExtraForm, CobrancaForm,
    FormaPagamentoForm, PagamentoForm, DescontoAlunoForm,
    CaixaDiarioForm, GerarPropinasForm, FiltroPropinaForm
)
from apps.pedagogico.models import Matricula, Turma, Classe
from apps.core.models import AnoLetivo


class DashboardFinanceiroView(LoginRequiredMixin, TemplateView):
    """Dashboard principal do módulo financeiro"""
    template_name = 'financeiro/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
        hoje = date.today()
        mes_atual = hoje.month
        ano_atual = hoje.year
        
        # Propinas do mês atual
        propinas_mes = Propina.objects.filter(
            matricula__turma__ano_letivo=ano_letivo,
            mes=mes_atual,
            ano=ano_atual
        )
        
        total_propinas = propinas_mes.aggregate(
            total=Coalesce(Sum('valor_final'), Decimal('0'))
        )['total']
        
        propinas_pagas = propinas_mes.filter(pago=True).aggregate(
            total=Coalesce(Sum('valor_final'), Decimal('0'))
        )['total']
        
        propinas_pendentes = propinas_mes.filter(pago=False).aggregate(
            total=Coalesce(Sum('valor_final'), Decimal('0'))
        )['total']
        
        propinas_atrasadas = propinas_mes.filter(
            pago=False,
            data_vencimento__lt=hoje
        ).count()
        
        # Receitas do mês
        pagamentos_mes = Pagamento.objects.filter(
            matricula__turma__ano_letivo=ano_letivo,
            data_pagamento__month=mes_atual,
            data_pagamento__year=ano_atual,
            confirmado=True,
            cancelado=False
        ).aggregate(
            total=Coalesce(Sum('valor_pago'), Decimal('0'))
        )['total']
        
        # Caixa do dia
        caixa_hoje = CaixaDiario.objects.filter(
            escola=escola,
            data=hoje
        ).first()
        
        # Top 10 alunos com mais dívidas
        alunos_devedores = Propina.objects.filter(
            matricula__turma__ano_letivo=ano_letivo,
            pago=False
        ).values(
            'matricula__aluno__nome_completo',
            'matricula__aluno__id'
        ).annotate(
            total_divida=Sum('valor_final')
        ).order_by('-total_divida')[:10]
        
        # Gráfico de recebimentos por mês
        recebimentos_por_mes = []
        for i in range(1, 13):
            total = Pagamento.objects.filter(
                matricula__turma__ano_letivo=ano_letivo,
                data_pagamento__month=i,
                data_pagamento__year=ano_atual,
                confirmado=True,
                cancelado=False
            ).aggregate(
                total=Coalesce(Sum('valor_pago'), Decimal('0'))
            )['total']
            recebimentos_por_mes.append({
                'mes': i,
                'total': float(total)
            })
        
        context.update({
            'total_propinas': total_propinas,
            'propinas_pagas': propinas_pagas,
            'propinas_pendentes': propinas_pendentes,
            'propinas_atrasadas': propinas_atrasadas,
            'pagamentos_mes': pagamentos_mes,
            'caixa_hoje': caixa_hoje,
            'alunos_devedores': alunos_devedores,
            'recebimentos_por_mes': json.dumps(recebimentos_por_mes),
            'taxa_recebimento': (propinas_pagas / total_propinas * 100) if total_propinas > 0 else 0,
        })
        
        return context


# ============== TABELA DE PROPINAS ==============

class TabelaPropinaListView(LoginRequiredMixin, ListView):
    """Lista tabelas de propinas por classe"""
    model = TabelaPropina
    template_name = 'financeiro/tabela_propina/list.html'
    context_object_name = 'tabelas'
    
    def get_queryset(self):
        escola = self.request.user.escola
        return TabelaPropina.objects.filter(
            escola=escola
        ).select_related('classe', 'ano_letivo').order_by('classe__ordem')


class TabelaPropinaCreateView(LoginRequiredMixin, CreateView):
    """Criar nova tabela de propinas"""
    model = TabelaPropina
    form_class = TabelaPropinaForm
    template_name = 'financeiro/tabela_propina/form.html'
    success_url = reverse_lazy('financeiro:tabela_propina_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Tabela de propinas criada com sucesso!')
        return super().form_valid(form)


class TabelaPropinaUpdateView(LoginRequiredMixin, UpdateView):
    """Editar tabela de propinas"""
    model = TabelaPropina
    form_class = TabelaPropinaForm
    template_name = 'financeiro/tabela_propina/form.html'
    success_url = reverse_lazy('financeiro:tabela_propina_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Tabela de propinas atualizada com sucesso!')
        return super().form_valid(form)


# ============== PROPINAS ==============

class PropinaListView(LoginRequiredMixin, ListView):
    """Lista propinas com filtros"""
    model = Propina
    template_name = 'financeiro/propina/list.html'
    context_object_name = 'propinas'
    paginate_by = 50
    
    def get_queryset(self):
        escola = self.request.user.escola
        ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
        
        queryset = Propina.objects.filter(
            matricula__turma__ano_letivo=ano_letivo
        ).select_related(
            'matricula__aluno',
            'matricula__turma__classe'
        ).order_by('-ano', '-mes', 'matricula__aluno__nome_completo')
        
        # Filtros
        turma = self.request.GET.get('turma')
        mes = self.request.GET.get('mes')
        status = self.request.GET.get('status')
        busca = self.request.GET.get('busca')
        
        if turma:
            queryset = queryset.filter(matricula__turma_id=turma)
        if mes:
            queryset = queryset.filter(mes=mes)
        if status == 'pago':
            queryset = queryset.filter(pago=True)
        elif status == 'pendente':
            queryset = queryset.filter(pago=False)
        elif status == 'atrasado':
            queryset = queryset.filter(pago=False, data_vencimento__lt=date.today())
        if busca:
            queryset = queryset.filter(
                Q(matricula__aluno__nome_completo__icontains=busca) |
                Q(matricula__numero_matricula__icontains=busca)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        escola = self.request.user.escola
        ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
        
        context['turmas'] = Turma.objects.filter(ano_letivo=ano_letivo)
        context['form_filtro'] = FiltroPropinaForm(self.request.GET)
        
        # Totais
        queryset = self.get_queryset()
        context['total_geral'] = queryset.aggregate(
            total=Coalesce(Sum('valor_final'), Decimal('0'))
        )['total']
        context['total_pago'] = queryset.filter(pago=True).aggregate(
            total=Coalesce(Sum('valor_final'), Decimal('0'))
        )['total']
        context['total_pendente'] = queryset.filter(pago=False).aggregate(
            total=Coalesce(Sum('valor_final'), Decimal('0'))
        )['total']
        
        return context


class PropinaDetailView(LoginRequiredMixin, DetailView):
    """Detalhes da propina"""
    model = Propina
    template_name = 'financeiro/propina/detail.html'
    context_object_name = 'propina'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Histórico de pagamentos
        context['pagamentos'] = PagamentoPropina.objects.filter(
            propina=self.object
        ).select_related('pagamento')
        return context


@login_required
def gerar_propinas(request):
    """Gerar propinas mensais para todos alunos matriculados"""
    if request.method == 'POST':
        form = GerarPropinasForm(request.POST, escola=request.user.escola)
        if form.is_valid():
            mes = form.cleaned_data['mes']
            ano = form.cleaned_data['ano']
            turma = form.cleaned_data.get('turma')
            
            escola = request.user.escola
            ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
            
            # Buscar matrículas ativas
            matriculas = Matricula.objects.filter(
                turma__ano_letivo=ano_letivo,
                situacao='regular'
            ).select_related('turma__classe', 'aluno')
            
            if turma:
                matriculas = matriculas.filter(turma=turma)
            
            # Configuração de vencimento
            from apps.core.models import ConfiguracaoSistema
            config = ConfiguracaoSistema.objects.filter(escola=escola).first()
            dia_vencimento = config.dia_vencimento_propina if config else 10
            
            propinas_criadas = 0
            propinas_existentes = 0
            
            for matricula in matriculas:
                # Verificar se já existe propina
                propina_existe = Propina.objects.filter(
                    matricula=matricula,
                    mes=mes,
                    ano=ano
                ).exists()
                
                if propina_existe:
                    propinas_existentes += 1
                    continue
                
                # Buscar valor na tabela de propinas
                tabela = TabelaPropina.objects.filter(
                    escola=escola,
                    classe=matricula.turma.classe,
                    ano_letivo=ano_letivo
                ).first()
                
                if not tabela:
                    continue
                
                # Verificar descontos ativos
                desconto = DescontoAluno.objects.filter(
                    aluno=matricula.aluno,
                    ativo=True,
                    data_inicio__lte=date.today()
                ).filter(
                    Q(data_fim__isnull=True) | Q(data_fim__gte=date.today())
                ).first()
                
                valor_desconto = Decimal('0')
                if desconto:
                    if desconto.percentual:
                        valor_desconto = tabela.valor_propina * (desconto.percentual / 100)
                    else:
                        valor_desconto = desconto.valor_fixo or Decimal('0')
                
                # Criar propina
                data_vencimento = date(ano, mes, min(dia_vencimento, 28))
                
                Propina.objects.create(
                    matricula=matricula,
                    mes=mes,
                    ano=ano,
                    valor=tabela.valor_propina,
                    desconto=valor_desconto,
                    data_vencimento=data_vencimento
                )
                propinas_criadas += 1
            
            messages.success(
                request,
                f'{propinas_criadas} propinas geradas com sucesso! '
                f'{propinas_existentes} já existiam.'
            )
            return redirect('financeiro:propina_list')
    else:
        form = GerarPropinasForm(escola=request.user.escola)
    
    return render(request, 'financeiro/propina/gerar.html', {'form': form})


@login_required
def aplicar_multa_atraso(request):
    """Aplicar multa em propinas atrasadas"""
    escola = request.user.escola
    ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
    
    from apps.core.models import ConfiguracaoSistema
    config = ConfiguracaoSistema.objects.filter(escola=escola).first()
    
    if not config:
        messages.error(request, 'Configure os parâmetros do sistema primeiro.')
        return redirect('financeiro:propina_list')
    
    propinas_atrasadas = Propina.objects.filter(
        matricula__turma__ano_letivo=ano_letivo,
        pago=False,
        data_vencimento__lt=date.today() - timedelta(days=config.dias_tolerancia_multa),
        multa=Decimal('0')
    )
    
    count = 0
    for propina in propinas_atrasadas:
        propina.multa = propina.valor * (config.percentual_multa_atraso / 100)
        propina.save()
        count += 1
    
    messages.success(request, f'Multa aplicada em {count} propinas atrasadas.')
    return redirect('financeiro:propina_list')


# ============== PAGAMENTOS ==============

class PagamentoListView(LoginRequiredMixin, ListView):
    """Lista pagamentos"""
    model = Pagamento
    template_name = 'financeiro/pagamento/list.html'
    context_object_name = 'pagamentos'
    paginate_by = 50
    
    def get_queryset(self):
        escola = self.request.user.escola
        ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
        
        queryset = Pagamento.objects.filter(
            matricula__turma__ano_letivo=ano_letivo
        ).select_related(
            'matricula__aluno',
            'forma_pagamento',
            'recebido_por'
        ).order_by('-data_pagamento')
        
        # Filtros
        data_inicio = self.request.GET.get('data_inicio')
        data_fim = self.request.GET.get('data_fim')
        forma = self.request.GET.get('forma_pagamento')
        confirmado = self.request.GET.get('confirmado')
        
        if data_inicio:
            queryset = queryset.filter(data_pagamento__gte=data_inicio)
        if data_fim:
            queryset = queryset.filter(data_pagamento__lte=data_fim)
        if forma:
            queryset = queryset.filter(forma_pagamento_id=forma)
        if confirmado == '1':
            queryset = queryset.filter(confirmado=True)
        elif confirmado == '0':
            queryset = queryset.filter(confirmado=False)
        
        return queryset


class PagamentoCreateView(LoginRequiredMixin, CreateView):
    """Registrar pagamento"""
    model = Pagamento
    form_class = PagamentoForm
    template_name = 'financeiro/pagamento/form.html'
    success_url = reverse_lazy('financeiro:pagamento_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        form.instance.recebido_por = self.request.user
        pagamento = form.save()
        
        # Processar propinas selecionadas
        propinas = form.cleaned_data.get('propinas', [])
        for propina in propinas:
            PagamentoPropina.objects.create(
                pagamento=pagamento,
                propina=propina,
                valor=propina.valor_final
            )
        
        # Processar cobranças selecionadas
        cobrancas = form.cleaned_data.get('cobrancas', [])
        for cobranca in cobrancas:
            PagamentoCobranca.objects.create(
                pagamento=pagamento,
                cobranca=cobranca,
                valor=cobranca.valor
            )
        
        messages.success(self.request, f'Pagamento registrado! Recibo: {pagamento.numero_recibo}')
        return redirect('financeiro:pagamento_detail', pk=pagamento.pk)


class PagamentoDetailView(LoginRequiredMixin, DetailView):
    """Detalhes e recibo do pagamento"""
    model = Pagamento
    template_name = 'financeiro/pagamento/detail.html'
    context_object_name = 'pagamento'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['propinas'] = PagamentoPropina.objects.filter(
            pagamento=self.object
        ).select_related('propina')
        context['cobrancas'] = PagamentoCobranca.objects.filter(
            pagamento=self.object
        ).select_related('cobranca')
        return context


@login_required
def imprimir_recibo(request, pk):
    """Gerar PDF do recibo de pagamento"""
    pagamento = get_object_or_404(Pagamento, pk=pk)
    
    # Usar xhtml2pdf para gerar PDF
    from django.template.loader import get_template
    from xhtml2pdf import pisa
    from io import BytesIO
    
    template = get_template('financeiro/pagamento/recibo_pdf.html')
    context = {
        'pagamento': pagamento,
        'propinas': PagamentoPropina.objects.filter(pagamento=pagamento),
        'cobrancas': PagamentoCobranca.objects.filter(pagamento=pagamento),
        'escola': request.user.escola,
    }
    
    html = template.render(context)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="recibo_{pagamento.numero_recibo}.pdf"'
        return response
    
    return HttpResponse('Erro ao gerar PDF', status=500)


@login_required
def confirmar_pagamento(request, pk):
    """Confirmar pagamento (para transferências)"""
    pagamento = get_object_or_404(Pagamento, pk=pk)
    
    if not pagamento.confirmado:
        pagamento.confirmado = True
        pagamento.save()
        messages.success(request, 'Pagamento confirmado com sucesso!')
    
    return redirect('financeiro:pagamento_detail', pk=pk)


@login_required
def cancelar_pagamento(request, pk):
    """Cancelar pagamento"""
    pagamento = get_object_or_404(Pagamento, pk=pk)
    
    if request.method == 'POST':
        motivo = request.POST.get('motivo', '')
        
        # Reverter status das propinas
        for pp in PagamentoPropina.objects.filter(pagamento=pagamento):
            pp.propina.pago = False
            pp.propina.save()
        
        # Reverter status das cobranças
        for pc in PagamentoCobranca.objects.filter(pagamento=pagamento):
            pc.cobranca.pago = False
            pc.cobranca.save()
        
        pagamento.cancelado = True
        pagamento.observacoes = f"CANCELADO: {motivo}\n{pagamento.observacoes or ''}"
        pagamento.save()
        
        messages.success(request, 'Pagamento cancelado com sucesso!')
        return redirect('financeiro:pagamento_list')
    
    return render(request, 'financeiro/pagamento/cancelar.html', {'pagamento': pagamento})


# ============== CAIXA DIÁRIO ==============

class CaixaDiarioListView(LoginRequiredMixin, ListView):
    """Lista caixas diários"""
    model = CaixaDiario
    template_name = 'financeiro/caixa/list.html'
    context_object_name = 'caixas'
    paginate_by = 30
    
    def get_queryset(self):
        escola = self.request.user.escola
        return CaixaDiario.objects.filter(
            escola=escola
        ).select_related('aberto_por', 'fechado_por').order_by('-data')


@login_required
def abrir_caixa(request):
    """Abrir caixa do dia"""
    escola = request.user.escola
    hoje = date.today()
    
    # Verificar se já existe caixa aberto
    caixa_existe = CaixaDiario.objects.filter(escola=escola, data=hoje).exists()
    if caixa_existe:
        messages.warning(request, 'Já existe um caixa para hoje.')
        return redirect('financeiro:caixa_list')
    
    if request.method == 'POST':
        form = CaixaDiarioForm(request.POST)
        if form.is_valid():
            caixa = form.save(commit=False)
            caixa.escola = escola
            caixa.data = hoje
            caixa.aberto_por = request.user
            caixa.aberto = True
            caixa.save()
            
            messages.success(request, 'Caixa aberto com sucesso!')
            return redirect('financeiro:caixa_list')
    else:
        # Buscar saldo final do dia anterior
        caixa_anterior = CaixaDiario.objects.filter(
            escola=escola,
            data__lt=hoje
        ).order_by('-data').first()
        
        saldo_inicial = caixa_anterior.saldo_final if caixa_anterior else Decimal('0')
        form = CaixaDiarioForm(initial={'saldo_inicial': saldo_inicial})
    
    return render(request, 'financeiro/caixa/abrir.html', {'form': form})


@login_required
def fechar_caixa(request, pk):
    """Fechar caixa do dia"""
    caixa = get_object_or_404(CaixaDiario, pk=pk, escola=request.user.escola)
    
    if not caixa.aberto:
        messages.warning(request, 'Este caixa já está fechado.')
        return redirect('financeiro:caixa_list')
    
    if request.method == 'POST':
        # Calcular totais do dia
        caixa.calcular_saldos()
        caixa.aberto = False
        caixa.fechado = True
        caixa.fechado_por = request.user
        caixa.save()
        
        messages.success(request, 'Caixa fechado com sucesso!')
        return redirect('financeiro:caixa_detail', pk=pk)
    
    # Calcular preview
    caixa.calcular_saldos()
    
    return render(request, 'financeiro/caixa/fechar.html', {'caixa': caixa})


class CaixaDiarioDetailView(LoginRequiredMixin, DetailView):
    """Detalhes do caixa diário"""
    model = CaixaDiario
    template_name = 'financeiro/caixa/detail.html'
    context_object_name = 'caixa'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Pagamentos do dia
        context['pagamentos'] = Pagamento.objects.filter(
            matricula__turma__escola=self.object.escola,
            data_pagamento=self.object.data,
            confirmado=True,
            cancelado=False
        ).select_related('matricula__aluno', 'forma_pagamento')
        
        # Totais por forma de pagamento
        context['totais_forma'] = Pagamento.objects.filter(
            matricula__turma__escola=self.object.escola,
            data_pagamento=self.object.data,
            confirmado=True,
            cancelado=False
        ).values('forma_pagamento__nome').annotate(
            total=Sum('valor_pago')
        )
        
        return context


# ============== TAXAS EXTRAS ==============

class TaxaExtraListView(LoginRequiredMixin, ListView):
    """Lista taxas extras"""
    model = TaxaExtra
    template_name = 'financeiro/taxa_extra/list.html'
    context_object_name = 'taxas'
    
    def get_queryset(self):
        return TaxaExtra.objects.filter(escola=self.request.user.escola)


class TaxaExtraCreateView(LoginRequiredMixin, CreateView):
    """Criar taxa extra"""
    model = TaxaExtra
    form_class = TaxaExtraForm
    template_name = 'financeiro/taxa_extra/form.html'
    success_url = reverse_lazy('financeiro:taxa_extra_list')
    
    def form_valid(self, form):
        form.instance.escola = self.request.user.escola
        messages.success(self.request, 'Taxa criada com sucesso!')
        return super().form_valid(form)


# ============== COBRANÇAS ==============

class CobrancaListView(LoginRequiredMixin, ListView):
    """Lista cobranças"""
    model = Cobranca
    template_name = 'financeiro/cobranca/list.html'
    context_object_name = 'cobrancas'
    paginate_by = 50
    
    def get_queryset(self):
        escola = self.request.user.escola
        ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
        
        return Cobranca.objects.filter(
            matricula__turma__ano_letivo=ano_letivo
        ).select_related('matricula__aluno', 'taxa').order_by('-data_criacao')


class CobrancaCreateView(LoginRequiredMixin, CreateView):
    """Criar cobrança"""
    model = Cobranca
    form_class = CobrancaForm
    template_name = 'financeiro/cobranca/form.html'
    success_url = reverse_lazy('financeiro:cobranca_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Cobrança criada com sucesso!')
        return super().form_valid(form)


# ============== DESCONTOS ==============

class DescontoAlunoListView(LoginRequiredMixin, ListView):
    """Lista descontos de alunos"""
    model = DescontoAluno
    template_name = 'financeiro/desconto/list.html'
    context_object_name = 'descontos'
    
    def get_queryset(self):
        return DescontoAluno.objects.filter(
            aluno__escola=self.request.user.escola
        ).select_related('aluno')


class DescontoAlunoCreateView(LoginRequiredMixin, CreateView):
    """Criar desconto para aluno"""
    model = DescontoAluno
    form_class = DescontoAlunoForm
    template_name = 'financeiro/desconto/form.html'
    success_url = reverse_lazy('financeiro:desconto_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['escola'] = self.request.user.escola
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Desconto criado com sucesso!')
        return super().form_valid(form)


# ============== RELATÓRIOS ==============

@login_required
def relatorio_propinas(request):
    """Relatório de propinas"""
    escola = request.user.escola
    ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
    
    # Filtros
    mes = request.GET.get('mes')
    turma_id = request.GET.get('turma')
    
    propinas = Propina.objects.filter(
        matricula__turma__ano_letivo=ano_letivo
    ).select_related('matricula__aluno', 'matricula__turma__classe')
    
    if mes:
        propinas = propinas.filter(mes=mes)
    if turma_id:
        propinas = propinas.filter(matricula__turma_id=turma_id)
    
    # Totais
    totais = propinas.aggregate(
        total_valor=Coalesce(Sum('valor_final'), Decimal('0')),
        total_pago=Coalesce(Sum('valor_final', filter=Q(pago=True)), Decimal('0')),
        total_pendente=Coalesce(Sum('valor_final', filter=Q(pago=False)), Decimal('0')),
    )
    
    context = {
        'propinas': propinas,
        'totais': totais,
        'turmas': Turma.objects.filter(ano_letivo=ano_letivo),
        'mes_selecionado': mes,
        'turma_selecionada': turma_id,
    }
    
    # Exportar para Excel se solicitado
    if request.GET.get('export') == 'excel':
        return exportar_propinas_excel(propinas, totais)
    
    return render(request, 'financeiro/relatorios/propinas.html', context)


def exportar_propinas_excel(propinas, totais):
    """Exportar relatório de propinas para Excel"""
    import xlsxwriter
    from io import BytesIO
    
    output = BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Propinas')
    
    # Formatos
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#4472C4',
        'font_color': 'white',
        'border': 1
    })
    money_format = workbook.add_format({'num_format': '#,##0.00 Kz'})
    
    # Cabeçalhos
    headers = ['Aluno', 'Turma', 'Mês/Ano', 'Valor', 'Desconto', 'Multa', 'Total', 'Status']
    for col, header in enumerate(headers):
        worksheet.write(0, col, header, header_format)
    
    # Dados
    for row, propina in enumerate(propinas, start=1):
        worksheet.write(row, 0, propina.matricula.aluno.nome_completo)
        worksheet.write(row, 1, str(propina.matricula.turma))
        worksheet.write(row, 2, f"{propina.mes}/{propina.ano}")
        worksheet.write(row, 3, float(propina.valor), money_format)
        worksheet.write(row, 4, float(propina.desconto), money_format)
        worksheet.write(row, 5, float(propina.multa), money_format)
        worksheet.write(row, 6, float(propina.valor_final), money_format)
        worksheet.write(row, 7, 'Pago' if propina.pago else 'Pendente')
    
    # Ajustar larguras
    worksheet.set_column('A:A', 30)
    worksheet.set_column('B:B', 15)
    worksheet.set_column('C:H', 12)
    
    workbook.close()
    output.seek(0)
    
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="relatorio_propinas.xlsx"'
    return response


@login_required
def relatorio_recebimentos(request):
    """Relatório de recebimentos"""
    escola = request.user.escola
    
    data_inicio = request.GET.get('data_inicio', date.today().replace(day=1).isoformat())
    data_fim = request.GET.get('data_fim', date.today().isoformat())
    
    pagamentos = Pagamento.objects.filter(
        matricula__turma__escola=escola,
        data_pagamento__gte=data_inicio,
        data_pagamento__lte=data_fim,
        confirmado=True,
        cancelado=False
    ).select_related('matricula__aluno', 'forma_pagamento')
    
    # Totais por forma de pagamento
    totais_forma = pagamentos.values('forma_pagamento__nome').annotate(
        total=Sum('valor_pago'),
        quantidade=Count('id')
    )
    
    # Total geral
    total_geral = pagamentos.aggregate(
        total=Coalesce(Sum('valor_pago'), Decimal('0'))
    )['total']
    
    context = {
        'pagamentos': pagamentos,
        'totais_forma': totais_forma,
        'total_geral': total_geral,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
    }
    
    return render(request, 'financeiro/relatorios/recebimentos.html', context)


@login_required
def relatorio_inadimplencia(request):
    """Relatório de inadimplência"""
    escola = request.user.escola
    ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
    hoje = date.today()
    
    # Propinas atrasadas
    propinas_atrasadas = Propina.objects.filter(
        matricula__turma__ano_letivo=ano_letivo,
        pago=False,
        data_vencimento__lt=hoje
    ).select_related(
        'matricula__aluno',
        'matricula__turma__classe'
    ).order_by('matricula__aluno__nome_completo', '-ano', '-mes')
    
    # Agrupar por aluno
    alunos_inadimplentes = {}
    for propina in propinas_atrasadas:
        aluno_id = propina.matricula.aluno.id
        if aluno_id not in alunos_inadimplentes:
            alunos_inadimplentes[aluno_id] = {
                'aluno': propina.matricula.aluno,
                'turma': propina.matricula.turma,
                'propinas': [],
                'total': Decimal('0'),
                'meses': 0
            }
        alunos_inadimplentes[aluno_id]['propinas'].append(propina)
        alunos_inadimplentes[aluno_id]['total'] += propina.valor_final
        alunos_inadimplentes[aluno_id]['meses'] += 1
    
    # Ordenar por valor total
    alunos_lista = sorted(
        alunos_inadimplentes.values(),
        key=lambda x: x['total'],
        reverse=True
    )
    
    # Totais
    total_inadimplencia = sum(a['total'] for a in alunos_lista)
    total_alunos = len(alunos_lista)
    
    context = {
        'alunos': alunos_lista,
        'total_inadimplencia': total_inadimplencia,
        'total_alunos': total_alunos,
    }
    
    return render(request, 'financeiro/relatorios/inadimplencia.html', context)


# ============== API AJAX ==============

@login_required
def buscar_propinas_aluno(request):
    """Buscar propinas pendentes de um aluno (para pagamento)"""
    matricula_id = request.GET.get('matricula_id')
    
    if not matricula_id:
        return JsonResponse({'error': 'Matrícula não informada'}, status=400)
    
    propinas = Propina.objects.filter(
        matricula_id=matricula_id,
        pago=False
    ).values('id', 'mes', 'ano', 'valor_final')
    
    cobrancas = Cobranca.objects.filter(
        matricula_id=matricula_id,
        pago=False
    ).values('id', 'taxa__nome', 'valor')
    
    return JsonResponse({
        'propinas': list(propinas),
        'cobrancas': list(cobrancas)
    })


@login_required
def calcular_total_pagamento(request):
    """Calcular total a pagar"""
    propinas_ids = request.GET.getlist('propinas[]')
    cobrancas_ids = request.GET.getlist('cobrancas[]')
    
    total = Decimal('0')
    
    if propinas_ids:
        total += Propina.objects.filter(
            id__in=propinas_ids
        ).aggregate(total=Coalesce(Sum('valor_final'), Decimal('0')))['total']
    
    if cobrancas_ids:
        total += Cobranca.objects.filter(
            id__in=cobrancas_ids
        ).aggregate(total=Coalesce(Sum('valor'), Decimal('0')))['total']
    
    return JsonResponse({'total': float(total)})
