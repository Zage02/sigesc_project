"""
Formulários do módulo pedagógico.
"""

from django import forms
from django.core.exceptions import ValidationError
from .models import (
    Aluno, Turma, Matricula, Disciplina, Classe, NivelEnsino,
    Turno, Sala, TurmaDisciplina, Avaliacao, Nota, TipoAvaliacao,
    Presenca, CurriculoClasse
)
from apps.core.models import AnoLetivo, Trimestre


class AlunoForm(forms.ModelForm):
    """Formulário de aluno."""
    
    class Meta:
        model = Aluno
        fields = [
            'numero_matricula', 'nome_completo', 'genero', 'data_nascimento',
            'naturalidade', 'nacionalidade', 'tipo_documento', 'numero_documento',
            'nome_pai', 'nome_mae', 'encarregado_nome', 'encarregado_parentesco',
            'encarregado_telefone', 'encarregado_email', 'encarregado_profissao',
            'endereco', 'bairro', 'municipio', 'provincia', 'tipo_sanguineo',
            'alergias', 'condicoes_medicas', 'foto', 'observacoes'
        ]
        widgets = {
            'numero_matricula': forms.TextInput(attrs={'class': 'form-control'}),
            'nome_completo': forms.TextInput(attrs={'class': 'form-control'}),
            'genero': forms.Select(attrs={'class': 'form-select'}),
            'data_nascimento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'naturalidade': forms.TextInput(attrs={'class': 'form-control'}),
            'nacionalidade': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_documento': forms.Select(attrs={'class': 'form-select'}),
            'numero_documento': forms.TextInput(attrs={'class': 'form-control'}),
            'nome_pai': forms.TextInput(attrs={'class': 'form-control'}),
            'nome_mae': forms.TextInput(attrs={'class': 'form-control'}),
            'encarregado_nome': forms.TextInput(attrs={'class': 'form-control'}),
            'encarregado_parentesco': forms.TextInput(attrs={'class': 'form-control'}),
            'encarregado_telefone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+244XXXXXXXXX'}),
            'encarregado_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'encarregado_profissao': forms.TextInput(attrs={'class': 'form-control'}),
            'endereco': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'bairro': forms.TextInput(attrs={'class': 'form-control'}),
            'municipio': forms.TextInput(attrs={'class': 'form-control'}),
            'provincia': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_sanguineo': forms.TextInput(attrs={'class': 'form-control'}),
            'alergias': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'condicoes_medicas': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.escola = escola
    
    def clean_numero_matricula(self):
        numero = self.cleaned_data.get('numero_matricula')
        if self.escola:
            qs = Aluno.objects.filter(escola=self.escola, numero_matricula=numero)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError('Este número de matrícula já existe.')
        return numero


class TurmaForm(forms.ModelForm):
    """Formulário de turma."""
    
    class Meta:
        model = Turma
        fields = ['ano_letivo', 'classe', 'nome', 'turno', 'sala', 
                  'capacidade_maxima', 'diretor_turma']
        widgets = {
            'ano_letivo': forms.Select(attrs={'class': 'form-select'}),
            'classe': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: A, B, C'}),
            'turno': forms.Select(attrs={'class': 'form-select'}),
            'sala': forms.Select(attrs={'class': 'form-select'}),
            'capacidade_maxima': forms.NumberInput(attrs={'class': 'form-control'}),
            'diretor_turma': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['ano_letivo'].queryset = AnoLetivo.objects.filter(escola=escola)
            self.fields['classe'].queryset = Classe.objects.filter(escola=escola)
            self.fields['turno'].queryset = Turno.objects.filter(escola=escola)
            self.fields['sala'].queryset = Sala.objects.filter(escola=escola)
            # Professor para diretor de turma
            from apps.rh.models import Funcionario
            self.fields['diretor_turma'].queryset = Funcionario.objects.filter(
                escola=escola, cargo__tipo='PROFESSOR', ativo=True
            )


class MatriculaForm(forms.ModelForm):
    """Formulário de matrícula."""
    
    class Meta:
        model = Matricula
        fields = ['aluno', 'turma', 'escola_anterior']
        widgets = {
            'aluno': forms.Select(attrs={'class': 'form-select'}),
            'turma': forms.Select(attrs={'class': 'form-select'}),
            'escola_anterior': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['aluno'].queryset = Aluno.objects.filter(escola=escola, ativo=True)
            ano_atual = AnoLetivo.objects.filter(escola=escola, atual=True).first()
            if ano_atual:
                self.fields['turma'].queryset = Turma.objects.filter(ano_letivo=ano_atual)
    
    def clean(self):
        cleaned_data = super().clean()
        aluno = cleaned_data.get('aluno')
        turma = cleaned_data.get('turma')
        
        if aluno and turma:
            # Verificar se já está matriculado no mesmo ano letivo
            if Matricula.objects.filter(
                aluno=aluno, 
                turma__ano_letivo=turma.ano_letivo,
                ativa=True
            ).exists():
                raise ValidationError('Este aluno já está matriculado no ano letivo atual.')
            
            # Verificar vagas
            if turma.vagas_disponiveis <= 0:
                raise ValidationError('Esta turma não tem vagas disponíveis.')
        
        return cleaned_data


class DisciplinaForm(forms.ModelForm):
    """Formulário de disciplina."""
    
    class Meta:
        model = Disciplina
        fields = ['codigo', 'nome', 'abreviatura', 'carga_horaria_semanal']
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'abreviatura': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 10}),
            'carga_horaria_semanal': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class ClasseForm(forms.ModelForm):
    """Formulário de classe."""
    
    class Meta:
        model = Classe
        fields = ['nivel', 'nome', 'numero']
        widgets = {
            'nivel': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 7ª Classe'}),
            'numero': forms.NumberInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            self.fields['nivel'].queryset = NivelEnsino.objects.filter(escola=escola)


class NivelEnsinoForm(forms.ModelForm):
    """Formulário de nível de ensino."""
    
    class Meta:
        model = NivelEnsino
        fields = ['codigo', 'nome', 'descricao', 'ordem']
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class TurnoForm(forms.ModelForm):
    """Formulário de turno."""
    
    class Meta:
        model = Turno
        fields = ['nome', 'hora_inicio', 'hora_fim']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'hora_inicio': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hora_fim': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }


class SalaForm(forms.ModelForm):
    """Formulário de sala."""
    
    class Meta:
        model = Sala
        fields = ['codigo', 'nome', 'capacidade', 'bloco']
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'capacidade': forms.NumberInput(attrs={'class': 'form-control'}),
            'bloco': forms.TextInput(attrs={'class': 'form-control'}),
        }


class TurmaDisciplinaForm(forms.ModelForm):
    """Formulário de associação turma-disciplina-professor."""
    
    class Meta:
        model = TurmaDisciplina
        fields = ['turma', 'disciplina', 'professor']
        widgets = {
            'turma': forms.Select(attrs={'class': 'form-select'}),
            'disciplina': forms.Select(attrs={'class': 'form-select'}),
            'professor': forms.Select(attrs={'class': 'form-select'}),
        }


class TipoAvaliacaoForm(forms.ModelForm):
    """Formulário de tipo de avaliação."""
    
    class Meta:
        model = TipoAvaliacao
        fields = ['codigo', 'nome', 'peso', 'quantidade_por_trimestre']
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control'}),
            'quantidade_por_trimestre': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class AvaliacaoForm(forms.ModelForm):
    """Formulário de avaliação."""
    
    class Meta:
        model = Avaliacao
        fields = ['turma_disciplina', 'trimestre', 'tipo', 'numero', 'data', 'descricao']
        widgets = {
            'turma_disciplina': forms.Select(attrs={'class': 'form-select'}),
            'trimestre': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'numero': forms.NumberInput(attrs={'class': 'form-control'}),
            'data': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'descricao': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, escola=None, **kwargs):
        super().__init__(*args, **kwargs)
        if escola:
            ano_atual = AnoLetivo.objects.filter(escola=escola, atual=True).first()
            if ano_atual:
                self.fields['turma_disciplina'].queryset = TurmaDisciplina.objects.filter(
                    turma__ano_letivo=ano_atual
                )
                self.fields['trimestre'].queryset = ano_atual.trimestres.all()
            self.fields['tipo'].queryset = TipoAvaliacao.objects.filter(escola=escola)


class NotaForm(forms.ModelForm):
    """Formulário de nota."""
    
    class Meta:
        model = Nota
        fields = ['valor', 'faltou', 'observacao']
        widgets = {
            'valor': forms.NumberInput(attrs={
                'class': 'form-control', 
                'min': 0, 
                'max': 20,
                'step': 0.5
            }),
            'faltou': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'observacao': forms.TextInput(attrs={'class': 'form-control'}),
        }


class PresencaForm(forms.ModelForm):
    """Formulário de presença."""
    
    class Meta:
        model = Presenca
        fields = ['data', 'tipo', 'observacao']
        widgets = {
            'data': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'observacao': forms.TextInput(attrs={'class': 'form-control'}),
        }


class CurriculoClasseForm(forms.ModelForm):
    """Formulário de currículo da classe."""
    
    class Meta:
        model = CurriculoClasse
        fields = ['classe', 'disciplina', 'obrigatoria', 'peso']
        widgets = {
            'classe': forms.Select(attrs={'class': 'form-select'}),
            'disciplina': forms.Select(attrs={'class': 'form-select'}),
            'obrigatoria': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'step': 0.01}),
        }
