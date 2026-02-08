# -*- coding: utf-8 -*-
"""
Forms do Módulo Financeiro
Sistema de Gestão Escolar - Angola
"""

from django import forms
from django.core.exceptions import ValidationError
from decimal import Decimal
from datetime import date

from .models import (
    TipoReceita, TabelaPropina, Propina, TaxaExtra, Cobranca,
    FormaPagamento, Pagamento, DescontoAluno, CaixaDiario
)
from apps.pedagogico.models import Turma, Matricula, Classe, Aluno
from apps.core.models import AnoLetivo


class TabelaPropinaForm(forms.ModelForm):
    """Form para tabela de propinas"""
    
    class Meta:
        model = TabelaPropina
        fields = [
            'classe', 'ano_letivo', 'valor_matricula', 'valor_propina',
            'valor_material', 'valor_uniforme'
        ]
        widgets = {
            'classe': forms.Select(attrs={'class': 'form-select'}),
            'ano_letivo': forms.Select(attrs={'class': 'form-select'}),
            'valor_matricula': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'valor_propina': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'valor_material': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'valor_uniforme': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['valor_material'].required = False
        self.fields['valor_uniforme'].required = False


class PropinaForm(forms.ModelForm):
    """Form para propina individual"""
    
    class Meta:
        model = Propina
        fields = [
            'matricula', 'mes', 'ano', 'valor', 'desconto',
            'data_vencimento', 'observacao'
        ]
        widgets = {
            'matricula': forms.Select(attrs={'class': 'form-select'}),
            'mes': forms.Select(attrs={'class': 'form-select'}),
            'ano': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '2020',
                'max': '2030'
            }),
            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'desconto': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'data_vencimento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'observacao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class GerarPropinasForm(forms.Form):
    """Form para gerar propinas em lote"""
    
    MESES = [
        (1, 'Janeiro'), (2, 'Fevereiro'), (3, 'Março'),
        (4, 'Abril'), (5, 'Maio'), (6, 'Junho'),
        (7, 'Julho'), (8, 'Agosto'), (9, 'Setembro'),
        (10, 'Outubro'), (11, 'Novembro'), (12, 'Dezembro'),
    ]
    
    mes = forms.ChoiceField(
        choices=MESES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Mês'
    )
    ano = forms.IntegerField(
        min_value=2020,
        max_value=2030,
        initial=date.today().year,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label='Ano'
    )
    turma = forms.ModelChoiceField(
        queryset=Turma.objects.none(),
        required=False,
        empty_label='Todas as turmas',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Turma'
    )
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            ano_letivo = AnoLetivo.objects.filter(escola=escola, atual=True).first()
            if ano_letivo:
                self.fields['turma'].queryset = Turma.objects.filter(
                    ano_letivo=ano_letivo
                ).select_related('classe')


class FiltroPropinaForm(forms.Form):
    """Form para filtrar propinas"""
    
    MESES = [(None, 'Todos')] + [
        (i, f'{i:02d}') for i in range(1, 13)
    ]
    
    STATUS_CHOICES = [
        ('', 'Todos'),
        ('pago', 'Pagos'),
        ('pendente', 'Pendentes'),
        ('atrasado', 'Atrasados'),
    ]
    
    turma = forms.ModelChoiceField(
        queryset=Turma.objects.none(),
        required=False,
        empty_label='Todas as turmas',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'})
    )
    mes = forms.ChoiceField(
        choices=MESES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'})
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'})
    )
    busca = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-sm',
            'placeholder': 'Buscar aluno...'
        })
    )


class TaxaExtraForm(forms.ModelForm):
    """Form para taxas extras"""
    
    class Meta:
        model = TaxaExtra
        fields = ['nome', 'codigo', 'valor', 'descricao']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class CobrancaForm(forms.ModelForm):
    """Form para cobrança individual"""
    
    class Meta:
        model = Cobranca
        fields = ['aluno', 'tipo_receita', 'taxa', 'descricao', 'valor', 'data_vencimento']
        widgets = {
            'aluno': forms.Select(attrs={'class': 'form-select'}),
            'tipo_receita': forms.Select(attrs={'class': 'form-select'}),
            'taxa': forms.Select(attrs={'class': 'form-select'}),
            'descricao': forms.TextInput(attrs={'class': 'form-control'}),
            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'data_vencimento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['aluno'].queryset = Aluno.objects.filter(
                escola=escola
            ).order_by('nome_completo')
            self.fields['tipo_receita'].queryset = TipoReceita.objects.filter(
                escola=escola,
                ativo=True
            )
            self.fields['taxa'].queryset = TaxaExtra.objects.filter(
                escola=escola,
                ativo=True
            )
            self.fields['taxa'].required = False


class FormaPagamentoForm(forms.ModelForm):
    """Form para formas de pagamento"""
    
    class Meta:
        model = FormaPagamento
        fields = ['nome', 'codigo', 'taxa_transacao', 'requer_comprovativo']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'taxa_transacao': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'max': '100'
            }),
            'requer_comprovativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class PagamentoForm(forms.ModelForm):
    """Form para registrar pagamento"""
    
    propinas = forms.ModelMultipleChoiceField(
        queryset=Propina.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label='Propinas'
    )
    
    cobrancas = forms.ModelMultipleChoiceField(
        queryset=Cobranca.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label='Outras Cobranças'
    )
    
    class Meta:
        model = Pagamento
        fields = [
            'aluno', 'valor_pago', 'forma_pagamento',
            'referencia_pagamento', 'comprovativo', 'observacao'
        ]
        widgets = {
            'aluno': forms.Select(attrs={
                'class': 'form-select',
                'id': 'aluno-select'
            }),
            'valor_pago': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'id': 'valor-pago'
            }),
            'forma_pagamento': forms.Select(attrs={'class': 'form-select'}),
            'referencia_pagamento': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nº da transferência ou referência'
            }),
            'comprovativo': forms.FileInput(attrs={'class': 'form-control'}),
            'observacao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['aluno'].queryset = Aluno.objects.filter(
                escola=escola
            ).order_by('nome_completo')
            self.fields['forma_pagamento'].queryset = FormaPagamento.objects.filter(
                escola=escola,
                ativo=True
            )
    
    def clean(self):
        cleaned_data = super().clean()
        propinas = cleaned_data.get('propinas', [])
        cobrancas = cleaned_data.get('cobrancas', [])
        
        if not propinas and not cobrancas:
            raise ValidationError('Selecione pelo menos uma propina ou cobrança.')
        
        # Calcular total
        total = Decimal('0')
        for propina in propinas:
            total += propina.valor_final
        for cobranca in cobrancas:
            total += cobranca.valor
        
        valor_pago = cleaned_data.get('valor_pago', Decimal('0'))
        if valor_pago < total:
            raise ValidationError(
                f'Valor pago ({valor_pago} Kz) é menor que o total ({total} Kz).'
            )
        
        return cleaned_data


class DescontoAlunoForm(forms.ModelForm):
    """Form para desconto de aluno"""
    
    class Meta:
        model = DescontoAluno
        fields = [
            'aluno', 'nome', 'tipo', 'valor',
            'motivo', 'data_inicio', 'data_fim'
        ]
        widgets = {
            'aluno': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'motivo': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['aluno'].queryset = Aluno.objects.filter(
                escola=escola
            ).order_by('nome_completo')


class CaixaDiarioForm(forms.ModelForm):
    """Form para caixa diário"""
    
    class Meta:
        model = CaixaDiario
        fields = ['saldo_inicial', 'observacao']
        widgets = {
            'saldo_inicial': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'observacao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class FiltroRecebimentosForm(forms.Form):
    """Form para filtrar relatório de recebimentos"""
    
    data_inicio = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Data Início'
    )
    data_fim = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Data Fim'
    )
    forma_pagamento = forms.ModelChoiceField(
        queryset=FormaPagamento.objects.none(),
        required=False,
        empty_label='Todas',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Forma de Pagamento'
    )
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['forma_pagamento'].queryset = FormaPagamento.objects.filter(
                escola=escola
            )
