# -*- coding: utf-8 -*-
"""
Forms do Módulo de Contabilidade
Sistema de Gestão Escolar - Angola
"""

from django import forms
from django.forms import inlineformset_factory
from django.core.exceptions import ValidationError
from decimal import Decimal

from .models import (
    ClasseConta, GrupoConta, PlanoConta, CentroCusto,
    ExercicioFiscal, PeriodoContabil, TipoDocumento,
    Lancamento, LancamentoItem, LancamentoModelo,
    LancamentoModeloItem, ConfiguracaoContabil
)


class ClasseContaForm(forms.ModelForm):
    """Form para Classe de Conta"""
    class Meta:
        model = ClasseConta
        fields = ['codigo', 'nome', 'descricao']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'maxlength': '1',
                'placeholder': '1-8'
            }),
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome da classe'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class GrupoContaForm(forms.ModelForm):
    """Form para Grupo de Conta"""
    class Meta:
        model = GrupoConta
        fields = ['classe', 'codigo', 'nome', 'descricao']
        widgets = {
            'classe': forms.Select(attrs={'class': 'form-select'}),
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'maxlength': '2',
                'placeholder': 'Ex: 11, 12, 21...'
            }),
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do grupo'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class PlanoContaForm(forms.ModelForm):
    """Form para Plano de Contas"""
    class Meta:
        model = PlanoConta
        fields = [
            'codigo', 'nome', 'descricao', 'conta_pai',
            'natureza', 'tipo', 'aceita_lancamento', 'ativo',
            'centro_custo', 'codigo_fiscal'
        ]
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 1.1.1.01.001'
            }),
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome da conta'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),
            'conta_pai': forms.Select(attrs={'class': 'form-select'}),
            'natureza': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'aceita_lancamento': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'centro_custo': forms.Select(attrs={'class': 'form-select'}),
            'codigo_fiscal': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Código fiscal (opcional)'
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['conta_pai'].queryset = PlanoConta.objects.filter(
                escola=escola, tipo='S'
            )
            self.fields['centro_custo'].queryset = CentroCusto.objects.filter(
                escola=escola, ativo=True
            )
    
    def clean(self):
        cleaned_data = super().clean()
        tipo = cleaned_data.get('tipo')
        aceita_lancamento = cleaned_data.get('aceita_lancamento')
        
        if tipo == 'S' and aceita_lancamento:
            raise ValidationError(
                'Contas sintéticas não podem aceitar lançamentos diretos.'
            )
        
        return cleaned_data


class CentroCustoForm(forms.ModelForm):
    """Form para Centro de Custo"""
    class Meta:
        model = CentroCusto
        fields = ['codigo', 'nome', 'descricao', 'responsavel', 'ativo']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: CC001'
            }),
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do centro de custo'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),
            'responsavel': forms.Select(attrs={'class': 'form-select'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ExercicioFiscalForm(forms.ModelForm):
    """Form para Exercício Fiscal"""
    class Meta:
        model = ExercicioFiscal
        fields = ['ano', 'data_inicio', 'data_fim', 'status', 'atual']
        widgets = {
            'ano': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 2024'
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'atual': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        
        if data_inicio and data_fim and data_inicio >= data_fim:
            raise ValidationError(
                'A data de início deve ser anterior à data de fim.'
            )
        
        return cleaned_data


class PeriodoContabilForm(forms.ModelForm):
    """Form para Período Contábil"""
    class Meta:
        model = PeriodoContabil
        fields = ['exercicio', 'numero', 'nome', 'data_inicio', 'data_fim', 'status']
        widgets = {
            'exercicio': forms.Select(attrs={'class': 'form-select'}),
            'numero': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '12'
            }),
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Janeiro/2024'
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class TipoDocumentoForm(forms.ModelForm):
    """Form para Tipo de Documento"""
    class Meta:
        model = TipoDocumento
        fields = ['codigo', 'nome', 'prefixo_numeracao', 'sequencia_atual']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: DI, DC, NF'
            }),
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do tipo de documento'
            }),
            'prefixo_numeracao': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: DI-'
            }),
            'sequencia_atual': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
        }


class LancamentoForm(forms.ModelForm):
    """Form para Lançamento Contábil"""
    class Meta:
        model = Lancamento
        fields = [
            'periodo', 'tipo_documento', 'data_lancamento', 'data_documento', 
            'historico', 'referencia_externa', 'documento_anexo'
        ]
        widgets = {
            'periodo': forms.Select(attrs={'class': 'form-select'}),
            'tipo_documento': forms.Select(attrs={'class': 'form-select'}),
            'data_lancamento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_documento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'historico': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descrição do lançamento'
            }),
            'referencia_externa': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Referência externa (opcional)'
            }),
            'documento_anexo': forms.FileInput(attrs={
                'class': 'form-control'
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['tipo_documento'].queryset = TipoDocumento.objects.all()
            self.fields['periodo'].queryset = PeriodoContabil.objects.filter(
                exercicio__escola=escola,
                status='aberto'
            )


class LancamentoItemForm(forms.ModelForm):
    """Form para Item de Lançamento"""
    class Meta:
        model = LancamentoItem
        fields = ['conta', 'tipo', 'valor', 'historico']
        widgets = {
            'conta': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'valor': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'historico': forms.TextInput(attrs={
                'class': 'form-control'
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['conta'].queryset = PlanoConta.objects.filter(
                escola=escola, aceita_lancamento=True, ativo=True
            ).order_by('codigo')


LancamentoItemFormSet = inlineformset_factory(
    Lancamento,
    LancamentoItem,
    form=LancamentoItemForm,
    extra=2,
    can_delete=True,
    min_num=2,
    validate_min=True
)


class LancamentoModeloForm(forms.ModelForm):
    """Form para Modelo de Lançamento"""
    class Meta:
        model = LancamentoModelo
        fields = ['nome', 'descricao', 'tipo_documento', 'historico_padrao', 'ativo']
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do modelo'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),
            'tipo_documento': forms.Select(attrs={'class': 'form-select'}),
            'historico_padrao': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class LancamentoModeloItemForm(forms.ModelForm):
    """Form para Item de Modelo de Lançamento"""
    class Meta:
        model = LancamentoModeloItem
        fields = ['conta', 'tipo', 'percentual', 'historico']
        widgets = {
            'conta': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'percentual': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'max': '100'
            }),
            'historico': forms.TextInput(attrs={
                'class': 'form-control'
            }),
        }


LancamentoModeloItemFormSet = inlineformset_factory(
    LancamentoModelo,
    LancamentoModeloItem,
    form=LancamentoModeloItemForm,
    extra=2,
    can_delete=True,
    min_num=2,
    validate_min=True
)


class ConfiguracaoContabilForm(forms.ModelForm):
    """Form para Configuração Contábil"""
    class Meta:
        model = ConfiguracaoContabil
        fields = [
            'conta_caixa', 'conta_banco', 'conta_propinas',
            'conta_receita_propinas', 'conta_salarios',
            'conta_despesa_salarios', 'conta_inss_pagar',
            'conta_irt_pagar', 'gerar_lancamento_automatico'
        ]
        widgets = {
            'conta_caixa': forms.Select(attrs={'class': 'form-select'}),
            'conta_banco': forms.Select(attrs={'class': 'form-select'}),
            'conta_propinas': forms.Select(attrs={'class': 'form-select'}),
            'conta_receita_propinas': forms.Select(attrs={'class': 'form-select'}),
            'conta_salarios': forms.Select(attrs={'class': 'form-select'}),
            'conta_despesa_salarios': forms.Select(attrs={'class': 'form-select'}),
            'conta_inss_pagar': forms.Select(attrs={'class': 'form-select'}),
            'conta_irt_pagar': forms.Select(attrs={'class': 'form-select'}),
            'gerar_lancamento_automatico': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            contas = PlanoConta.objects.filter(
                escola=escola, aceita_lancamento=True, ativo=True
            ).order_by('codigo')
            for field_name in self.fields:
                if field_name.startswith('conta_'):
                    self.fields[field_name].queryset = contas


class FiltroBalanceteForm(forms.Form):
    """Form para filtro de Balancete"""
    exercicio = forms.ModelChoiceField(
        queryset=ExercicioFiscal.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Exercício'
    )
    periodo_inicio = forms.ModelChoiceField(
        queryset=PeriodoContabil.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Período Inicial'
    )
    periodo_fim = forms.ModelChoiceField(
        queryset=PeriodoContabil.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Período Final'
    )
    nivel = forms.ChoiceField(
        choices=[
            ('1', 'Classe'),
            ('2', 'Grupo'),
            ('3', 'Subgrupo'),
            ('4', 'Conta'),
            ('5', 'Subconta'),
            ('0', 'Todas'),
        ],
        initial='0',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Nível de Detalhe'
    )
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['exercicio'].queryset = ExercicioFiscal.objects.filter(
                escola=escola
            )
            self.fields['periodo_inicio'].queryset = PeriodoContabil.objects.filter(
                exercicio__escola=escola
            )
            self.fields['periodo_fim'].queryset = PeriodoContabil.objects.filter(
                exercicio__escola=escola
            )


class FiltroDREForm(forms.Form):
    """Form para filtro de DRE"""
    exercicio = forms.ModelChoiceField(
        queryset=ExercicioFiscal.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Exercício'
    )
    periodo_inicio = forms.ModelChoiceField(
        queryset=PeriodoContabil.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Período Inicial',
        required=False
    )
    periodo_fim = forms.ModelChoiceField(
        queryset=PeriodoContabil.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Período Final',
        required=False
    )
    comparativo = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Comparativo com período anterior'
    )
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['exercicio'].queryset = ExercicioFiscal.objects.filter(
                escola=escola
            )
            periodos = PeriodoContabil.objects.filter(
                exercicio__escola=escola
            )
            self.fields['periodo_inicio'].queryset = periodos
            self.fields['periodo_fim'].queryset = periodos


class FiltroBalancoForm(forms.Form):
    """Form para filtro de Balanço Patrimonial"""
    exercicio = forms.ModelChoiceField(
        queryset=ExercicioFiscal.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Exercício'
    )
    data_base = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Data Base'
    )
    comparativo = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Comparativo com exercício anterior'
    )
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['exercicio'].queryset = ExercicioFiscal.objects.filter(
                escola=escola
            )


class FiltroRazaoForm(forms.Form):
    """Form para filtro de Razão Analítico"""
    conta = forms.ModelChoiceField(
        queryset=PlanoConta.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Conta'
    )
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
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['conta'].queryset = PlanoConta.objects.filter(
                escola=escola, ativo=True
            ).order_by('codigo')


class FiltroDiarioForm(forms.Form):
    """Form para filtro de Livro Diário"""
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
    tipo_documento = forms.ModelChoiceField(
        queryset=TipoDocumento.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Tipo de Documento',
        required=False
    )
