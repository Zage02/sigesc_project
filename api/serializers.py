# -*- coding: utf-8 -*-
"""
Serializers da API REST
Sistema de Gestão Escolar - Angola
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model

# Core
from apps.core.models import (
    Provincia, Municipio, Escola, AnoLetivo, Trimestre,
    ConfiguracaoSistema, LogAtividade
)

# Pedagógico
from apps.pedagogico.models import (
    NivelEnsino, Classe, Disciplina, CurriculoClasse, Turno, Sala,
    Turma, Aluno, Matricula, TurmaDisciplina, TipoAvaliacao,
    Avaliacao, Nota, MediaTrimestral, MediaFinal, Presenca,
    OcorrenciaDisciplinar
)

# Financeiro
from apps.financeiro.models import (
    TipoReceita, TabelaPropina, Propina, TaxaExtra, Cobranca,
    FormaPagamento, Pagamento, PagamentoPropina, DescontoAluno,
    ContaReceber, CaixaDiario
)

# Contabilidade
from apps.contabilidade.models import (
    ClasseConta, GrupoConta, PlanoConta, CentroCusto, ExercicioFiscal,
    PeriodoContabil, TipoDocumento, Lancamento, LancamentoItem,
    SaldoConta, ConfiguracaoContabil
)

# RH
from apps.rh.models import (
    Departamento, Cargo, TabelaIRT, Funcionario, Contrato,
    FolhaPagamento, ItemFolhaPagamento, TipoEvento, RegistroPonto,
    Ferias, Falta, Aviso, ConfiguracaoRH
)

User = get_user_model()


# ============== Core Serializers ==============

class ProvinciaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Provincia
        fields = ['id', 'nome', 'codigo']


class MunicipioSerializer(serializers.ModelSerializer):
    provincia_nome = serializers.CharField(source='provincia.nome', read_only=True)
    
    class Meta:
        model = Municipio
        fields = ['id', 'nome', 'codigo', 'provincia', 'provincia_nome']


class UsuarioSerializer(serializers.ModelSerializer):
    nome_completo = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'nome_completo', 'tipo', 'telefone', 'is_active']
        read_only_fields = ['id']
        extra_kwargs = {
            'password': {'write_only': True}
        }


class UsuarioCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name',
                  'tipo', 'telefone', 'password', 'password_confirm']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'As senhas não coincidem.'
            })
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class EscolaSerializer(serializers.ModelSerializer):
    provincia_nome = serializers.CharField(source='provincia.nome', read_only=True)
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    total_alunos = serializers.IntegerField(read_only=True)
    total_funcionarios = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Escola
        fields = ['id', 'nome', 'nif', 'tipo', 'endereco', 'telefone',
                  'email', 'website', 'logo', 'provincia', 'provincia_nome',
                  'municipio', 'municipio_nome', 'plano', 'ativa',
                  'total_alunos', 'total_funcionarios', 'data_criacao']
        read_only_fields = ['id', 'data_criacao']


class AnoLetivoSerializer(serializers.ModelSerializer):
    trimestres = serializers.SerializerMethodField()
    
    class Meta:
        model = AnoLetivo
        fields = ['id', 'ano', 'descricao', 'data_inicio', 'data_fim',
                  'ativo', 'trimestres']
    
    def get_trimestres(self, obj):
        return TrimestreSerializer(obj.trimestres.all(), many=True).data


class TrimestreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trimestre
        fields = ['id', 'ano_letivo', 'numero', 'data_inicio', 'data_fim', 'ativo']


class ConfiguracaoSistemaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracaoSistema
        fields = ['id', 'chave', 'valor', 'descricao', 'tipo']


class LogAtividadeSerializer(serializers.ModelSerializer):
    usuario_nome = serializers.CharField(source='usuario.get_full_name', read_only=True)
    
    class Meta:
        model = LogAtividade
        fields = ['id', 'usuario', 'usuario_nome', 'acao', 'modelo',
                  'objeto_id', 'descricao', 'ip', 'data_hora']
        read_only_fields = ['id', 'data_hora']


# ============== Pedagógico Serializers ==============

class NivelEnsinoSerializer(serializers.ModelSerializer):
    class Meta:
        model = NivelEnsino
        fields = ['id', 'nome', 'descricao', 'ordem', 'ativo']


class ClasseSerializer(serializers.ModelSerializer):
    nivel_nome = serializers.CharField(source='nivel.nome', read_only=True)
    
    class Meta:
        model = Classe
        fields = ['id', 'nome', 'numero', 'nivel', 'nivel_nome', 'ordem', 'ativo']


class DisciplinaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disciplina
        fields = ['id', 'nome', 'codigo', 'carga_horaria', 'descricao', 'ativo']


class CurriculoClasseSerializer(serializers.ModelSerializer):
    classe_nome = serializers.CharField(source='classe.nome', read_only=True)
    disciplina_nome = serializers.CharField(source='disciplina.nome', read_only=True)
    
    class Meta:
        model = CurriculoClasse
        fields = ['id', 'classe', 'classe_nome', 'disciplina', 'disciplina_nome',
                  'obrigatoria', 'carga_horaria_semanal']


class TurnoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Turno
        fields = ['id', 'nome', 'hora_inicio', 'hora_fim', 'ativo']


class SalaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sala
        fields = ['id', 'nome', 'codigo', 'capacidade', 'tipo', 'ativa']


class TurmaSerializer(serializers.ModelSerializer):
    classe_nome = serializers.CharField(source='classe.nome', read_only=True)
    turno_nome = serializers.CharField(source='turno.nome', read_only=True)
    sala_nome = serializers.CharField(source='sala.nome', read_only=True)
    total_alunos = serializers.SerializerMethodField()
    
    class Meta:
        model = Turma
        fields = ['id', 'nome', 'ano_letivo', 'classe', 'classe_nome',
                  'turno', 'turno_nome', 'sala', 'sala_nome',
                  'capacidade', 'ativa', 'total_alunos']
    
    def get_total_alunos(self, obj):
        return obj.matriculas.filter(status='ativa').count()


class AlunoListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listagem"""
    class Meta:
        model = Aluno
        fields = ['id', 'numero_aluno', 'nome', 'data_nascimento',
                  'sexo', 'telefone', 'email', 'foto', 'ativo']


class AlunoDetailSerializer(serializers.ModelSerializer):
    """Serializer completo para detalhes"""
    provincia_nome = serializers.CharField(source='provincia.nome', read_only=True)
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    idade = serializers.IntegerField(read_only=True)
    matricula_atual = serializers.SerializerMethodField()
    
    class Meta:
        model = Aluno
        fields = ['id', 'numero_aluno', 'nome', 'data_nascimento', 'idade',
                  'sexo', 'nacionalidade', 'naturalidade', 'bi', 'nif',
                  'endereco', 'bairro', 'municipio', 'municipio_nome',
                  'provincia', 'provincia_nome', 'telefone', 'email',
                  'nome_pai', 'nome_mae', 'encarregado_nome', 'encarregado_parentesco',
                  'encarregado_telefone', 'encarregado_email', 'encarregado_profissao',
                  'tipo_sanguineo', 'alergias', 'condicoes_medicas',
                  'foto', 'observacoes', 'ativo', 'data_cadastro', 'matricula_atual']
    
    def get_matricula_atual(self, obj):
        matricula = obj.matriculas.filter(status='ativa').first()
        if matricula:
            return MatriculaSerializer(matricula).data
        return None


class MatriculaSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    turma_nome = serializers.CharField(source='turma.nome', read_only=True)
    classe_nome = serializers.CharField(source='turma.classe.nome', read_only=True)
    
    class Meta:
        model = Matricula
        fields = ['id', 'aluno', 'aluno_nome', 'turma', 'turma_nome',
                  'classe_nome', 'ano_letivo', 'numero_matricula',
                  'data_matricula', 'status', 'tipo']


class TurmaDisciplinaSerializer(serializers.ModelSerializer):
    turma_nome = serializers.CharField(source='turma.nome', read_only=True)
    disciplina_nome = serializers.CharField(source='disciplina.nome', read_only=True)
    professor_nome = serializers.CharField(source='professor.nome', read_only=True)
    
    class Meta:
        model = TurmaDisciplina
        fields = ['id', 'turma', 'turma_nome', 'disciplina', 'disciplina_nome',
                  'professor', 'professor_nome', 'ano_letivo']


class TipoAvaliacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoAvaliacao
        fields = ['id', 'nome', 'codigo', 'peso', 'descricao', 'ativo']


class AvaliacaoSerializer(serializers.ModelSerializer):
    turma_nome = serializers.CharField(source='turma.nome', read_only=True)
    disciplina_nome = serializers.CharField(source='disciplina.nome', read_only=True)
    tipo_nome = serializers.CharField(source='tipo.nome', read_only=True)
    
    class Meta:
        model = Avaliacao
        fields = ['id', 'turma', 'turma_nome', 'disciplina', 'disciplina_nome',
                  'trimestre', 'tipo', 'tipo_nome', 'descricao', 'data',
                  'nota_maxima', 'peso']


class NotaSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    avaliacao_descricao = serializers.CharField(source='avaliacao.descricao', read_only=True)
    
    class Meta:
        model = Nota
        fields = ['id', 'aluno', 'aluno_nome', 'avaliacao', 'avaliacao_descricao',
                  'valor', 'observacao', 'data_lancamento']


class MediaTrimestralSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    disciplina_nome = serializers.CharField(source='disciplina.nome', read_only=True)
    
    class Meta:
        model = MediaTrimestral
        fields = ['id', 'aluno', 'aluno_nome', 'disciplina', 'disciplina_nome',
                  'trimestre', 'media_mac', 'nota_prova', 'media_final',
                  'situacao', 'data_calculo']


class MediaFinalSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    disciplina_nome = serializers.CharField(source='disciplina.nome', read_only=True)
    
    class Meta:
        model = MediaFinal
        fields = ['id', 'aluno', 'aluno_nome', 'disciplina', 'disciplina_nome',
                  'ano_letivo', 'media_1t', 'media_2t', 'media_3t',
                  'media_final', 'situacao', 'data_calculo']


class PresencaSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    
    class Meta:
        model = Presenca
        fields = ['id', 'aluno', 'aluno_nome', 'turma', 'disciplina',
                  'data', 'presente', 'justificada', 'observacao']


class OcorrenciaDisciplinarSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    registrado_por_nome = serializers.CharField(source='registrado_por.nome', read_only=True)
    
    class Meta:
        model = OcorrenciaDisciplinar
        fields = ['id', 'aluno', 'aluno_nome', 'tipo', 'descricao',
                  'data', 'registrado_por', 'registrado_por_nome', 'medida_tomada']


# ============== Financeiro Serializers ==============

class TipoReceitaSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoReceita
        fields = ['id', 'nome', 'codigo', 'descricao', 'ativo']


class TabelaPropinaSerializer(serializers.ModelSerializer):
    classe_nome = serializers.CharField(source='classe.nome', read_only=True)
    
    class Meta:
        model = TabelaPropina
        fields = ['id', 'ano_letivo', 'classe', 'classe_nome', 'valor',
                  'valor_matricula', 'descricao', 'ativo']


class PropinaSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    valor_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    
    class Meta:
        model = Propina
        fields = ['id', 'aluno', 'aluno_nome', 'matricula', 'ano_letivo',
                  'mes', 'valor_base', 'desconto', 'multa', 'valor_total',
                  'data_vencimento', 'status', 'data_pagamento']


class TaxaExtraSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxaExtra
        fields = ['id', 'nome', 'codigo', 'valor', 'obrigatoria',
                  'classe_especifica', 'descricao', 'ativo']


class CobrancaSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    taxa_nome = serializers.CharField(source='taxa.nome', read_only=True)
    
    class Meta:
        model = Cobranca
        fields = ['id', 'aluno', 'aluno_nome', 'taxa', 'taxa_nome',
                  'valor', 'data_vencimento', 'status', 'data_pagamento']


class FormaPagamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormaPagamento
        fields = ['id', 'nome', 'codigo', 'tipo', 'taxa_percentual',
                  'dias_compensacao', 'ativo']


class PagamentoSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    forma_pagamento_nome = serializers.CharField(source='forma_pagamento.nome', read_only=True)
    
    class Meta:
        model = Pagamento
        fields = ['id', 'aluno', 'aluno_nome', 'numero_recibo', 'data_pagamento',
                  'valor_total', 'forma_pagamento', 'forma_pagamento_nome',
                  'referencia_transacao', 'observacao', 'cancelado', 'recebido_por']


class DescontoAlunoSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    
    class Meta:
        model = DescontoAluno
        fields = ['id', 'aluno', 'aluno_nome', 'tipo', 'valor_percentual',
                  'valor_fixo', 'motivo', 'data_inicio', 'data_fim', 'ativo']


class ContaReceberSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    
    class Meta:
        model = ContaReceber
        fields = ['id', 'aluno', 'aluno_nome', 'descricao', 'valor',
                  'data_vencimento', 'data_pagamento', 'status', 'observacao']


class CaixaDiarioSerializer(serializers.ModelSerializer):
    operador_nome = serializers.CharField(source='operador.get_full_name', read_only=True)
    
    class Meta:
        model = CaixaDiario
        fields = ['id', 'data', 'operador', 'operador_nome', 'saldo_inicial',
                  'total_entradas', 'total_saidas', 'saldo_final',
                  'status', 'observacoes']


# ============== Contabilidade Serializers ==============

class ClasseContaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClasseConta
        fields = ['id', 'codigo', 'nome', 'descricao']


class GrupoContaSerializer(serializers.ModelSerializer):
    classe_nome = serializers.CharField(source='classe.nome', read_only=True)
    
    class Meta:
        model = GrupoConta
        fields = ['id', 'codigo', 'nome', 'classe', 'classe_nome', 'descricao']


class PlanoContaSerializer(serializers.ModelSerializer):
    grupo_nome = serializers.CharField(source='grupo.nome', read_only=True)
    conta_pai_nome = serializers.CharField(source='conta_pai.nome', read_only=True)
    
    class Meta:
        model = PlanoConta
        fields = ['id', 'codigo', 'nome', 'grupo', 'grupo_nome',
                  'conta_pai', 'conta_pai_nome', 'natureza', 'tipo',
                  'aceita_lancamento', 'descricao', 'ativo']


class CentroCustoSerializer(serializers.ModelSerializer):
    centro_pai_nome = serializers.CharField(source='centro_pai.nome', read_only=True)
    
    class Meta:
        model = CentroCusto
        fields = ['id', 'codigo', 'nome', 'centro_pai', 'centro_pai_nome',
                  'responsavel', 'descricao', 'ativo']


class ExercicioFiscalSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExercicioFiscal
        fields = ['id', 'ano', 'data_inicio', 'data_fim', 'status', 'observacoes']


class PeriodoContabilSerializer(serializers.ModelSerializer):
    class Meta:
        model = PeriodoContabil
        fields = ['id', 'exercicio', 'numero', 'mes', 'ano',
                  'data_inicio', 'data_fim', 'status']


class TipoDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoDocumento
        fields = ['id', 'codigo', 'nome', 'prefixo', 'descricao', 'ativo']


class LancamentoItemSerializer(serializers.ModelSerializer):
    conta_nome = serializers.CharField(source='conta.nome', read_only=True)
    centro_custo_nome = serializers.CharField(source='centro_custo.nome', read_only=True)
    
    class Meta:
        model = LancamentoItem
        fields = ['id', 'conta', 'conta_nome', 'debito', 'credito',
                  'centro_custo', 'centro_custo_nome', 'historico']


class LancamentoSerializer(serializers.ModelSerializer):
    tipo_documento_nome = serializers.CharField(source='tipo_documento.nome', read_only=True)
    usuario_nome = serializers.CharField(source='usuario.get_full_name', read_only=True)
    itens = LancamentoItemSerializer(many=True, read_only=True)
    total_debitos = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    total_creditos = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    
    class Meta:
        model = Lancamento
        fields = ['id', 'numero', 'tipo_documento', 'tipo_documento_nome',
                  'periodo', 'data_lancamento', 'data_documento',
                  'historico', 'status', 'usuario', 'usuario_nome',
                  'itens', 'total_debitos', 'total_creditos']


class SaldoContaSerializer(serializers.ModelSerializer):
    conta_nome = serializers.CharField(source='conta.nome', read_only=True)
    
    class Meta:
        model = SaldoConta
        fields = ['id', 'conta', 'conta_nome', 'periodo', 'saldo_anterior',
                  'total_debitos', 'total_creditos', 'saldo_atual']


class ConfiguracaoContabilSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracaoContabil
        fields = ['id', 'conta_caixa', 'conta_banco', 'conta_clientes',
                  'conta_fornecedores', 'conta_receita_propinas',
                  'conta_receita_taxas', 'conta_despesa_salarios',
                  'conta_despesa_inss', 'conta_capital']


# ============== RH Serializers ==============

class DepartamentoSerializer(serializers.ModelSerializer):
    responsavel_nome = serializers.CharField(source='responsavel.nome', read_only=True)
    total_funcionarios = serializers.SerializerMethodField()
    
    class Meta:
        model = Departamento
        fields = ['id', 'nome', 'codigo', 'responsavel', 'responsavel_nome',
                  'descricao', 'ativo', 'total_funcionarios']
    
    def get_total_funcionarios(self, obj):
        return obj.funcionarios.filter(ativo=True).count()


class CargoSerializer(serializers.ModelSerializer):
    departamento_nome = serializers.CharField(source='departamento.nome', read_only=True)
    
    class Meta:
        model = Cargo
        fields = ['id', 'nome', 'codigo', 'departamento', 'departamento_nome',
                  'nivel', 'salario_base_minimo', 'salario_base_maximo',
                  'subsidio_alimentacao', 'subsidio_transporte',
                  'requisitos', 'descricao', 'ativo']


class TabelaIRTSerializer(serializers.ModelSerializer):
    class Meta:
        model = TabelaIRT
        fields = ['id', 'ano_referencia', 'escalao', 'limite_inferior',
                  'limite_superior', 'taxa', 'parcela_abater', 'vigente']


class FuncionarioListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listagem"""
    departamento_nome = serializers.CharField(source='departamento.nome', read_only=True)
    cargo_nome = serializers.CharField(source='cargo.nome', read_only=True)
    
    class Meta:
        model = Funcionario
        fields = ['id', 'numero_funcionario', 'nome', 'departamento',
                  'departamento_nome', 'cargo', 'cargo_nome',
                  'data_admissao', 'foto', 'ativo']


class FuncionarioDetailSerializer(serializers.ModelSerializer):
    """Serializer completo para detalhes"""
    departamento_nome = serializers.CharField(source='departamento.nome', read_only=True)
    cargo_nome = serializers.CharField(source='cargo.nome', read_only=True)
    provincia_nome = serializers.CharField(source='provincia.nome', read_only=True)
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    idade = serializers.IntegerField(read_only=True)
    tempo_servico = serializers.IntegerField(read_only=True)
    contrato_atual = serializers.SerializerMethodField()
    
    class Meta:
        model = Funcionario
        fields = ['id', 'numero_funcionario', 'nome', 'data_nascimento', 'idade',
                  'sexo', 'estado_civil', 'nacionalidade', 'naturalidade',
                  'bi', 'data_emissao_bi', 'data_validade_bi', 'nif', 'numero_inss',
                  'endereco', 'bairro', 'municipio', 'municipio_nome',
                  'provincia', 'provincia_nome', 'telefone', 'telefone_alternativo',
                  'email', 'departamento', 'departamento_nome', 'cargo', 'cargo_nome',
                  'data_admissao', 'tipo_vinculo', 'categoria_profissional',
                  'habilitacoes_literarias', 'area_formacao', 'instituicao_formacao',
                  'banco', 'numero_conta', 'iban', 'foto', 'observacoes',
                  'ativo', 'data_cadastro', 'tempo_servico', 'contrato_atual']
    
    def get_contrato_atual(self, obj):
        contrato = obj.contrato_atual
        if contrato:
            return ContratoSerializer(contrato).data
        return None


class ContratoSerializer(serializers.ModelSerializer):
    funcionario_nome = serializers.CharField(source='funcionario.nome', read_only=True)
    salario_bruto = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    em_experiencia = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Contrato
        fields = ['id', 'funcionario', 'funcionario_nome', 'tipo',
                  'data_inicio', 'data_fim', 'periodo_experiencia',
                  'salario_base', 'subsidio_alimentacao', 'subsidio_transporte',
                  'subsidio_comunicacao', 'outros_subsidios', 'salario_bruto',
                  'carga_horaria_semanal', 'turno', 'status',
                  'motivo_finalizacao', 'em_experiencia']


class FolhaPagamentoSerializer(serializers.ModelSerializer):
    aprovado_por_nome = serializers.CharField(source='aprovado_por.get_full_name', read_only=True)
    
    class Meta:
        model = FolhaPagamento
        fields = ['id', 'referencia', 'mes', 'ano', 'total_funcionarios',
                  'total_bruto', 'total_inss_funcionario', 'total_inss_empresa',
                  'total_irt', 'total_outros_descontos', 'total_liquido',
                  'status', 'data_criacao', 'data_calculo', 'data_aprovacao',
                  'aprovado_por', 'aprovado_por_nome', 'data_pagamento', 'observacoes']


class ItemFolhaPagamentoSerializer(serializers.ModelSerializer):
    funcionario_nome = serializers.CharField(source='funcionario.nome', read_only=True)
    
    class Meta:
        model = ItemFolhaPagamento
        fields = ['id', 'folha', 'funcionario', 'funcionario_nome', 'contrato',
                  'salario_base', 'subsidio_alimentacao', 'subsidio_transporte',
                  'subsidio_comunicacao', 'outros_proventos', 'total_proventos',
                  'inss_funcionario', 'irt', 'outros_descontos', 'total_descontos',
                  'salario_liquido', 'dias_trabalhados', 'horas_extras',
                  'faltas', 'valor_faltas']


class TipoEventoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoEvento
        fields = ['id', 'nome', 'codigo', 'natureza', 'formula',
                  'incide_inss', 'incide_irt', 'ativo']


class RegistroPontoSerializer(serializers.ModelSerializer):
    funcionario_nome = serializers.CharField(source='funcionario.nome', read_only=True)
    
    class Meta:
        model = RegistroPonto
        fields = ['id', 'funcionario', 'funcionario_nome', 'data',
                  'entrada', 'saida_almoco', 'retorno_almoco', 'saida',
                  'horas_extras', 'tipo_registro', 'observacao']


class FeriasSerializer(serializers.ModelSerializer):
    funcionario_nome = serializers.CharField(source='funcionario.nome', read_only=True)
    aprovado_por_nome = serializers.CharField(source='aprovado_por.get_full_name', read_only=True)
    
    class Meta:
        model = Ferias
        fields = ['id', 'funcionario', 'funcionario_nome', 'ano_referencia',
                  'data_inicio', 'data_fim', 'dias_totais', 'dias_gozados',
                  'subsidio_ferias', 'antecipado', 'status', 'aprovado_por',
                  'aprovado_por_nome', 'data_aprovacao', 'observacoes']


class FaltaSerializer(serializers.ModelSerializer):
    funcionario_nome = serializers.CharField(source='funcionario.nome', read_only=True)
    
    class Meta:
        model = Falta
        fields = ['id', 'funcionario', 'funcionario_nome', 'data', 'tipo',
                  'justificada', 'motivo', 'documento_justificativo',
                  'desconta_salario']


class AvisoSerializer(serializers.ModelSerializer):
    funcionario_nome = serializers.CharField(source='funcionario.nome', read_only=True)
    aplicado_por_nome = serializers.CharField(source='aplicado_por.get_full_name', read_only=True)
    
    class Meta:
        model = Aviso
        fields = ['id', 'funcionario', 'funcionario_nome', 'data', 'tipo',
                  'motivo', 'descricao', 'dias_suspensao', 'aplicado_por',
                  'aplicado_por_nome', 'testemunha1', 'testemunha2']


class ConfiguracaoRHSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracaoRH
        fields = ['id', 'hora_entrada_padrao', 'hora_saida_padrao',
                  'tolerancia_atraso', 'intervalo_almoco', 'dias_ferias_anuais',
                  'meses_para_ferias', 'percentual_subsidio_ferias',
                  'percentual_inss_funcionario', 'percentual_inss_empresa',
                  'percentual_hora_extra_normal', 'percentual_hora_extra_noturna',
                  'percentual_hora_extra_feriado', 'desconto_por_falta',
                  'desconto_por_atraso']


# ============== Serializers de Autenticação ==============

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class TokenSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)
    
    def validate(self, data):
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError({
                'new_password_confirm': 'As senhas não coincidem.'
            })
        return data
