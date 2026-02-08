"""
Modelos do módulo pedagógico.
Inclui: Alunos, Turmas, Disciplinas, Matrículas, Notas, etc.
Sistema de avaliação adaptado para Angola (0-20).
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from apps.core.models import BaseModel, Escola, AnoLetivo, Trimestre, Usuario
import uuid


class NivelEnsino(BaseModel):
    """Níveis de ensino no sistema educativo angolano."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='niveis_ensino')
    codigo = models.CharField('Código', max_length=20)
    nome = models.CharField('Nome', max_length=100)
    descricao = models.TextField('Descrição', blank=True)
    ordem = models.PositiveSmallIntegerField('Ordem', default=0)
    
    class Meta:
        verbose_name = 'Nível de Ensino'
        verbose_name_plural = 'Níveis de Ensino'
        ordering = ['ordem', 'nome']
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return self.nome


class Classe(BaseModel):
    """Classes (séries) dentro de cada nível."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='classes')
    nivel = models.ForeignKey(NivelEnsino, on_delete=models.CASCADE, related_name='classes')
    nome = models.CharField('Nome', max_length=50)  # Ex: 1ª Classe, 7ª Classe
    numero = models.PositiveSmallIntegerField('Número da Classe')
    
    class Meta:
        verbose_name = 'Classe'
        verbose_name_plural = 'Classes'
        ordering = ['nivel', 'numero']
        unique_together = ['escola', 'nome']
    
    def __str__(self):
        return f"{self.nome} ({self.nivel.nome})"


class Disciplina(BaseModel):
    """Disciplinas/Matérias."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='disciplinas')
    codigo = models.CharField('Código', max_length=20)
    nome = models.CharField('Nome', max_length=100)
    abreviatura = models.CharField('Abreviatura', max_length=10)
    carga_horaria_semanal = models.PositiveSmallIntegerField(
        'Carga Horária Semanal', default=4,
        help_text='Número de tempos por semana'
    )
    
    class Meta:
        verbose_name = 'Disciplina'
        verbose_name_plural = 'Disciplinas'
        ordering = ['nome']
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return f"{self.nome} ({self.codigo})"


class CurriculoClasse(BaseModel):
    """Currículo: disciplinas por classe."""
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='curriculo')
    disciplina = models.ForeignKey(Disciplina, on_delete=models.CASCADE)
    obrigatoria = models.BooleanField('Obrigatória', default=True)
    peso = models.DecimalField('Peso', max_digits=3, decimal_places=2, default=1.00,
                               help_text='Peso no cálculo da média')
    
    class Meta:
        verbose_name = 'Currículo da Classe'
        verbose_name_plural = 'Currículos das Classes'
        unique_together = ['classe', 'disciplina']
    
    def __str__(self):
        return f"{self.disciplina.nome} - {self.classe.nome}"


class Turno(BaseModel):
    """Turnos de funcionamento."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='turnos')
    nome = models.CharField('Nome', max_length=50)  # Manhã, Tarde, Noite
    hora_inicio = models.TimeField('Hora de Início')
    hora_fim = models.TimeField('Hora de Término')
    
    class Meta:
        verbose_name = 'Turno'
        verbose_name_plural = 'Turnos'
        ordering = ['hora_inicio']
    
    def __str__(self):
        return f"{self.nome} ({self.hora_inicio} - {self.hora_fim})"


class Sala(BaseModel):
    """Salas de aula."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='salas')
    codigo = models.CharField('Código', max_length=20)
    nome = models.CharField('Nome', max_length=50)
    capacidade = models.PositiveSmallIntegerField('Capacidade', default=40)
    bloco = models.CharField('Bloco/Edifício', max_length=50, blank=True)
    
    class Meta:
        verbose_name = 'Sala de Aula'
        verbose_name_plural = 'Salas de Aula'
        ordering = ['bloco', 'nome']
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return f"{self.nome} ({self.codigo})"


class Turma(BaseModel):
    """Turmas por ano letivo."""
    ano_letivo = models.ForeignKey(AnoLetivo, on_delete=models.CASCADE, related_name='turmas')
    classe = models.ForeignKey(Classe, on_delete=models.PROTECT, related_name='turmas')
    nome = models.CharField('Nome da Turma', max_length=20)  # Ex: A, B, C ou 7A, 7B
    turno = models.ForeignKey(Turno, on_delete=models.PROTECT, related_name='turmas')
    sala = models.ForeignKey(Sala, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='turmas')
    capacidade_maxima = models.PositiveSmallIntegerField('Capacidade Máxima', default=45)
    diretor_turma = models.ForeignKey(
        'rh.Funcionario', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='turmas_diretor'
    )
    
    class Meta:
        verbose_name = 'Turma'
        verbose_name_plural = 'Turmas'
        ordering = ['ano_letivo', 'classe', 'nome']
        unique_together = ['ano_letivo', 'classe', 'nome']
    
    def __str__(self):
        return f"{self.classe.nome} {self.nome} - {self.turno.nome}"
    
    @property
    def escola(self):
        return self.ano_letivo.escola
    
    @property
    def vagas_disponiveis(self):
        matriculas_ativas = self.matriculas.filter(ativa=True).count()
        return self.capacidade_maxima - matriculas_ativas


class Aluno(BaseModel):
    """Modelo de Aluno."""
    GENERO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]
    
    TIPO_DOC_CHOICES = [
        ('BI', 'Bilhete de Identidade'),
        ('CEDULA', 'Cédula'),
        ('PASSAPORTE', 'Passaporte'),
    ]
    
    # Usuário associado (para acesso ao sistema)
    usuario = models.OneToOneField(Usuario, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='aluno_perfil')
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='alunos')
    
    # Número de matrícula
    numero_matricula = models.CharField('Nº de Matrícula', max_length=20)
    
    # Dados pessoais
    nome_completo = models.CharField('Nome Completo', max_length=200)
    genero = models.CharField('Género', max_length=1, choices=GENERO_CHOICES)
    data_nascimento = models.DateField('Data de Nascimento')
    naturalidade = models.CharField('Naturalidade', max_length=100, blank=True)
    nacionalidade = models.CharField('Nacionalidade', max_length=50, default='Angolana')
    
    # Documentação
    tipo_documento = models.CharField('Tipo de Documento', max_length=20, 
                                      choices=TIPO_DOC_CHOICES, default='CEDULA')
    numero_documento = models.CharField('Número do Documento', max_length=30, blank=True)
    
    # Filiação
    nome_pai = models.CharField('Nome do Pai', max_length=200, blank=True)
    nome_mae = models.CharField('Nome da Mãe', max_length=200)
    
    # Encarregado de educação
    encarregado_nome = models.CharField('Nome do Encarregado', max_length=200)
    encarregado_parentesco = models.CharField('Parentesco', max_length=50)
    encarregado_telefone = models.CharField('Telefone do Encarregado', max_length=15)
    encarregado_email = models.EmailField('Email do Encarregado', blank=True)
    encarregado_profissao = models.CharField('Profissão do Encarregado', max_length=100, blank=True)
    
    # Endereço
    endereco = models.TextField('Endereço')
    bairro = models.CharField('Bairro', max_length=100, blank=True)
    municipio = models.CharField('Município', max_length=100, blank=True)
    provincia = models.CharField('Província', max_length=100, blank=True)
    
    # Informações médicas
    tipo_sanguineo = models.CharField('Tipo Sanguíneo', max_length=5, blank=True)
    alergias = models.TextField('Alergias', blank=True)
    condicoes_medicas = models.TextField('Condições Médicas', blank=True)
    
    # Foto
    foto = models.ImageField('Foto', upload_to='alunos/fotos/', blank=True, null=True)
    
    # Observações
    observacoes = models.TextField('Observações', blank=True)
    
    class Meta:
        verbose_name = 'Aluno'
        verbose_name_plural = 'Alunos'
        ordering = ['nome_completo']
        unique_together = ['escola', 'numero_matricula']
    
    def __str__(self):
        return f"{self.nome_matricula} - {self.nome_completo}"
    
    @property
    def nome_matricula(self):
        return self.numero_matricula
    
    @property
    def idade(self):
        from datetime import date
        today = date.today()
        return today.year - self.data_nascimento.year - (
            (today.month, today.day) < (self.data_nascimento.month, self.data_nascimento.day)
        )


class Matricula(BaseModel):
    """Matrícula do aluno em uma turma."""
    SITUACAO_CHOICES = [
        ('REGULAR', 'Regular'),
        ('TRANSFERIDO', 'Transferido'),
        ('DESISTENTE', 'Desistente'),
        ('APROVADO', 'Aprovado'),
        ('REPROVADO', 'Reprovado'),
    ]
    
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='matriculas')
    turma = models.ForeignKey(Turma, on_delete=models.CASCADE, related_name='matriculas')
    numero_ordem = models.PositiveSmallIntegerField('Número de Ordem', null=True, blank=True,
                                                     help_text='Número na pauta')
    data_matricula = models.DateField('Data da Matrícula', auto_now_add=True)
    situacao = models.CharField('Situação', max_length=20, choices=SITUACAO_CHOICES, 
                               default='REGULAR')
    ativa = models.BooleanField('Matrícula Ativa', default=True)
    
    # Informações de transferência
    escola_anterior = models.CharField('Escola Anterior', max_length=200, blank=True)
    data_transferencia = models.DateField('Data de Transferência', null=True, blank=True)
    motivo_transferencia = models.TextField('Motivo da Transferência', blank=True)
    
    class Meta:
        verbose_name = 'Matrícula'
        verbose_name_plural = 'Matrículas'
        ordering = ['turma', 'numero_ordem', 'aluno__nome_completo']
        unique_together = ['aluno', 'turma']
    
    def __str__(self):
        return f"{self.aluno.nome_completo} - {self.turma}"
    
    def save(self, *args, **kwargs):
        # Atribuir número de ordem automaticamente
        if not self.numero_ordem:
            ultima = Matricula.objects.filter(turma=self.turma).order_by('-numero_ordem').first()
            self.numero_ordem = (ultima.numero_ordem + 1) if ultima and ultima.numero_ordem else 1
        super().save(*args, **kwargs)


class TurmaDisciplina(BaseModel):
    """Associação turma-disciplina-professor."""
    turma = models.ForeignKey(Turma, on_delete=models.CASCADE, related_name='turma_disciplinas')
    disciplina = models.ForeignKey(Disciplina, on_delete=models.CASCADE)
    professor = models.ForeignKey(
        'rh.Funcionario', on_delete=models.SET_NULL, null=True,
        related_name='turma_disciplinas'
    )
    
    class Meta:
        verbose_name = 'Disciplina da Turma'
        verbose_name_plural = 'Disciplinas das Turmas'
        unique_together = ['turma', 'disciplina']
    
    def __str__(self):
        return f"{self.disciplina.nome} - {self.turma}"


class TipoAvaliacao(BaseModel):
    """Tipos de avaliação (MAC, Prova, etc.)."""
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='tipos_avaliacao')
    codigo = models.CharField('Código', max_length=10)
    nome = models.CharField('Nome', max_length=50)
    peso = models.DecimalField('Peso (%)', max_digits=5, decimal_places=2)
    quantidade_por_trimestre = models.PositiveSmallIntegerField(
        'Quantidade por Trimestre', default=1
    )
    
    class Meta:
        verbose_name = 'Tipo de Avaliação'
        verbose_name_plural = 'Tipos de Avaliação'
        unique_together = ['escola', 'codigo']
    
    def __str__(self):
        return f"{self.nome} ({self.peso}%)"


class Avaliacao(BaseModel):
    """Avaliações realizadas."""
    turma_disciplina = models.ForeignKey(TurmaDisciplina, on_delete=models.CASCADE,
                                          related_name='avaliacoes')
    trimestre = models.ForeignKey(Trimestre, on_delete=models.CASCADE, related_name='avaliacoes')
    tipo = models.ForeignKey(TipoAvaliacao, on_delete=models.PROTECT)
    numero = models.PositiveSmallIntegerField('Número', default=1,
                                               help_text='Número da avaliação (1ª MAC, 2ª MAC, etc.)')
    data = models.DateField('Data')
    descricao = models.CharField('Descrição', max_length=200, blank=True)
    publicada = models.BooleanField('Publicada', default=False)
    
    class Meta:
        verbose_name = 'Avaliação'
        verbose_name_plural = 'Avaliações'
        ordering = ['trimestre', 'data']
    
    def __str__(self):
        return f"{self.tipo.nome} {self.numero} - {self.turma_disciplina.disciplina.nome}"


class Nota(BaseModel):
    """Notas dos alunos nas avaliações."""
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, related_name='notas')
    avaliacao = models.ForeignKey(Avaliacao, on_delete=models.CASCADE, related_name='notas')
    valor = models.DecimalField(
        'Nota',
        max_digits=4, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)]
    )
    observacao = models.CharField('Observação', max_length=200, blank=True)
    faltou = models.BooleanField('Faltou', default=False)
    
    class Meta:
        verbose_name = 'Nota'
        verbose_name_plural = 'Notas'
        unique_together = ['matricula', 'avaliacao']
    
    def __str__(self):
        return f"{self.matricula.aluno.nome_completo} - {self.avaliacao}: {self.valor}"


class MediaTrimestral(BaseModel):
    """Médias trimestrais por disciplina."""
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, 
                                   related_name='medias_trimestrais')
    turma_disciplina = models.ForeignKey(TurmaDisciplina, on_delete=models.CASCADE)
    trimestre = models.ForeignKey(Trimestre, on_delete=models.CASCADE)
    
    # Médias
    media_mac = models.DecimalField('Média MAC', max_digits=4, decimal_places=2, null=True)
    nota_prova = models.DecimalField('Nota da Prova', max_digits=4, decimal_places=2, null=True)
    media_trimestral = models.DecimalField('Média Trimestral', max_digits=4, decimal_places=2, 
                                            null=True)
    
    # Total de faltas no trimestre
    faltas = models.PositiveSmallIntegerField('Faltas', default=0)
    
    class Meta:
        verbose_name = 'Média Trimestral'
        verbose_name_plural = 'Médias Trimestrais'
        unique_together = ['matricula', 'turma_disciplina', 'trimestre']
    
    def __str__(self):
        return f"{self.matricula.aluno.nome_completo} - {self.turma_disciplina.disciplina.nome} - T{self.trimestre.numero}"
    
    def calcular_media(self):
        """Calcula a média trimestral: (MAC * 40%) + (Prova * 60%)"""
        if self.media_mac is not None and self.nota_prova is not None:
            self.media_trimestral = (self.media_mac * 0.4) + (self.nota_prova * 0.6)
            return self.media_trimestral
        return None


class MediaFinal(BaseModel):
    """Médias finais anuais por disciplina."""
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, 
                                   related_name='medias_finais')
    turma_disciplina = models.ForeignKey(TurmaDisciplina, on_delete=models.CASCADE)
    
    # Médias dos trimestres
    media_t1 = models.DecimalField('Média 1º Trimestre', max_digits=4, decimal_places=2, null=True)
    media_t2 = models.DecimalField('Média 2º Trimestre', max_digits=4, decimal_places=2, null=True)
    media_t3 = models.DecimalField('Média 3º Trimestre', max_digits=4, decimal_places=2, null=True)
    
    # Média final
    media_final = models.DecimalField('Média Final', max_digits=4, decimal_places=2, null=True)
    
    # Situação
    aprovado = models.BooleanField('Aprovado', null=True)
    
    # Total de faltas no ano
    total_faltas = models.PositiveSmallIntegerField('Total de Faltas', default=0)
    
    class Meta:
        verbose_name = 'Média Final'
        verbose_name_plural = 'Médias Finais'
        unique_together = ['matricula', 'turma_disciplina']
    
    def __str__(self):
        return f"{self.matricula.aluno.nome_completo} - {self.turma_disciplina.disciplina.nome}"
    
    def calcular_media_final(self):
        """Calcula a média final: (T1 + T2 + T3) / 3"""
        medias = [m for m in [self.media_t1, self.media_t2, self.media_t3] if m is not None]
        if len(medias) == 3:
            self.media_final = sum(medias) / 3
            self.aprovado = self.media_final >= 10  # Nota mínima de aprovação em Angola
            return self.media_final
        return None


class Presenca(BaseModel):
    """Registro de presenças/faltas dos alunos."""
    TIPO_CHOICES = [
        ('P', 'Presente'),
        ('F', 'Falta'),
        ('FJ', 'Falta Justificada'),
    ]
    
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, related_name='presencas')
    turma_disciplina = models.ForeignKey(TurmaDisciplina, on_delete=models.CASCADE)
    data = models.DateField('Data')
    tipo = models.CharField('Tipo', max_length=2, choices=TIPO_CHOICES, default='P')
    observacao = models.CharField('Observação', max_length=200, blank=True)
    
    class Meta:
        verbose_name = 'Presença'
        verbose_name_plural = 'Presenças'
        ordering = ['-data']
        unique_together = ['matricula', 'turma_disciplina', 'data']
    
    def __str__(self):
        return f"{self.matricula.aluno.nome_completo} - {self.data} - {self.get_tipo_display()}"


class OcorrenciaDisciplinar(BaseModel):
    """Ocorrências disciplinares."""
    GRAVIDADE_CHOICES = [
        ('LEVE', 'Leve'),
        ('MEDIA', 'Média'),
        ('GRAVE', 'Grave'),
        ('GRAVISSIMA', 'Gravíssima'),
    ]
    
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, 
                                   related_name='ocorrencias')
    data = models.DateField('Data')
    descricao = models.TextField('Descrição')
    gravidade = models.CharField('Gravidade', max_length=20, choices=GRAVIDADE_CHOICES)
    medida_aplicada = models.TextField('Medida Aplicada', blank=True)
    registrado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True)
    encarregado_notificado = models.BooleanField('Encarregado Notificado', default=False)
    
    class Meta:
        verbose_name = 'Ocorrência Disciplinar'
        verbose_name_plural = 'Ocorrências Disciplinares'
        ordering = ['-data']
    
    def __str__(self):
        return f"{self.matricula.aluno.nome_completo} - {self.data} - {self.get_gravidade_display()}"
