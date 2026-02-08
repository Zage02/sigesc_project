"""
Formulários do app core.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Usuario, Escola, AnoLetivo, Trimestre, ConfiguracaoSistema


class LoginForm(forms.Form):
    """Formulário de login."""
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'seu@email.com',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Sua senha'
        })
    )
    remember = forms.BooleanField(
        label='Lembrar-me',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )


class UsuarioForm(forms.ModelForm):
    """Formulário de usuário."""
    
    class Meta:
        model = Usuario
        fields = [
            'email', 'nome_completo', 'genero', 'data_nascimento',
            'bilhete_identidade', 'telefone', 'endereco', 'tipo', 'foto'
        ]
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'nome_completo': forms.TextInput(attrs={'class': 'form-control'}),
            'genero': forms.Select(attrs={'class': 'form-select'}),
            'data_nascimento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'bilhete_identidade': forms.TextInput(attrs={'class': 'form-control'}),
            'telefone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+244XXXXXXXXX'
            }),
            'endereco': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
        }


class UsuarioCreateForm(UserCreationForm):
    """Formulário de criação de usuário."""
    
    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = [
            'email', 'nome_completo', 'genero', 'data_nascimento',
            'bilhete_identidade', 'telefone', 'endereco', 'tipo'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'


class EscolaForm(forms.ModelForm):
    """Formulário de escola."""
    
    class Meta:
        model = Escola
        fields = [
            'nome', 'nome_curto', 'codigo_med', 'nif', 'tipo', 'nivel_ensino',
            'provincia', 'municipio', 'endereco', 'telefone', 'telefone_alternativo',
            'email', 'website', 'logo', 'nota_minima_aprovacao'
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'nome_curto': forms.TextInput(attrs={'class': 'form-control'}),
            'codigo_med': forms.TextInput(attrs={'class': 'form-control'}),
            'nif': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'nivel_ensino': forms.Select(attrs={'class': 'form-select'}),
            'provincia': forms.Select(attrs={'class': 'form-select'}),
            'municipio': forms.Select(attrs={'class': 'form-select'}),
            'endereco': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'telefone': forms.TextInput(attrs={'class': 'form-control'}),
            'telefone_alternativo': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
            'logo': forms.FileInput(attrs={'class': 'form-control'}),
            'nota_minima_aprovacao': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class AnoLetivoForm(forms.ModelForm):
    """Formulário de ano letivo."""
    
    class Meta:
        model = AnoLetivo
        fields = ['ano', 'data_inicio', 'data_fim', 'atual']
        widgets = {
            'ano': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '2024/2025'
            }),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'atual': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        data_inicio = cleaned_data.get('data_inicio')
        data_fim = cleaned_data.get('data_fim')
        
        if data_inicio and data_fim:
            if data_inicio >= data_fim:
                raise forms.ValidationError(
                    'A data de início deve ser anterior à data de término.'
                )
        
        return cleaned_data


class TrimestreForm(forms.ModelForm):
    """Formulário de trimestre."""
    
    class Meta:
        model = Trimestre
        fields = ['numero', 'data_inicio', 'data_fim', 'encerrado']
        widgets = {
            'numero': forms.Select(attrs={'class': 'form-select'}),
            'data_inicio': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'data_fim': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'encerrado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ConfiguracaoForm(forms.ModelForm):
    """Formulário de configurações do sistema."""
    
    class Meta:
        model = ConfiguracaoSistema
        fields = [
            'nota_maxima', 'nota_minima', 'peso_mac', 'peso_prova',
            'dia_vencimento_propina', 'percentagem_multa', 'dias_tolerancia',
            'hora_entrada', 'hora_saida', 'tolerancia_atraso'
        ]
        widgets = {
            'nota_maxima': forms.NumberInput(attrs={'class': 'form-control'}),
            'nota_minima': forms.NumberInput(attrs={'class': 'form-control'}),
            'peso_mac': forms.NumberInput(attrs={'class': 'form-control'}),
            'peso_prova': forms.NumberInput(attrs={'class': 'form-control'}),
            'dia_vencimento_propina': forms.NumberInput(attrs={'class': 'form-control'}),
            'percentagem_multa': forms.NumberInput(attrs={'class': 'form-control'}),
            'dias_tolerancia': forms.NumberInput(attrs={'class': 'form-control'}),
            'hora_entrada': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'hora_saida': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'tolerancia_atraso': forms.NumberInput(attrs={'class': 'form-control'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        peso_mac = cleaned_data.get('peso_mac') or 0
        peso_prova = cleaned_data.get('peso_prova') or 0
        
        if peso_mac + peso_prova != 100:
            raise forms.ValidationError(
                'A soma dos pesos (MAC + Prova) deve ser igual a 100%.'
            )
        
        return cleaned_data
