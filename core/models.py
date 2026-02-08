"""
Modelos base do sistema de gestão escolar.
Inclui: Escola (tenant), Usuário, Configurações, etc.
"""

from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.conf import settings
import uuid


class BaseModel(models.Model):
    """Modelo base com campos comuns para auditoria."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)
    atualizado_em = models.DateTimeField('Atualizado em', auto_now=True)
    ativo = models.BooleanField('Ativo', default=True)

    class Meta:
        abstract = True


class Provincia(models.Model):
    """Províncias de Angola."""
    codigo = models.CharField('Código', max_length=3, unique=True)
    nome = models.CharField('Nome', max_length=100)
    
    class Meta:
        verbose_name = 'Província'
        verbose_name_plural = 'Províncias'
        ordering = ['nome']
    
    def __str__(self):
        return self.nome


class Municipio(models.Model):
    """Municípios de Angola."""
    provincia = models.ForeignKey(Provincia, on_delete=models.CASCADE, related_name='municipios')
    nome = models.CharField('Nome', max_length=100)
    
    class Meta:
        verbose_name = 'Município'
        verbose_name_plural = 'Municípios'
        ordering = ['provincia', 'nome']
    
    def __str__(self):
        return f"{self.nome} - {self.provincia.nome}"


class Escola(BaseModel):
    """
    Modelo principal de Escola (Tenant).
    Cada escola é um tenant separado no sistema SaaS.
    """
    TIPO_CHOICES = [
        ('PUBLICA', 'Pública'),
        ('PRIVADA', 'Privada'),
        ('COMPARTICIPADA', 'Comparticipada'),
    ]
    
    NIVEL_CHOICES = [
        ('INICIACAO', 'Iniciação'),
        ('PRIMARIO', 'Ensino Primário'),
        ('I_CICLO', 'I Ciclo do Ensino Secundário'),
        ('II_CICLO', 'II Ciclo do Ensino Secundário'),
        ('TECNICO', 'Ensino Técnico-Profissional'),
        ('MISTO', 'Misto (Vários Níveis)'),
    ]
    
    # Identificação
    nome = models.CharField('Nome da Escola', max_length=200)
    nome_curto = models.CharField('Nome Curto', max_length=50, blank=True)
    codigo_med = models.CharField('Código MED', max_length=20, blank=True, 
                                   help_text='Código do Ministério da Educação')
    nif = models.CharField('NIF', max_length=14, unique=True,
                          validators=[RegexValidator(r'^\d{14}$', 'NIF deve ter 14 dígitos')])
    
    # Tipo e nível
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    nivel_ensino = models.CharField('Nível de Ensino', max_length=20, choices=NIVEL_CHOICES)
    
    # Localização
    provincia = models.ForeignKey(Provincia, on_delete=models.PROTECT, 
                                   verbose_name='Província')
    municipio = models.ForeignKey(Municipio, on_delete=models.PROTECT,
                                   verbose_name='Município')
    endereco = models.TextField('Endereço')
    
    # Contactos
    telefone_validator = RegexValidator(r'^\+?244\d{9}$', 'Formato: +244XXXXXXXXX')
    telefone = models.CharField('Telefone', max_length=15, validators=[telefone_validator])
    telefone_alternativo = models.CharField('Telefone Alternativo', max_length=15, 
                                             blank=True, validators=[telefone_validator])
    email = models.EmailField('Email')
    website = models.URLField('Website', blank=True)
    
    # Imagem
    logo = models.ImageField('Logo', upload_to='escolas/logos/', blank=True, null=True)
    
    # Configurações do plano SaaS
    plano = models.CharField('Plano', max_length=20, default='BASICO',
                            choices=[
                                ('BASICO', 'Básico'),
                                ('STANDARD', 'Standard'),
                                ('PREMIUM', 'Premium'),
                                ('ENTERPRISE', 'Enterprise'),
                            ])
    limite_alunos = models.PositiveIntegerField('Limite de Alunos', default=500)
    data_expiracao = models.DateField('Data de Expiração', null=True, blank=True)
    
    # Configurações pedagógicas
    nota_minima_aprovacao = models.DecimalField(
        'Nota Mínima de Aprovação',
        max_digits=4, decimal_places=2,
        default=10.00,
        validators=[MinValueValidator(0), MaxValueValidator(20)]
    )
    
    class Meta:
        verbose_name = 'Escola'
        verbose_name_plural = 'Escolas'
        ordering = ['nome']
    
    def __str__(self):
        return self.nome
    
    @property
    def plano_ativo(self):
        if self.data_expiracao:
            return self.data_expiracao >= timezone.now().date()
        return True


class UsuarioManager(BaseUserManager):
    """Manager customizado para o modelo de Usuário."""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email é obrigatório')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('tipo', 'ADMIN')
        return self.create_user(email, password, **extra_fields)


class Usuario(AbstractUser):
    """
    Modelo de Usuário customizado.
    Utiliza email como identificador principal.
    """
    TIPO_CHOICES = [
        ('ADMIN', 'Administrador do Sistema'),
        ('DIRETOR', 'Diretor'),
        ('SUBDIRETOR', 'Subdiretor'),
        ('COORDENADOR', 'Coordenador Pedagógico'),
        ('PROFESSOR', 'Professor'),
        ('SECRETARIO', 'Secretário'),
        ('FINANCEIRO', 'Responsável Financeiro'),
        ('CONTABILISTA', 'Contabilista'),
        ('RH', 'Recursos Humanos'),
        ('ENCARREGADO', 'Encarregado de Educação'),
        ('ALUNO', 'Aluno'),
    ]
    
    GENERO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]
    
    # Remover username e usar email
    username = None
    email = models.EmailField('Email', unique=True)
    
    # Dados pessoais
    nome_completo = models.CharField('Nome Completo', max_length=200)
    genero = models.CharField('Género', max_length=1, choices=GENERO_CHOICES, blank=True)
    data_nascimento = models.DateField('Data de Nascimento', null=True, blank=True)
    bilhete_identidade = models.CharField('Bilhete de Identidade', max_length=20, blank=True)
    
    # Contacto
    telefone = models.CharField('Telefone', max_length=15, blank=True)
    endereco = models.TextField('Endereço', blank=True)
    
    # Vínculo com escola
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, 
                               related_name='usuarios', null=True, blank=True)
    tipo = models.CharField('Tipo de Usuário', max_length=20, choices=TIPO_CHOICES)
    
    # Foto
    foto = models.ImageField('Foto', upload_to='usuarios/fotos/', blank=True, null=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nome_completo']
    
    objects = UsuarioManager()
    
    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'
        ordering = ['nome_completo']
    
    def __str__(self):
        return self.nome_completo or self.email
    
    @property
    def primeiro_nome(self):
        return self.nome_completo.split()[0] if self.nome_completo else ''


class AnoLetivo(BaseModel):
    """Ano letivo da escola."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='anos_letivos')
    ano = models.CharField('Ano Letivo', max_length=9, 
                          help_text='Ex: 2024/2025')
    data_inicio = models.DateField('Data de Início')
    data_fim = models.DateField('Data de Término')
    atual = models.BooleanField('Ano Atual', default=False)
    
    class Meta:
        verbose_name = 'Ano Letivo'
        verbose_name_plural = 'Anos Letivos'
        ordering = ['-ano']
        unique_together = ['escola', 'ano']
    
    def __str__(self):
        return f"{self.ano} - {self.escola.nome_curto or self.escola.nome}"
    
    def save(self, *args, **kwargs):
        # Garantir que só há um ano atual por escola
        if self.atual:
            AnoLetivo.objects.filter(escola=self.escola, atual=True).update(atual=False)
        super().save(*args, **kwargs)


class Trimestre(BaseModel):
    """Trimestres do ano letivo."""
    NUMERO_CHOICES = [
        (1, '1º Trimestre'),
        (2, '2º Trimestre'),
        (3, '3º Trimestre'),
    ]
    
    ano_letivo = models.ForeignKey(AnoLetivo, on_delete=models.CASCADE, 
                                    related_name='trimestres')
    numero = models.PositiveSmallIntegerField('Número', choices=NUMERO_CHOICES)
    data_inicio = models.DateField('Data de Início')
    data_fim = models.DateField('Data de Término')
    encerrado = models.BooleanField('Encerrado', default=False)
    
    class Meta:
        verbose_name = 'Trimestre'
        verbose_name_plural = 'Trimestres'
        ordering = ['ano_letivo', 'numero']
        unique_together = ['ano_letivo', 'numero']
    
    def __str__(self):
        return f"{self.get_numero_display()} - {self.ano_letivo.ano}"


class ConfiguracaoSistema(BaseModel):
    """Configurações gerais do sistema por escola."""
    escola = models.OneToOneField(Escola, on_delete=models.CASCADE, 
                                   related_name='configuracao')
    
    # Configurações de notas
    nota_maxima = models.DecimalField('Nota Máxima', max_digits=4, decimal_places=2, default=20.00)
    nota_minima = models.DecimalField('Nota Mínima', max_digits=4, decimal_places=2, default=0.00)
    peso_mac = models.DecimalField('Peso MAC (%)', max_digits=5, decimal_places=2, default=40.00,
                                   help_text='Média de Avaliação Contínua')
    peso_prova = models.DecimalField('Peso Prova (%)', max_digits=5, decimal_places=2, default=60.00,
                                     help_text='Prova Trimestral')
    
    # Configurações financeiras
    dia_vencimento_propina = models.PositiveSmallIntegerField(
        'Dia de Vencimento da Propina', default=10,
        validators=[MinValueValidator(1), MaxValueValidator(28)]
    )
    percentagem_multa = models.DecimalField(
        'Percentagem de Multa por Atraso', 
        max_digits=5, decimal_places=2, default=5.00
    )
    dias_tolerancia = models.PositiveSmallIntegerField('Dias de Tolerância', default=5)
    
    # Configurações de RH
    hora_entrada = models.TimeField('Hora de Entrada', default='07:30')
    hora_saida = models.TimeField('Hora de Saída', default='15:30')
    tolerancia_atraso = models.PositiveSmallIntegerField('Tolerância Atraso (min)', default=15)
    
    class Meta:
        verbose_name = 'Configuração do Sistema'
        verbose_name_plural = 'Configurações do Sistema'
    
    def __str__(self):
        return f"Configurações - {self.escola.nome_curto or self.escola.nome}"


class LogAtividade(models.Model):
    """Log de atividades do sistema para auditoria."""
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, 
                                null=True, related_name='logs')
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, 
                               related_name='logs')
    acao = models.CharField('Ação', max_length=50)
    modelo = models.CharField('Modelo', max_length=100)
    objeto_id = models.CharField('ID do Objeto', max_length=36)
    dados_anteriores = models.JSONField('Dados Anteriores', null=True, blank=True)
    dados_novos = models.JSONField('Dados Novos', null=True, blank=True)
    ip = models.GenericIPAddressField('Endereço IP', null=True, blank=True)
    criado_em = models.DateTimeField('Data/Hora', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Log de Atividade'
        verbose_name_plural = 'Logs de Atividades'
        ordering = ['-criado_em']
    
    def __str__(self):
        return f"{self.usuario} - {self.acao} - {self.modelo}"
