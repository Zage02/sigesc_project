# -*- coding: utf-8 -*-
"""
Forms do Módulo de Recursos Humanos
Sistema de Gestão Escolar - Angola
"""

from django import forms
from django.core.exceptions import ValidationError
from decimal import Decimal

from .models import (
    Departamento, Cargo, TabelaIRT, Funcionario, Contrato,
    FolhaPagamento, ItemFolhaPagamento, TipoEvento,
    RegistroPonto, Ferias, Falta, Aviso, ConfiguracaoRH
)


class DepartamentoForm(forms.ModelForm):
    """Form para Departamento"""
    class Meta:
        model = Departamento
        fields = ['nome', 'sigla', 'descricao', 'responsavel', 'ativo']
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do departamento'
            }),
            'sigla': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: ADM, PED, FIN'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'responsavel': forms.Select(attrs={'class': 'form-select'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['responsavel'].queryset = Funcionario.objects.filter(
                escola=escola, ativo=True
            )


class CargoForm(forms.ModelForm):
    """Form para Cargo"""
    class Meta:
        model = Cargo
        fields = [
            'nome', 'descricao', 'nivel', 'carga_horaria_semanal',
            'salario_minimo', 'salario_maximo',
            'subsidio_alimentacao', 'subsidio_transporte', 'ativo'
        ]
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do cargo'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'nivel': forms.Select(attrs={'class': 'form-select'}),
            'carga_horaria_semanal': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '44'
            }),
            'salario_minimo': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'salario_maximo': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'subsidio_alimentacao': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'subsidio_transporte': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        salario_min = cleaned_data.get('salario_minimo')
        salario_max = cleaned_data.get('salario_maximo')
        
        if salario_min and salario_max and salario_min > salario_max:
            raise ValidationError(
                'O salário mínimo não pode ser maior que o salário máximo.'
            )
        
        return cleaned_data


class FuncionarioForm(forms.ModelForm):
    """Form para Funcionário"""
    class Meta:
        model = Funcionario
        fields = [
            # Dados pessoais
            'numero_funcionario', 'nome_completo', 'data_nascimento',
            'genero', 'estado_civil', 'nacionalidade', 'naturalidade',
            # Documentos
            'bi_numero', 'bi_data_emissao', 'bi_data_validade', 'nif', 'inss_numero',
            # Contactos
            'telefone', 'telefone_alternativo', 'email',
            # Endereço
            'endereco', 'bairro', 'municipio',
            # Dados profissionais
            'tipo', 'cargo', 'departamento',
            # Formação
            'habilitacao_literaria', 'formacao_academica',
            # Dados bancários
            'banco', 'iban',
            # Foto
            'foto',
            # Controle
            'data_admissao', 'ativo'
        ]
        widgets = {
            'numero_funcionario': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: FUNC001'
            }),
            'nome_completo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome completo do funcionário'
            }),
            'data_nascimento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'genero': forms.Select(attrs={'class': 'form-select'}),
            'estado_civil': forms.Select(attrs={'class': 'form-select'}),
            'nacionalidade': forms.TextInput(attrs={
                'class': 'form-control',
                'value': 'Angolana'
            }),
            'naturalidade': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Naturalidade'
            }),
            'bi_numero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número do BI'
            }),
            'bi_data_emissao': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'bi_data_validade': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'nif': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'NIF (14 dígitos)',
                'maxlength': '14'
            }),
            'inss_numero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número INSS'
            }),
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+244 XXX XXX XXX'
            }),
            'telefone_alternativo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+244 XXX XXX XXX'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@exemplo.co.ao'
            }),
            'endereco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Endereço completo'
            }),
            'bairro': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Bairro'
            }),
            'municipio': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'cargo': forms.Select(attrs={'class': 'form-select'}),
            'departamento': forms.Select(attrs={'class': 'form-select'}),
            'habilitacao_literaria': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Licenciatura em Educação'
            }),
            'formacao_academica': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'banco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome do banco'
            }),
            'iban': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'IBAN'
            }),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
            'data_admissao': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['cargo'].queryset = Cargo.objects.filter(
                escola=escola, ativo=True
            )
            self.fields['departamento'].queryset = Departamento.objects.filter(
                escola=escola, ativo=True
            )
    
    def clean_nif(self):
        nif = self.cleaned_data.get('nif')
        if nif and len(nif) != 14:
            raise ValidationError('O NIF deve ter 14 dígitos.')
        return nif


class ContratoForm(forms.ModelForm):
    """Form para Contrato"""
    class Meta:
        model = Contrato
        fields = [
            'tipo', 'data_inicio', 'data_fim',
            'salario_base', 'subsidio_alimentacao', 'subsidio_transporte',
            'outros_subsidios', 'carga_horaria_semanal',
            'periodo_experiencia_dias', 'observacoes', 'ativo'
        ]
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'salario_base': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'subsidio_alimentacao': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'subsidio_transporte': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'outros_subsidios': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'carga_horaria_semanal': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '44'
            }),
            'periodo_experiencia_dias': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'observacoes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class FolhaPagamentoForm(forms.ModelForm):
    """Form para Folha de Pagamento"""
    class Meta:
        model = FolhaPagamento
        fields = ['mes', 'ano', 'observacoes']
        widgets = {
            'mes': forms.Select(
                choices=[(i, f'{i:02d}') for i in range(1, 13)],
                attrs={'class': 'form-select'}
            ),
            'ano': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '2000',
                'max': '2100'
            }),
            'observacoes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class ItemFolhaPagamentoForm(forms.ModelForm):
    """Form para Item da Folha de Pagamento"""
    class Meta:
        model = ItemFolhaPagamento
        fields = [
            'outros_proventos', 'horas_extras', 'bonus',
            'faltas', 'adiantamentos', 'outros_descontos',
            'dias_trabalhados', 'dias_faltas'
        ]
        widgets = {
            'outros_proventos': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'horas_extras': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'bonus': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'faltas': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'adiantamentos': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'outros_descontos': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'dias_trabalhados': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '31'
            }),
            'dias_faltas': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '31'
            }),
        }


class RegistroPontoForm(forms.ModelForm):
    """Form para Registro de Ponto"""
    class Meta:
        model = RegistroPonto
        fields = ['funcionario', 'data', 'tipo', 'hora', 'justificativa']
        widgets = {
            'funcionario': forms.Select(attrs={'class': 'form-select'}),
            'data': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'hora': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'justificativa': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['funcionario'].queryset = Funcionario.objects.filter(
                escola=escola, ativo=True
            )


class FeriasForm(forms.ModelForm):
    """Form para Férias"""
    class Meta:
        model = Ferias
        fields = [
            'funcionario', 'ano_referencia', 'data_inicio', 'data_fim',
            'observacoes'
        ]
        widgets = {
            'funcionario': forms.Select(attrs={'class': 'form-select'}),
            'ano_referencia': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '2000'
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'observacoes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['funcionario'].queryset = Funcionario.objects.filter(
                escola=escola, ativo=True
            )
    
    def clean(self):
        cleaned_data = super().clean()
        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        
        if data_inicio and data_fim and data_inicio >= data_fim:
            raise ValidationError(
                'A data de início deve ser anterior à data de fim.'
            )
        
        return cleaned_data


class FaltaForm(forms.ModelForm):
    """Form para Falta"""
    class Meta:
        model = Falta
        fields = ['funcionario', 'data', 'tipo', 'motivo', 'documento', 'descontar']
        widgets = {
            'funcionario': forms.Select(attrs={'class': 'form-select'}),
            'data': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'motivo': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'documento': forms.FileInput(attrs={'class': 'form-control'}),
            'descontar': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['funcionario'].queryset = Funcionario.objects.filter(
                escola=escola, ativo=True
            )


class AvisoForm(forms.ModelForm):
    """Form para Aviso/Advertência"""
    class Meta:
        model = Aviso
        fields = [
            'funcionario', 'tipo', 'data', 'motivo', 'descricao',
            'dias_suspensao', 'documento'
        ]
        widgets = {
            'funcionario': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'data': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'motivo': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),
            'dias_suspensao': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'documento': forms.FileInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['funcionario'].queryset = Funcionario.objects.filter(
                escola=escola, ativo=True
            )


class ConfiguracaoRHForm(forms.ModelForm):
    """Form para Configuração de RH"""
    class Meta:
        model = ConfiguracaoRH
        fields = [
            'hora_entrada', 'hora_saida', 'hora_almoco_inicio', 'hora_almoco_fim',
            'tolerancia_atraso_minutos', 'dias_ferias_ano',
            'percentual_subsidio_ferias',
            'percentual_hora_extra_normal', 'percentual_hora_extra_noturna',
            'percentual_hora_extra_feriado'
        ]
        widgets = {
            'hora_entrada': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'hora_saida': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'hora_almoco_inicio': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'hora_almoco_fim': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'tolerancia_atraso_minutos': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'dias_ferias_ano': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'percentual_subsidio_ferias': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'percentual_hora_extra_normal': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'percentual_hora_extra_noturna': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'percentual_hora_extra_feriado': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
        }


class TabelaIRTForm(forms.ModelForm):
    """Form para Tabela IRT"""
    class Meta:
        model = TabelaIRT
        fields = [
            'ano', 'escalao', 'limite_inferior', 'limite_superior',
            'taxa', 'parcela_abater'
        ]
        widgets = {
            'ano': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '2000'
            }),
            'escalao': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '15'
            }),
            'limite_inferior': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'limite_superior': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'taxa': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'max': '100'
            }),
            'parcela_abater': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
        }


class FiltroFolhaPagamentoForm(forms.Form):
    """Form para filtro de Folha de Pagamento"""
    mes = forms.ChoiceField(
        choices=[(i, f'{i:02d}') for i in range(1, 13)],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Mês',
        required=False
    )
    ano = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label='Ano',
        required=False
    )
    status = forms.ChoiceField(
        choices=[('', 'Todos')] + list(FolhaPagamento.STATUS_CHOICES),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Status',
        required=False
    )


class FiltroFuncionarioForm(forms.Form):
    """Form para filtro de Funcionários"""
    busca = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nome ou número...'
        }),
        label='Busca',
        required=False
    )
    departamento = forms.ModelChoiceField(
        queryset=Departamento.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Departamento',
        required=False
    )
    cargo = forms.ModelChoiceField(
        queryset=Cargo.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Cargo',
        required=False
    )
    tipo = forms.ChoiceField(
        choices=[('', 'Todos')] + list(Funcionario.TIPO_CHOICES),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Tipo',
        required=False
    )
    ativo = forms.ChoiceField(
        choices=[('', 'Todos'), ('1', 'Ativos'), ('0', 'Inativos')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Status',
        required=False
    )
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['departamento'].queryset = Departamento.objects.filter(
                escola=escola
            )
            self.fields['cargo'].queryset = Cargo.objects.filter(
                escola=escola
            )
