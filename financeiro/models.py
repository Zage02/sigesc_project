"""
Modelos do módulo financeiro.
Gestão de propinas, pagamentos, taxas e receitas.
Adaptado para Angola com moeda Kwanza (AOA).
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
from apps.core.models import BaseModel, Escola, AnoLetivo, Usuario
from apps.pedagogico.models import Aluno, Matricula, Classe


class TipoReceita(BaseModel):
    """Tipos de receita (propina, matrícula, exame, etc.)."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='tipos_receita')
    codigo = models.CharField('Código', max_length=20)
    nome = models.CharField('Nome', max_length=100)
    descricao = models.TextField('Descrição', blank=True)
    
    class Meta:
        verbose_name = 'Tipo de Receita'
        verbose_name_plural = 'Tipos de Receita'
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return self.nome


class TabelaPropina(BaseModel):
    """Tabela de valores de propinas por classe e ano letivo."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='tabelas_propina')
    ano_letivo = models.ForeignKey(AnoLetivo, on_delete=models.CASCADE, related_name='tabelas_propina')
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='tabelas_propina')
    
    # Valores em Kwanzas (AOA)
    valor_matricula = models.DecimalField(
        'Valor da Matrícula', max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    valor_propina = models.DecimalField(
        'Valor da Propina Mensal', max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    valor_material = models.DecimalField(
        'Valor do Material Escolar', max_digits=12, decimal_places=2,
        default=0, validators=[MinValueValidator(0)]
    )
    valor_uniforme = models.DecimalField(
        'Valor do Uniforme', max_digits=12, decimal_places=2,
        default=0, validators=[MinValueValidator(0)]
    )
    
    class Meta:
        verbose_name = 'Tabela de Propina'
        verbose_name_plural = 'Tabelas de Propinas'
        unique_together = ['escola', 'ano_letivo', 'classe']
    
    def __str__(self):
        return f"{self.classe.nome} - {self.ano_letivo.ano} - {self.valor_propina} Kz"


class Propina(BaseModel):
    """Propinas mensais dos alunos."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='propinas')
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, related_name='propinas')
    
    # Período
    mes = models.PositiveSmallIntegerField('Mês', choices=[
        (1, 'Janeiro'), (2, 'Fevereiro'), (3, 'Março'), (4, 'Abril'),
        (5, 'Maio'), (6, 'Junho'), (7, 'Julho'), (8, 'Agosto'),
        (9, 'Setembro'), (10, 'Outubro'), (11, 'Novembro'), (12, 'Dezembro'),
    ])
    ano = models.PositiveSmallIntegerField('Ano')
    
    # Valores
    valor = models.DecimalField('Valor', max_digits=12, decimal_places=2)
    desconto = models.DecimalField('Desconto', max_digits=12, decimal_places=2, default=0)
    multa = models.DecimalField('Multa', max_digits=12, decimal_places=2, default=0)
    valor_final = models.DecimalField('Valor Final', max_digits=12, decimal_places=2)
    
    # Datas
    data_vencimento = models.DateField('Data de Vencimento')
    data_pagamento = models.DateField('Data de Pagamento', null=True, blank=True)
    
    # Estado
    pago = models.BooleanField('Pago', default=False)
    observacao = models.TextField('Observação', blank=True)
    
    class Meta:
        verbose_name = 'Propina'
        verbose_name_plural = 'Propinas'
        ordering = ['-ano', '-mes']
        unique_together = ['matricula', 'mes', 'ano']
    
    def __str__(self):
        status = '✓' if self.pago else '✗'
        return f"{self.matricula.aluno.nome_completo} - {self.mes}/{self.ano} {status}"
    
    def save(self, *args, **kwargs):
        # Calcular valor final
        self.valor_final = self.valor - self.desconto + self.multa
        super().save(*args, **kwargs)
    
    @property
    def em_atraso(self):
        if self.pago:
            return False
        return timezone.now().date() > self.data_vencimento
    
    @property
    def dias_atraso(self):
        if not self.em_atraso:
            return 0
        return (timezone.now().date() - self.data_vencimento).days


class TaxaExtra(BaseModel):
    """Taxas extras (exames, segunda chamada, declarações, etc.)."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='taxas_extra')
    codigo = models.CharField('Código', max_length=20)
    nome = models.CharField('Nome', max_length=100)
    descricao = models.TextField('Descrição', blank=True)
    valor = models.DecimalField('Valor', max_digits=12, decimal_places=2)
    
    class Meta:
        verbose_name = 'Taxa Extra'
        verbose_name_plural = 'Taxas Extras'
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return f"{self.nome} - {self.valor} Kz"


class Cobranca(BaseModel):
    """Cobranças individuais (taxas extras, multas, etc.)."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='cobrancas')
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='cobrancas')
    tipo_receita = models.ForeignKey(TipoReceita, on_delete=models.PROTECT)
    taxa = models.ForeignKey(TaxaExtra, on_delete=models.SET_NULL, null=True, blank=True)
    
    descricao = models.CharField('Descrição', max_length=200)
    valor = models.DecimalField('Valor', max_digits=12, decimal_places=2)
    data_vencimento = models.DateField('Data de Vencimento')
    
    pago = models.BooleanField('Pago', default=False)
    data_pagamento = models.DateField('Data de Pagamento', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Cobrança'
        verbose_name_plural = 'Cobranças'
        ordering = ['-data_vencimento']
    
    def __str__(self):
        return f"{self.aluno.nome_completo} - {self.descricao}"


class FormaPagamento(BaseModel):
    """Formas de pagamento aceitas."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='formas_pagamento')
    codigo = models.CharField('Código', max_length=20)
    nome = models.CharField('Nome', max_length=100)
    requer_comprovativo = models.BooleanField('Requer Comprovativo', default=False)
    taxa_transacao = models.DecimalField('Taxa de Transação (%)', max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = 'Forma de Pagamento'
        verbose_name_plural = 'Formas de Pagamento'
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return self.nome


class Pagamento(BaseModel):
    """Registro de pagamentos recebidos."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='pagamentos')
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='pagamentos')
    
    # Referência
    numero_recibo = models.CharField('Nº do Recibo', max_length=50, unique=True)
    
    # Valores
    valor_pago = models.DecimalField('Valor Pago', max_digits=12, decimal_places=2)
    troco = models.DecimalField('Troco', max_digits=12, decimal_places=2, default=0)
    
    # Forma de pagamento
    forma_pagamento = models.ForeignKey(FormaPagamento, on_delete=models.PROTECT)
    referencia_pagamento = models.CharField('Referência', max_length=100, blank=True,
                                            help_text='Nº de transferência, ATM, etc.')
    
    # Comprovativo
    comprovativo = models.FileField('Comprovativo', upload_to='pagamentos/comprovativos/',
                                    blank=True, null=True)
    
    # Data e hora
    data_pagamento = models.DateField('Data do Pagamento')
    hora_pagamento = models.TimeField('Hora do Pagamento', auto_now_add=True)
    
    # Quem recebeu
    recebido_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True,
                                     related_name='pagamentos_recebidos')
    
    # Confirmação
    confirmado = models.BooleanField('Confirmado', default=True)
    data_confirmacao = models.DateTimeField('Data de Confirmação', null=True, blank=True)
    confirmado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='pagamentos_confirmados')
    
    # Cancelamento
    cancelado = models.BooleanField('Cancelado', default=False)
    motivo_cancelamento = models.TextField('Motivo do Cancelamento', blank=True)
    data_cancelamento = models.DateTimeField('Data de Cancelamento', null=True, blank=True)
    
    observacao = models.TextField('Observação', blank=True)
    
    class Meta:
        verbose_name = 'Pagamento'
        verbose_name_plural = 'Pagamentos'
        ordering = ['-data_pagamento', '-hora_pagamento']
    
    def __str__(self):
        return f"Recibo {self.numero_recibo} - {self.valor_pago} Kz"
    
    def save(self, *args, **kwargs):
        if not self.numero_recibo:
            # Gerar número de recibo automaticamente
            ultimo = Pagamento.objects.filter(escola=self.escola).order_by('-criado_em').first()
            if ultimo and ultimo.numero_recibo:
                try:
                    num = int(ultimo.numero_recibo.split('-')[-1]) + 1
                except:
                    num = 1
            else:
                num = 1
            ano = timezone.now().year
            self.numero_recibo = f"{self.escola.id.hex[:4].upper()}-{ano}-{num:06d}"
        super().save(*args, **kwargs)


class PagamentoPropina(BaseModel):
    """Associação entre pagamento e propinas pagas."""
    pagamento = models.ForeignKey(Pagamento, on_delete=models.CASCADE, related_name='propinas_pagas')
    propina = models.ForeignKey(Propina, on_delete=models.CASCADE, related_name='pagamentos')
    valor = models.DecimalField('Valor', max_digits=12, decimal_places=2)
    
    class Meta:
        verbose_name = 'Propina Paga'
        verbose_name_plural = 'Propinas Pagas'
        unique_together = ['pagamento', 'propina']
    
    def __str__(self):
        return f"{self.propina} - {self.valor} Kz"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Atualizar status da propina
        total_pago = self.propina.pagamentos.aggregate(
            total=models.Sum('valor')
        )['total'] or 0
        
        if total_pago >= self.propina.valor_final:
            self.propina.pago = True
            self.propina.data_pagamento = self.pagamento.data_pagamento
            self.propina.save()


class PagamentoCobranca(BaseModel):
    """Associação entre pagamento e cobranças pagas."""
    pagamento = models.ForeignKey(Pagamento, on_delete=models.CASCADE, related_name='cobrancas_pagas')
    cobranca = models.ForeignKey(Cobranca, on_delete=models.CASCADE, related_name='pagamentos')
    valor = models.DecimalField('Valor', max_digits=12, decimal_places=2)
    
    class Meta:
        verbose_name = 'Cobrança Paga'
        verbose_name_plural = 'Cobranças Pagas'
        unique_together = ['pagamento', 'cobranca']
    
    def __str__(self):
        return f"{self.cobranca} - {self.valor} Kz"


class DescontoAluno(BaseModel):
    """Descontos especiais para alunos (bolsas, irmãos, etc.)."""
    TIPO_CHOICES = [
        ('PERCENTUAL', 'Percentual'),
        ('VALOR', 'Valor Fixo'),
    ]
    
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='descontos')
    nome = models.CharField('Nome do Desconto', max_length=100)
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    valor = models.DecimalField('Valor/Percentual', max_digits=12, decimal_places=2)
    data_inicio = models.DateField('Data de Início')
    data_fim = models.DateField('Data de Término', null=True, blank=True)
    motivo = models.TextField('Motivo', blank=True)
    
    class Meta:
        verbose_name = 'Desconto do Aluno'
        verbose_name_plural = 'Descontos dos Alunos'
    
    def __str__(self):
        return f"{self.aluno.nome_completo} - {self.nome}"
    
    @property
    def vigente(self):
        hoje = timezone.now().date()
        if self.data_fim:
            return self.data_inicio <= hoje <= self.data_fim
        return self.data_inicio <= hoje


class ContaReceber(BaseModel):
    """Contas a receber (para controle financeiro)."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='contas_receber')
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='contas_receber')
    tipo_receita = models.ForeignKey(TipoReceita, on_delete=models.PROTECT)
    
    descricao = models.CharField('Descrição', max_length=200)
    valor = models.DecimalField('Valor', max_digits=12, decimal_places=2)
    valor_recebido = models.DecimalField('Valor Recebido', max_digits=12, decimal_places=2, default=0)
    
    data_emissao = models.DateField('Data de Emissão', auto_now_add=True)
    data_vencimento = models.DateField('Data de Vencimento')
    
    # Referência à propina ou cobrança
    propina = models.ForeignKey(Propina, on_delete=models.SET_NULL, null=True, blank=True)
    cobranca = models.ForeignKey(Cobranca, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Status
    quitada = models.BooleanField('Quitada', default=False)
    data_quitacao = models.DateField('Data de Quitação', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Conta a Receber'
        verbose_name_plural = 'Contas a Receber'
        ordering = ['data_vencimento']
    
    def __str__(self):
        return f"{self.aluno.nome_completo} - {self.descricao}"
    
    @property
    def saldo(self):
        return self.valor - self.valor_recebido
    
    @property
    def em_atraso(self):
        if self.quitada:
            return False
        return timezone.now().date() > self.data_vencimento


class CaixaDiario(BaseModel):
    """Controle de caixa diário."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='caixas')
    data = models.DateField('Data', unique=True)
    
    # Saldos
    saldo_inicial = models.DecimalField('Saldo Inicial', max_digits=14, decimal_places=2, default=0)
    total_entradas = models.DecimalField('Total de Entradas', max_digits=14, decimal_places=2, default=0)
    total_saidas = models.DecimalField('Total de Saídas', max_digits=14, decimal_places=2, default=0)
    saldo_final = models.DecimalField('Saldo Final', max_digits=14, decimal_places=2, default=0)
    
    # Controle
    aberto = models.BooleanField('Aberto', default=True)
    aberto_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True,
                                   related_name='caixas_abertos')
    fechado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='caixas_fechados')
    data_fechamento = models.DateTimeField('Data/Hora de Fechamento', null=True, blank=True)
    
    observacao = models.TextField('Observação', blank=True)
    
    class Meta:
        verbose_name = 'Caixa Diário'
        verbose_name_plural = 'Caixas Diários'
        ordering = ['-data']
    
    def __str__(self):
        status = 'Aberto' if self.aberto else 'Fechado'
        return f"Caixa {self.data} - {status}"
    
    def calcular_saldos(self):
        """Calcular totais do caixa."""
        pagamentos = Pagamento.objects.filter(
            escola=self.escola,
            data_pagamento=self.data,
            confirmado=True,
            cancelado=False
        )
        self.total_entradas = pagamentos.aggregate(
            total=models.Sum('valor_pago')
        )['total'] or Decimal('0')
        
        self.saldo_final = self.saldo_inicial + self.total_entradas - self.total_saidas
        self.save()
