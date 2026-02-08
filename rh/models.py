# -*- coding: utf-8 -*-
"""
Models do Módulo de Recursos Humanos
Sistema de Gestão Escolar - Angola

Implementa:
- IRT (Imposto sobre Rendimento do Trabalho) - Tabela 2024
- INSS (Instituto Nacional de Segurança Social) - 3% trabalhador + 8% entidade
- Salário Mínimo: 32.181 Kz (2024)
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.conf import settings
from decimal import Decimal
from datetime import date, timedelta


class Departamento(models.Model):
    """Departamentos da escola"""
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='departamentos',
        verbose_name='Escola'
    )
    nome = models.CharField(max_length=100, verbose_name='Nome')
    sigla = models.CharField(max_length=10, blank=True, null=True, verbose_name='Sigla')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')
    responsavel = models.ForeignKey(
        'Funcionario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='departamentos_chefiados',
        verbose_name='Responsável'
    )
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    
    class Meta:
        verbose_name = 'Departamento'
        verbose_name_plural = 'Departamentos'
        ordering = ['nome']
        unique_together = ['escola', 'nome']
    
    def __str__(self):
        return self.nome


class Cargo(models.Model):
    """Cargos e funções"""
    NIVEL_CHOICES = [
        ('operacional', 'Operacional'),
        ('tecnico', 'Técnico'),
        ('supervisao', 'Supervisão'),
        ('gerencia', 'Gerência'),
        ('direcao', 'Direção'),
    ]
    
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='cargos',
        verbose_name='Escola'
    )
    nome = models.CharField(max_length=100, verbose_name='Nome')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')
    nivel = models.CharField(
        max_length=20,
        choices=NIVEL_CHOICES,
        default='operacional',
        verbose_name='Nível'
    )
    carga_horaria_semanal = models.PositiveSmallIntegerField(
        default=40,
        verbose_name='Carga Horária Semanal'
    )
    
    # Faixa salarial
    salario_minimo = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        verbose_name='Salário Mínimo (Kz)'
    )
    salario_maximo = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        verbose_name='Salário Máximo (Kz)'
    )
    
    # Benefícios padrão do cargo
    subsidio_alimentacao = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Subsídio de Alimentação (Kz)'
    )
    subsidio_transporte = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Subsídio de Transporte (Kz)'
    )
    
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    
    class Meta:
        verbose_name = 'Cargo'
        verbose_name_plural = 'Cargos'
        ordering = ['nivel', 'nome']
        unique_together = ['escola', 'nome']
    
    def __str__(self):
        return f'{self.nome} ({self.get_nivel_display()})'


class TabelaIRT(models.Model):
    """
    Tabela do Imposto sobre Rendimento do Trabalho - Angola 2024
    
    Escalões:
    1. Até 70.000 Kz - Isento
    2. 70.001 a 100.000 - 10%
    3. 100.001 a 150.000 - 13%
    4. 150.001 a 200.000 - 16%
    5. 200.001 a 300.000 - 18%
    6. 300.001 a 500.000 - 19%
    7. 500.001 a 1.000.000 - 20%
    8. 1.000.001 a 1.500.000 - 21%
    9. 1.500.001 a 2.000.000 - 22%
    10. Acima de 2.000.000 - 25%
    """
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='tabelas_irt',
        verbose_name='Escola'
    )
    ano = models.PositiveIntegerField(verbose_name='Ano')
    escalao = models.PositiveSmallIntegerField(verbose_name='Escalão')
    limite_inferior = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='Limite Inferior (Kz)'
    )
    limite_superior = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Limite Superior (Kz)'
    )
    taxa = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name='Taxa (%)'
    )
    parcela_abater = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Parcela a Abater (Kz)'
    )
    
    class Meta:
        verbose_name = 'Tabela IRT'
        verbose_name_plural = 'Tabelas IRT'
        ordering = ['ano', 'escalao']
        unique_together = ['escola', 'ano', 'escalao']
    
    def __str__(self):
        return f'Escalão {self.escalao} - {self.taxa}%'
    
    @classmethod
    def calcular_irt(cls, escola, ano, salario_bruto):
        """Calcula o IRT baseado no salário bruto"""
        tabela = cls.objects.filter(
            escola=escola,
            ano=ano,
            limite_inferior__lte=salario_bruto
        ).order_by('-limite_inferior').first()
        
        if not tabela:
            return Decimal('0')
        
        # Isento até o primeiro escalão
        if tabela.taxa == 0:
            return Decimal('0')
        
        # Cálculo: (Salário * Taxa%) - Parcela a Abater
        irt = (salario_bruto * tabela.taxa / 100) - tabela.parcela_abater
        
        return max(irt, Decimal('0'))


class Funcionario(models.Model):
    """Funcionários da escola"""
    TIPO_CHOICES = [
        ('docente', 'Docente'),
        ('administrativo', 'Administrativo'),
        ('tecnico', 'Técnico'),
        ('auxiliar', 'Auxiliar'),
        ('direcao', 'Direção'),
    ]
    
    ESTADO_CIVIL_CHOICES = [
        ('solteiro', 'Solteiro(a)'),
        ('casado', 'Casado(a)'),
        ('divorciado', 'Divorciado(a)'),
        ('viuvo', 'Viúvo(a)'),
        ('uniao_facto', 'União de Facto'),
    ]
    
    GENERO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]
    
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='funcionarios',
        verbose_name='Escola'
    )
    
    # Dados pessoais
    numero_funcionario = models.CharField(
        max_length=20,
        verbose_name='Número de Funcionário'
    )
    nome_completo = models.CharField(max_length=200, verbose_name='Nome Completo')
    data_nascimento = models.DateField(verbose_name='Data de Nascimento')
    genero = models.CharField(
        max_length=1,
        choices=GENERO_CHOICES,
        verbose_name='Género'
    )
    estado_civil = models.CharField(
        max_length=20,
        choices=ESTADO_CIVIL_CHOICES,
        default='solteiro',
        verbose_name='Estado Civil'
    )
    nacionalidade = models.CharField(
        max_length=50,
        default='Angolana',
        verbose_name='Nacionalidade'
    )
    naturalidade = models.CharField(max_length=100, verbose_name='Naturalidade')
    
    # Documentos
    bi_numero = models.CharField(
        max_length=20,
        verbose_name='Número do BI'
    )
    bi_data_emissao = models.DateField(
        blank=True,
        null=True,
        verbose_name='Data Emissão BI'
    )
    bi_data_validade = models.DateField(
        blank=True,
        null=True,
        verbose_name='Data Validade BI'
    )
    nif = models.CharField(
        max_length=14,
        verbose_name='NIF'
    )
    inss_numero = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Número INSS'
    )
    
    # Contactos
    telefone = models.CharField(max_length=20, verbose_name='Telefone')
    telefone_alternativo = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Telefone Alternativo'
    )
    email = models.EmailField(blank=True, null=True, verbose_name='E-mail')
    
    # Endereço
    endereco = models.CharField(max_length=200, verbose_name='Endereço')
    bairro = models.CharField(max_length=100, blank=True, null=True, verbose_name='Bairro')
    municipio = models.ForeignKey(
        'core.Municipio',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='Município'
    )
    
    # Dados profissionais
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        verbose_name='Tipo de Funcionário'
    )
    cargo = models.ForeignKey(
        Cargo,
        on_delete=models.PROTECT,
        related_name='funcionarios',
        verbose_name='Cargo'
    )
    departamento = models.ForeignKey(
        Departamento,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='funcionarios',
        verbose_name='Departamento'
    )
    
    # Formação
    habilitacao_literaria = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Habilitação Literária'
    )
    formacao_academica = models.TextField(
        blank=True,
        null=True,
        verbose_name='Formação Académica'
    )
    
    # Vínculo à conta de usuário
    usuario = models.OneToOneField(
        'core.Usuario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='funcionario',
        verbose_name='Usuário'
    )
    
    # Dados bancários
    banco = models.CharField(max_length=100, blank=True, null=True, verbose_name='Banco')
    iban = models.CharField(max_length=30, blank=True, null=True, verbose_name='IBAN')
    
    # Foto
    foto = models.ImageField(
        upload_to='funcionarios/fotos/',
        blank=True,
        null=True,
        verbose_name='Foto'
    )
    
    # Controle
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    data_admissao = models.DateField(verbose_name='Data de Admissão')
    data_demissao = models.DateField(blank=True, null=True, verbose_name='Data de Demissão')
    motivo_demissao = models.TextField(blank=True, null=True, verbose_name='Motivo da Demissão')
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Funcionário'
        verbose_name_plural = 'Funcionários'
        ordering = ['nome_completo']
        unique_together = [
            ['escola', 'numero_funcionario'],
            ['escola', 'bi_numero'],
            ['escola', 'nif'],
        ]
    
    def __str__(self):
        return f'{self.numero_funcionario} - {self.nome_completo}'
    
    @property
    def idade(self):
        if self.data_nascimento:
            today = date.today()
            return today.year - self.data_nascimento.year - (
                (today.month, today.day) < (self.data_nascimento.month, self.data_nascimento.day)
            )
        return None
    
    @property
    def tempo_servico(self):
        """Retorna tempo de serviço em anos, meses e dias"""
        if self.data_admissao:
            fim = self.data_demissao or date.today()
            delta = fim - self.data_admissao
            anos = delta.days // 365
            meses = (delta.days % 365) // 30
            dias = (delta.days % 365) % 30
            return {'anos': anos, 'meses': meses, 'dias': dias, 'total_dias': delta.days}
        return None
    
    @property
    def contrato_atual(self):
        return self.contratos.filter(ativo=True).first()


class Contrato(models.Model):
    """Contratos de trabalho"""
    TIPO_CHOICES = [
        ('efetivo', 'Contrato por Tempo Indeterminado'),
        ('prazo_certo', 'Contrato a Prazo Certo'),
        ('temporario', 'Contrato Temporário'),
        ('estagio', 'Contrato de Estágio'),
        ('prestacao_servico', 'Prestação de Serviço'),
    ]
    
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.CASCADE,
        related_name='contratos',
        verbose_name='Funcionário'
    )
    tipo = models.CharField(
        max_length=30,
        choices=TIPO_CHOICES,
        default='efetivo',
        verbose_name='Tipo de Contrato'
    )
    data_inicio = models.DateField(verbose_name='Data de Início')
    data_fim = models.DateField(blank=True, null=True, verbose_name='Data de Fim')
    
    # Remuneração
    salario_base = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='Salário Base (Kz)'
    )
    subsidio_alimentacao = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Subsídio de Alimentação (Kz)'
    )
    subsidio_transporte = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Subsídio de Transporte (Kz)'
    )
    outros_subsidios = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Outros Subsídios (Kz)'
    )
    
    # Carga horária
    carga_horaria_semanal = models.PositiveSmallIntegerField(
        default=40,
        verbose_name='Carga Horária Semanal'
    )
    
    # Período de experiência
    periodo_experiencia_dias = models.PositiveSmallIntegerField(
        default=90,
        verbose_name='Período de Experiência (dias)'
    )
    
    observacoes = models.TextField(blank=True, null=True, verbose_name='Observações')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Contrato'
        verbose_name_plural = 'Contratos'
        ordering = ['-data_inicio']
    
    def __str__(self):
        return f'Contrato {self.funcionario.nome_completo} - {self.get_tipo_display()}'
    
    @property
    def salario_bruto(self):
        return (
            self.salario_base +
            self.subsidio_alimentacao +
            self.subsidio_transporte +
            self.outros_subsidios
        )
    
    @property
    def em_experiencia(self):
        if self.data_inicio:
            fim_experiencia = self.data_inicio + timedelta(days=self.periodo_experiencia_dias)
            return date.today() <= fim_experiencia
        return False
    
    def save(self, *args, **kwargs):
        if self.ativo:
            # Desativar outros contratos do mesmo funcionário
            Contrato.objects.filter(
                funcionario=self.funcionario,
                ativo=True
            ).exclude(pk=self.pk).update(ativo=False)
        super().save(*args, **kwargs)


class FolhaPagamento(models.Model):
    """Folha de pagamento mensal"""
    STATUS_CHOICES = [
        ('rascunho', 'Rascunho'),
        ('calculada', 'Calculada'),
        ('aprovada', 'Aprovada'),
        ('paga', 'Paga'),
        ('cancelada', 'Cancelada'),
    ]
    
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='folhas_pagamento',
        verbose_name='Escola'
    )
    mes = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        verbose_name='Mês'
    )
    ano = models.PositiveIntegerField(verbose_name='Ano')
    
    # Totais
    total_bruto = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total Bruto'
    )
    total_inss_trabalhador = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total INSS Trabalhador (3%)'
    )
    total_irt = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total IRT'
    )
    total_descontos = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total Descontos'
    )
    total_liquido = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total Líquido'
    )
    total_inss_entidade = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total INSS Entidade (8%)'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='rascunho',
        verbose_name='Status'
    )
    
    data_calculo = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='Data de Cálculo'
    )
    data_aprovacao = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='Data de Aprovação'
    )
    aprovado_por = models.ForeignKey(
        'core.Usuario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='folhas_aprovadas',
        verbose_name='Aprovado por'
    )
    data_pagamento = models.DateField(
        blank=True,
        null=True,
        verbose_name='Data de Pagamento'
    )
    
    observacoes = models.TextField(blank=True, null=True, verbose_name='Observações')
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Folha de Pagamento'
        verbose_name_plural = 'Folhas de Pagamento'
        ordering = ['-ano', '-mes']
        unique_together = ['escola', 'mes', 'ano']
    
    def __str__(self):
        return f'Folha {self.mes:02d}/{self.ano}'
    
    @property
    def referencia(self):
        return f'{self.mes:02d}/{self.ano}'
    
    def calcular_totais(self):
        """Calcular totais da folha"""
        from django.db.models import Sum
        from django.db.models.functions import Coalesce
        
        totais = self.itens.aggregate(
            bruto=Coalesce(Sum('salario_bruto'), Decimal('0')),
            inss_trab=Coalesce(Sum('inss_trabalhador'), Decimal('0')),
            irt=Coalesce(Sum('irt'), Decimal('0')),
            descontos=Coalesce(Sum('total_descontos'), Decimal('0')),
            liquido=Coalesce(Sum('salario_liquido'), Decimal('0')),
            inss_ent=Coalesce(Sum('inss_entidade'), Decimal('0')),
        )
        
        self.total_bruto = totais['bruto']
        self.total_inss_trabalhador = totais['inss_trab']
        self.total_irt = totais['irt']
        self.total_descontos = totais['descontos']
        self.total_liquido = totais['liquido']
        self.total_inss_entidade = totais['inss_ent']
        self.save()


class ItemFolhaPagamento(models.Model):
    """Item da folha de pagamento (por funcionário)"""
    folha = models.ForeignKey(
        FolhaPagamento,
        on_delete=models.CASCADE,
        related_name='itens',
        verbose_name='Folha'
    )
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.PROTECT,
        related_name='itens_folha',
        verbose_name='Funcionário'
    )
    contrato = models.ForeignKey(
        Contrato,
        on_delete=models.PROTECT,
        related_name='itens_folha',
        verbose_name='Contrato'
    )
    
    # Proventos
    salario_base = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='Salário Base'
    )
    subsidio_alimentacao = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Subsídio Alimentação'
    )
    subsidio_transporte = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Subsídio Transporte'
    )
    outros_proventos = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Outros Proventos'
    )
    horas_extras = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Horas Extras'
    )
    bonus = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Bónus'
    )
    
    # Total bruto
    salario_bruto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='Salário Bruto'
    )
    
    # Descontos obrigatórios
    inss_trabalhador = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='INSS Trabalhador (3%)'
    )
    irt = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='IRT'
    )
    
    # Outros descontos
    faltas = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Faltas'
    )
    adiantamentos = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Adiantamentos'
    )
    outros_descontos = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Outros Descontos'
    )
    
    # Totais
    total_descontos = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='Total Descontos'
    )
    salario_liquido = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='Salário Líquido'
    )
    
    # Encargos da entidade
    inss_entidade = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='INSS Entidade (8%)'
    )
    
    # Controle de dias trabalhados
    dias_trabalhados = models.PositiveSmallIntegerField(
        default=30,
        verbose_name='Dias Trabalhados'
    )
    dias_faltas = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Dias de Faltas'
    )
    
    pago = models.BooleanField(default=False, verbose_name='Pago')
    data_pagamento = models.DateField(blank=True, null=True, verbose_name='Data Pagamento')
    
    class Meta:
        verbose_name = 'Item Folha de Pagamento'
        verbose_name_plural = 'Itens Folha de Pagamento'
        unique_together = ['folha', 'funcionario']
    
    def __str__(self):
        return f'{self.funcionario.nome_completo} - {self.folha.referencia}'
    
    def calcular(self):
        """Calcular todos os valores do item"""
        # Salário bruto
        self.salario_bruto = (
            self.salario_base +
            self.subsidio_alimentacao +
            self.subsidio_transporte +
            self.outros_proventos +
            self.horas_extras +
            self.bonus
        )
        
        # INSS Trabalhador (3%)
        taxa_inss_trabalhador = Decimal(str(settings.ANGOLA_CONFIG['INSS_TRABALHADOR']))
        self.inss_trabalhador = self.salario_base * taxa_inss_trabalhador / 100
        
        # INSS Entidade (8%)
        taxa_inss_entidade = Decimal(str(settings.ANGOLA_CONFIG['INSS_ENTIDADE']))
        self.inss_entidade = self.salario_base * taxa_inss_entidade / 100
        
        # IRT - Base de cálculo: Salário bruto - INSS trabalhador
        base_irt = self.salario_bruto - self.inss_trabalhador
        self.irt = TabelaIRT.calcular_irt(
            self.folha.escola,
            self.folha.ano,
            base_irt
        )
        
        # Total de descontos
        self.total_descontos = (
            self.inss_trabalhador +
            self.irt +
            self.faltas +
            self.adiantamentos +
            self.outros_descontos
        )
        
        # Salário líquido
        self.salario_liquido = self.salario_bruto - self.total_descontos
        
        self.save()


class TipoEvento(models.Model):
    """Tipos de eventos de RH (proventos e descontos)"""
    CATEGORIA_CHOICES = [
        ('provento', 'Provento'),
        ('desconto', 'Desconto'),
    ]
    
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='tipos_evento_rh',
        verbose_name='Escola'
    )
    codigo = models.CharField(max_length=10, verbose_name='Código')
    nome = models.CharField(max_length=100, verbose_name='Nome')
    categoria = models.CharField(
        max_length=20,
        choices=CATEGORIA_CHOICES,
        verbose_name='Categoria'
    )
    incide_inss = models.BooleanField(default=True, verbose_name='Incide INSS')
    incide_irt = models.BooleanField(default=True, verbose_name='Incide IRT')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    
    class Meta:
        verbose_name = 'Tipo de Evento'
        verbose_name_plural = 'Tipos de Eventos'
        ordering = ['categoria', 'codigo']
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return f'{self.codigo} - {self.nome}'


class RegistroPonto(models.Model):
    """Registro de ponto dos funcionários"""
    TIPO_CHOICES = [
        ('entrada', 'Entrada'),
        ('saida_almoco', 'Saída Almoço'),
        ('retorno_almoco', 'Retorno Almoço'),
        ('saida', 'Saída'),
    ]
    
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.CASCADE,
        related_name='registros_ponto',
        verbose_name='Funcionário'
    )
    data = models.DateField(verbose_name='Data')
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        verbose_name='Tipo'
    )
    hora = models.TimeField(verbose_name='Hora')
    
    # Controle
    manual = models.BooleanField(
        default=False,
        verbose_name='Registro Manual'
    )
    justificativa = models.TextField(
        blank=True,
        null=True,
        verbose_name='Justificativa'
    )
    registrado_por = models.ForeignKey(
        'core.Usuario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='Registrado por'
    )
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Registro de Ponto'
        verbose_name_plural = 'Registros de Ponto'
        ordering = ['-data', 'funcionario', 'hora']
    
    def __str__(self):
        return f'{self.funcionario.nome_completo} - {self.data} {self.hora}'


class Ferias(models.Model):
    """Controle de férias dos funcionários"""
    STATUS_CHOICES = [
        ('solicitada', 'Solicitada'),
        ('aprovada', 'Aprovada'),
        ('rejeitada', 'Rejeitada'),
        ('em_gozo', 'Em Gozo'),
        ('concluida', 'Concluída'),
        ('cancelada', 'Cancelada'),
    ]
    
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.CASCADE,
        related_name='ferias',
        verbose_name='Funcionário'
    )
    ano_referencia = models.PositiveIntegerField(verbose_name='Ano de Referência')
    data_inicio = models.DateField(verbose_name='Data de Início')
    data_fim = models.DateField(verbose_name='Data de Fim')
    dias = models.PositiveSmallIntegerField(verbose_name='Dias de Férias')
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='solicitada',
        verbose_name='Status'
    )
    
    aprovado_por = models.ForeignKey(
        'core.Usuario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='ferias_aprovadas',
        verbose_name='Aprovado por'
    )
    data_aprovacao = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='Data de Aprovação'
    )
    
    observacoes = models.TextField(blank=True, null=True, verbose_name='Observações')
    
    # Subsídio de férias
    subsidio_ferias = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Subsídio de Férias (Kz)'
    )
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Férias'
        verbose_name_plural = 'Férias'
        ordering = ['-ano_referencia', '-data_inicio']
    
    def __str__(self):
        return f'Férias {self.funcionario.nome_completo} - {self.ano_referencia}'
    
    def clean(self):
        if self.data_inicio and self.data_fim:
            if self.data_inicio >= self.data_fim:
                raise ValidationError('A data de início deve ser anterior à data de fim.')
            
            # Calcular dias automaticamente
            delta = self.data_fim - self.data_inicio
            self.dias = delta.days + 1
    
    @property
    def em_andamento(self):
        today = date.today()
        return self.data_inicio <= today <= self.data_fim


class Falta(models.Model):
    """Registro de faltas"""
    TIPO_CHOICES = [
        ('justificada', 'Justificada'),
        ('injustificada', 'Injustificada'),
        ('abono', 'Abono'),
    ]
    
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.CASCADE,
        related_name='faltas',
        verbose_name='Funcionário'
    )
    data = models.DateField(verbose_name='Data')
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        verbose_name='Tipo'
    )
    motivo = models.TextField(verbose_name='Motivo')
    documento = models.FileField(
        upload_to='rh/faltas/',
        blank=True,
        null=True,
        verbose_name='Documento'
    )
    
    # Desconto
    descontar = models.BooleanField(default=True, verbose_name='Descontar')
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Falta'
        verbose_name_plural = 'Faltas'
        ordering = ['-data']
        unique_together = ['funcionario', 'data']
    
    def __str__(self):
        return f'{self.funcionario.nome_completo} - {self.data}'


class Aviso(models.Model):
    """Avisos e advertências"""
    TIPO_CHOICES = [
        ('verbal', 'Advertência Verbal'),
        ('escrita', 'Advertência Escrita'),
        ('suspensao', 'Suspensão'),
    ]
    
    funcionario = models.ForeignKey(
        Funcionario,
        on_delete=models.CASCADE,
        related_name='avisos',
        verbose_name='Funcionário'
    )
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        verbose_name='Tipo'
    )
    data = models.DateField(verbose_name='Data')
    motivo = models.TextField(verbose_name='Motivo')
    descricao = models.TextField(verbose_name='Descrição')
    
    # Suspensão
    dias_suspensao = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Dias de Suspensão'
    )
    
    documento = models.FileField(
        upload_to='rh/avisos/',
        blank=True,
        null=True,
        verbose_name='Documento'
    )
    
    aplicado_por = models.ForeignKey(
        'core.Usuario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='Aplicado por'
    )
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Aviso'
        verbose_name_plural = 'Avisos'
        ordering = ['-data']
    
    def __str__(self):
        return f'{self.get_tipo_display()} - {self.funcionario.nome_completo}'


class ConfiguracaoRH(models.Model):
    """Configurações de RH da escola"""
    escola = models.OneToOneField(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='config_rh',
        verbose_name='Escola'
    )
    
    # Horários padrão
    hora_entrada = models.TimeField(
        default='08:00',
        verbose_name='Hora de Entrada Padrão'
    )
    hora_saida = models.TimeField(
        default='17:00',
        verbose_name='Hora de Saída Padrão'
    )
    hora_almoco_inicio = models.TimeField(
        default='12:00',
        verbose_name='Hora Início Almoço'
    )
    hora_almoco_fim = models.TimeField(
        default='13:00',
        verbose_name='Hora Fim Almoço'
    )
    
    # Tolerância
    tolerancia_atraso_minutos = models.PositiveSmallIntegerField(
        default=15,
        verbose_name='Tolerância de Atraso (minutos)'
    )
    
    # Férias
    dias_ferias_ano = models.PositiveSmallIntegerField(
        default=22,
        verbose_name='Dias de Férias por Ano'
    )
    
    # Subsídio de férias (% do salário)
    percentual_subsidio_ferias = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('100'),
        verbose_name='Percentual Subsídio Férias (%)'
    )
    
    # Horas extras
    percentual_hora_extra_normal = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('50'),
        verbose_name='Percentual Hora Extra Normal (%)'
    )
    percentual_hora_extra_noturna = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('75'),
        verbose_name='Percentual Hora Extra Noturna (%)'
    )
    percentual_hora_extra_feriado = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('100'),
        verbose_name='Percentual Hora Extra Feriado (%)'
    )
    
    class Meta:
        verbose_name = 'Configuração de RH'
        verbose_name_plural = 'Configurações de RH'
    
    def __str__(self):
        return f'Configuração RH - {self.escola.nome}'
