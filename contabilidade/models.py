# -*- coding: utf-8 -*-
"""
Models do Módulo de Contabilidade
Sistema de Gestão Escolar - Angola

Baseado no Plano Geral de Contabilidade de Angola (PGCA)
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal
from datetime import date


class ClasseConta(models.Model):
    """
    Classes de Contas conforme PGCA Angola
    1 - Meios Fixos e Investimentos
    2 - Existências
    3 - Terceiros
    4 - Meios Monetários
    5 - Capital e Reservas
    6 - Proveitos e Ganhos por Natureza
    7 - Custos e Perdas por Natureza
    8 - Resultados
    """
    codigo = models.CharField(max_length=1, unique=True, verbose_name='Código')
    nome = models.CharField(max_length=100, verbose_name='Nome')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')
    
    class Meta:
        verbose_name = 'Classe de Conta'
        verbose_name_plural = 'Classes de Contas'
        ordering = ['codigo']
    
    def __str__(self):
        return f'{self.codigo} - {self.nome}'


class GrupoConta(models.Model):
    """Grupos de contas (2 dígitos)"""
    classe = models.ForeignKey(
        ClasseConta,
        on_delete=models.PROTECT,
        related_name='grupos',
        verbose_name='Classe'
    )
    codigo = models.CharField(max_length=2, verbose_name='Código')
    nome = models.CharField(max_length=100, verbose_name='Nome')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')
    
    class Meta:
        verbose_name = 'Grupo de Conta'
        verbose_name_plural = 'Grupos de Contas'
        ordering = ['codigo']
        unique_together = ['classe', 'codigo']
    
    def __str__(self):
        return f'{self.codigo} - {self.nome}'


class PlanoConta(models.Model):
    """
    Plano de Contas da Escola
    Estrutura: X.X.X.XX.XXX (Classe.Grupo.Subgrupo.Conta.Subconta)
    """
    NATUREZA_CHOICES = [
        ('D', 'Devedora'),
        ('C', 'Credora'),
    ]
    
    TIPO_CHOICES = [
        ('S', 'Sintética'),
        ('A', 'Analítica'),
    ]
    
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='plano_contas',
        verbose_name='Escola'
    )
    codigo = models.CharField(max_length=20, verbose_name='Código')
    nome = models.CharField(max_length=200, verbose_name='Nome')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')
    
    conta_pai = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='subcontas',
        blank=True,
        null=True,
        verbose_name='Conta Pai'
    )
    
    natureza = models.CharField(
        max_length=1,
        choices=NATUREZA_CHOICES,
        default='D',
        verbose_name='Natureza'
    )
    tipo = models.CharField(
        max_length=1,
        choices=TIPO_CHOICES,
        default='A',
        verbose_name='Tipo'
    )
    
    aceita_lancamento = models.BooleanField(default=True, verbose_name='Aceita Lançamento')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    
    # Vinculação com centro de custo
    centro_custo = models.ForeignKey(
        'CentroCusto',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='contas',
        verbose_name='Centro de Custo'
    )
    
    # Classificação fiscal
    codigo_fiscal = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Código Fiscal'
    )
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Plano de Conta'
        verbose_name_plural = 'Plano de Contas'
        ordering = ['codigo']
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return f'{self.codigo} - {self.nome}'
    
    @property
    def nivel(self):
        """Retorna o nível da conta baseado no código"""
        return len(self.codigo.replace('.', ''))
    
    @property
    def saldo(self):
        """Calcula o saldo atual da conta"""
        from django.db.models import Sum, Q
        from django.db.models.functions import Coalesce
        
        lancamentos = LancamentoItem.objects.filter(
            conta=self,
            lancamento__status='confirmado'
        )
        
        debitos = lancamentos.filter(tipo='D').aggregate(
            total=Coalesce(Sum('valor'), Decimal('0'))
        )['total']
        
        creditos = lancamentos.filter(tipo='C').aggregate(
            total=Coalesce(Sum('valor'), Decimal('0'))
        )['total']
        
        if self.natureza == 'D':
            return debitos - creditos
        else:
            return creditos - debitos
    
    def clean(self):
        if self.tipo == 'S' and self.aceita_lancamento:
            raise ValidationError('Contas sintéticas não podem aceitar lançamentos.')


class CentroCusto(models.Model):
    """Centro de Custo para alocação de despesas"""
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='centros_custo',
        verbose_name='Escola'
    )
    codigo = models.CharField(max_length=20, verbose_name='Código')
    nome = models.CharField(max_length=100, verbose_name='Nome')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')
    responsavel = models.ForeignKey(
        'core.Usuario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='Responsável'
    )
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    
    class Meta:
        verbose_name = 'Centro de Custo'
        verbose_name_plural = 'Centros de Custo'
        ordering = ['codigo']
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return f'{self.codigo} - {self.nome}'


class ExercicioFiscal(models.Model):
    """Exercício Fiscal (Ano Contábil)"""
    STATUS_CHOICES = [
        ('aberto', 'Aberto'),
        ('fechado', 'Fechado'),
        ('encerrado', 'Encerrado'),
    ]
    
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='exercicios_fiscais',
        verbose_name='Escola'
    )
    ano = models.PositiveIntegerField(verbose_name='Ano')
    data_inicio = models.DateField(verbose_name='Data Início')
    data_fim = models.DateField(verbose_name='Data Fim')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='aberto',
        verbose_name='Status'
    )
    atual = models.BooleanField(default=False, verbose_name='Exercício Atual')
    
    class Meta:
        verbose_name = 'Exercício Fiscal'
        verbose_name_plural = 'Exercícios Fiscais'
        ordering = ['-ano']
        unique_together = ['escola', 'ano']
    
    def __str__(self):
        return f'{self.ano}'
    
    def save(self, *args, **kwargs):
        if self.atual:
            ExercicioFiscal.objects.filter(
                escola=self.escola,
                atual=True
            ).exclude(pk=self.pk).update(atual=False)
        super().save(*args, **kwargs)


class PeriodoContabil(models.Model):
    """Períodos Contábeis (Meses)"""
    STATUS_CHOICES = [
        ('aberto', 'Aberto'),
        ('fechado', 'Fechado'),
    ]
    
    exercicio = models.ForeignKey(
        ExercicioFiscal,
        on_delete=models.CASCADE,
        related_name='periodos',
        verbose_name='Exercício'
    )
    numero = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        verbose_name='Número do Período'
    )
    nome = models.CharField(max_length=50, verbose_name='Nome')
    data_inicio = models.DateField(verbose_name='Data Início')
    data_fim = models.DateField(verbose_name='Data Fim')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='aberto',
        verbose_name='Status'
    )
    
    class Meta:
        verbose_name = 'Período Contábil'
        verbose_name_plural = 'Períodos Contábeis'
        ordering = ['exercicio', 'numero']
        unique_together = ['exercicio', 'numero']
    
    def __str__(self):
        return f'{self.nome} - {self.exercicio.ano}'


class TipoDocumento(models.Model):
    """Tipos de Documentos Contábeis"""
    codigo = models.CharField(max_length=10, unique=True, verbose_name='Código')
    nome = models.CharField(max_length=100, verbose_name='Nome')
    prefixo_numeracao = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        verbose_name='Prefixo Numeração'
    )
    sequencia_atual = models.PositiveIntegerField(default=0, verbose_name='Sequência Atual')
    
    class Meta:
        verbose_name = 'Tipo de Documento'
        verbose_name_plural = 'Tipos de Documentos'
        ordering = ['codigo']
    
    def __str__(self):
        return f'{self.codigo} - {self.nome}'
    
    def proximo_numero(self):
        """Gera o próximo número do documento"""
        self.sequencia_atual += 1
        self.save()
        prefixo = self.prefixo_numeracao or self.codigo
        return f'{prefixo}{self.sequencia_atual:06d}'


class Lancamento(models.Model):
    """Lançamento Contábil"""
    STATUS_CHOICES = [
        ('rascunho', 'Rascunho'),
        ('confirmado', 'Confirmado'),
        ('cancelado', 'Cancelado'),
    ]
    
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='lancamentos',
        verbose_name='Escola'
    )
    periodo = models.ForeignKey(
        PeriodoContabil,
        on_delete=models.PROTECT,
        related_name='lancamentos',
        verbose_name='Período'
    )
    tipo_documento = models.ForeignKey(
        TipoDocumento,
        on_delete=models.PROTECT,
        verbose_name='Tipo de Documento'
    )
    
    numero = models.CharField(max_length=30, verbose_name='Número')
    data_lancamento = models.DateField(verbose_name='Data do Lançamento')
    data_documento = models.DateField(verbose_name='Data do Documento')
    
    historico = models.TextField(verbose_name='Histórico')
    
    # Valores totais
    total_debito = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total Débito'
    )
    total_credito = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total Crédito'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='rascunho',
        verbose_name='Status'
    )
    
    # Documento anexo
    documento_anexo = models.FileField(
        upload_to='contabilidade/documentos/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='Documento Anexo'
    )
    
    # Referência externa
    referencia_externa = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Referência Externa'
    )
    
    # Auditoria
    criado_por = models.ForeignKey(
        'core.Usuario',
        on_delete=models.SET_NULL,
        null=True,
        related_name='lancamentos_criados',
        verbose_name='Criado por'
    )
    confirmado_por = models.ForeignKey(
        'core.Usuario',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='lancamentos_confirmados',
        verbose_name='Confirmado por'
    )
    data_confirmacao = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='Data Confirmação'
    )
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Lançamento'
        verbose_name_plural = 'Lançamentos'
        ordering = ['-data_lancamento', '-numero']
        unique_together = ['escola', 'numero']
    
    def __str__(self):
        return f'{self.numero} - {self.data_lancamento}'
    
    def calcular_totais(self):
        """Calcula os totais de débito e crédito"""
        from django.db.models import Sum
        from django.db.models.functions import Coalesce
        
        totais = self.itens.aggregate(
            debito=Coalesce(Sum('valor', filter=models.Q(tipo='D')), Decimal('0')),
            credito=Coalesce(Sum('valor', filter=models.Q(tipo='C')), Decimal('0'))
        )
        
        self.total_debito = totais['debito']
        self.total_credito = totais['credito']
        self.save(update_fields=['total_debito', 'total_credito'])
    
    @property
    def balanceado(self):
        """Verifica se o lançamento está balanceado"""
        return self.total_debito == self.total_credito
    
    def clean(self):
        # Verificar se o período está aberto
        if self.periodo and self.periodo.status != 'aberto':
            raise ValidationError('Não é possível lançar em período fechado.')
        
        # Verificar se a data está dentro do período
        if self.data_lancamento:
            if self.data_lancamento < self.periodo.data_inicio or \
               self.data_lancamento > self.periodo.data_fim:
                raise ValidationError(
                    'A data do lançamento deve estar dentro do período contábil.'
                )


class LancamentoItem(models.Model):
    """Itens do Lançamento Contábil (Partidas)"""
    TIPO_CHOICES = [
        ('D', 'Débito'),
        ('C', 'Crédito'),
    ]
    
    lancamento = models.ForeignKey(
        Lancamento,
        on_delete=models.CASCADE,
        related_name='itens',
        verbose_name='Lançamento'
    )
    conta = models.ForeignKey(
        PlanoConta,
        on_delete=models.PROTECT,
        related_name='lancamento_itens',
        verbose_name='Conta'
    )
    tipo = models.CharField(
        max_length=1,
        choices=TIPO_CHOICES,
        verbose_name='Tipo'
    )
    valor = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name='Valor'
    )
    historico = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='Histórico Complementar'
    )
    centro_custo = models.ForeignKey(
        CentroCusto,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='Centro de Custo'
    )
    
    class Meta:
        verbose_name = 'Item do Lançamento'
        verbose_name_plural = 'Itens do Lançamento'
        ordering = ['lancamento', 'tipo', 'id']
    
    def __str__(self):
        return f'{self.get_tipo_display()} - {self.conta.codigo} - {self.valor}'
    
    def clean(self):
        if self.conta and not self.conta.aceita_lancamento:
            raise ValidationError('Esta conta não aceita lançamentos diretos.')
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Atualizar totais do lançamento
        self.lancamento.calcular_totais()


class SaldoConta(models.Model):
    """Saldo da Conta por Período (para otimização)"""
    conta = models.ForeignKey(
        PlanoConta,
        on_delete=models.CASCADE,
        related_name='saldos',
        verbose_name='Conta'
    )
    periodo = models.ForeignKey(
        PeriodoContabil,
        on_delete=models.CASCADE,
        related_name='saldos',
        verbose_name='Período'
    )
    
    saldo_anterior = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Saldo Anterior'
    )
    debitos = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total Débitos'
    )
    creditos = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Total Créditos'
    )
    saldo_final = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0'),
        verbose_name='Saldo Final'
    )
    
    class Meta:
        verbose_name = 'Saldo de Conta'
        verbose_name_plural = 'Saldos de Contas'
        unique_together = ['conta', 'periodo']
    
    def __str__(self):
        return f'{self.conta.codigo} - {self.periodo}'
    
    def calcular_saldo_final(self):
        """Calcula o saldo final baseado na natureza da conta"""
        if self.conta.natureza == 'D':
            self.saldo_final = self.saldo_anterior + self.debitos - self.creditos
        else:
            self.saldo_final = self.saldo_anterior + self.creditos - self.debitos
        self.save()


class LancamentoModelo(models.Model):
    """Modelos de Lançamentos para uso recorrente"""
    escola = models.ForeignKey(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='lancamento_modelos',
        verbose_name='Escola'
    )
    nome = models.CharField(max_length=100, verbose_name='Nome')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')
    tipo_documento = models.ForeignKey(
        TipoDocumento,
        on_delete=models.PROTECT,
        verbose_name='Tipo de Documento'
    )
    historico_padrao = models.TextField(verbose_name='Histórico Padrão')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    
    class Meta:
        verbose_name = 'Modelo de Lançamento'
        verbose_name_plural = 'Modelos de Lançamentos'
        ordering = ['nome']
    
    def __str__(self):
        return self.nome


class LancamentoModeloItem(models.Model):
    """Itens do Modelo de Lançamento"""
    modelo = models.ForeignKey(
        LancamentoModelo,
        on_delete=models.CASCADE,
        related_name='itens',
        verbose_name='Modelo'
    )
    conta = models.ForeignKey(
        PlanoConta,
        on_delete=models.PROTECT,
        verbose_name='Conta'
    )
    tipo = models.CharField(
        max_length=1,
        choices=LancamentoItem.TIPO_CHOICES,
        verbose_name='Tipo'
    )
    percentual = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('100'),
        verbose_name='Percentual'
    )
    historico = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='Histórico Complementar'
    )
    
    class Meta:
        verbose_name = 'Item do Modelo'
        verbose_name_plural = 'Itens do Modelo'
    
    def __str__(self):
        return f'{self.get_tipo_display()} - {self.conta.codigo}'


class ConfiguracaoContabil(models.Model):
    """Configurações contábeis da escola"""
    escola = models.OneToOneField(
        'core.Escola',
        on_delete=models.CASCADE,
        related_name='config_contabil',
        verbose_name='Escola'
    )
    
    # Contas padrão
    conta_caixa = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta Caixa'
    )
    conta_banco = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta Banco'
    )
    conta_propinas = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta Propinas a Receber'
    )
    conta_receita_propinas = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta Receita de Propinas'
    )
    conta_salarios = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta Salários a Pagar'
    )
    conta_despesa_salarios = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta Despesa de Salários'
    )
    conta_inss_pagar = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta INSS a Pagar'
    )
    conta_irt_pagar = models.ForeignKey(
        PlanoConta,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='+',
        verbose_name='Conta IRT a Pagar'
    )
    
    # Configurações
    gerar_lancamento_automatico = models.BooleanField(
        default=True,
        verbose_name='Gerar lançamento automático'
    )
    
    class Meta:
        verbose_name = 'Configuração Contábil'
        verbose_name_plural = 'Configurações Contábeis'
    
    def __str__(self):
        return f'Configuração - {self.escola.nome}'
