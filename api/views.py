# -*- coding: utf-8 -*-
"""
Views da API REST
Sistema de Gestão Escolar - Angola
"""

from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth import get_user_model
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from decimal import Decimal

from .serializers import *
from .permissions import IsSchoolMember, IsAdminOrReadOnly
from .filters import *

User = get_user_model()


# ============== Autenticação ==============

class CustomTokenObtainPairView(TokenObtainPairView):
    """
    View customizada para obtenção de tokens JWT
    """
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            user = User.objects.get(username=request.data['username'])
            response.data['user'] = UsuarioSerializer(user).data
        return response


class LogoutView(APIView):
    """
    View para logout (blacklist do token)
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'detail': 'Logout realizado com sucesso.'})
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class ChangePasswordView(APIView):
    """
    View para alteração de senha
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if not user.check_password(serializer.validated_data['old_password']):
                return Response(
                    {'old_password': 'Senha atual incorreta.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({'detail': 'Senha alterada com sucesso.'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MeView(APIView):
    """
    View para obter dados do usuário autenticado
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        serializer = UsuarioSerializer(request.user)
        return Response(serializer.data)


# ============== Base ViewSet ==============

class BaseViewSet(viewsets.ModelViewSet):
    """
    ViewSet base com filtro por escola
    """
    permission_classes = [permissions.IsAuthenticated, IsSchoolMember]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'escola') and self.request.user.escola:
            if hasattr(queryset.model, 'escola'):
                queryset = queryset.filter(escola=self.request.user.escola)
        return queryset
    
    def perform_create(self, serializer):
        if hasattr(self.request.user, 'escola') and self.request.user.escola:
            if 'escola' in serializer.fields:
                serializer.save(escola=self.request.user.escola)
            else:
                serializer.save()
        else:
            serializer.save()


# ============== Core ViewSets ==============

class ProvinciaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint para Províncias (somente leitura)
    """
    queryset = Provincia.objects.all()
    serializer_class = ProvinciaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nome', 'codigo']
    ordering_fields = ['nome', 'codigo']
    ordering = ['nome']


class MunicipioViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint para Municípios (somente leitura)
    """
    queryset = Municipio.objects.all()
    serializer_class = MunicipioSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['provincia']
    search_fields = ['nome', 'codigo']
    ordering_fields = ['nome', 'codigo']
    ordering = ['nome']


class UsuarioViewSet(BaseViewSet):
    """
    API endpoint para Usuários
    """
    queryset = User.objects.all()
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['tipo', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering_fields = ['username', 'date_joined']
    ordering = ['username']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UsuarioCreateSerializer
        return UsuarioSerializer


class EscolaViewSet(BaseViewSet):
    """
    API endpoint para Escolas
    """
    queryset = Escola.objects.all()
    serializer_class = EscolaSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filterset_fields = ['tipo', 'provincia', 'plano', 'ativa']
    search_fields = ['nome', 'nif', 'email']
    ordering_fields = ['nome', 'data_criacao']
    ordering = ['nome']
    
    @action(detail=True, methods=['get'])
    def estatisticas(self, request, pk=None):
        """Retorna estatísticas da escola"""
        escola = self.get_object()
        from apps.pedagogico.models import Aluno, Turma
        from apps.rh.models import Funcionario
        
        stats = {
            'total_alunos': Aluno.objects.filter(escola=escola, ativo=True).count(),
            'total_funcionarios': Funcionario.objects.filter(escola=escola, ativo=True).count(),
            'total_turmas': Turma.objects.filter(escola=escola, ativa=True).count(),
        }
        return Response(stats)


class AnoLetivoViewSet(BaseViewSet):
    """
    API endpoint para Anos Letivos
    """
    queryset = AnoLetivo.objects.all()
    serializer_class = AnoLetivoSerializer
    filterset_fields = ['ativo']
    search_fields = ['ano', 'descricao']
    ordering_fields = ['ano', 'data_inicio']
    ordering = ['-ano']
    
    @action(detail=False, methods=['get'])
    def atual(self, request):
        """Retorna o ano letivo ativo"""
        ano = AnoLetivo.objects.filter(
            escola=request.user.escola, ativo=True
        ).first()
        if ano:
            return Response(AnoLetivoSerializer(ano).data)
        return Response({'detail': 'Nenhum ano letivo ativo.'}, status=404)


class TrimestreViewSet(BaseViewSet):
    """
    API endpoint para Trimestres
    """
    queryset = Trimestre.objects.all()
    serializer_class = TrimestreSerializer
    filterset_fields = ['ano_letivo', 'numero', 'ativo']
    ordering = ['ano_letivo', 'numero']


# ============== Pedagógico ViewSets ==============

class NivelEnsinoViewSet(BaseViewSet):
    """
    API endpoint para Níveis de Ensino
    """
    queryset = NivelEnsino.objects.all()
    serializer_class = NivelEnsinoSerializer
    filterset_fields = ['ativo']
    search_fields = ['nome']
    ordering = ['ordem']


class ClasseViewSet(BaseViewSet):
    """
    API endpoint para Classes
    """
    queryset = Classe.objects.all()
    serializer_class = ClasseSerializer
    filterset_fields = ['nivel', 'ativo']
    search_fields = ['nome']
    ordering = ['ordem']


class DisciplinaViewSet(BaseViewSet):
    """
    API endpoint para Disciplinas
    """
    queryset = Disciplina.objects.all()
    serializer_class = DisciplinaSerializer
    filterset_fields = ['ativo']
    search_fields = ['nome', 'codigo']
    ordering = ['nome']


class TurnoViewSet(BaseViewSet):
    """
    API endpoint para Turnos
    """
    queryset = Turno.objects.all()
    serializer_class = TurnoSerializer
    filterset_fields = ['ativo']
    ordering = ['hora_inicio']


class SalaViewSet(BaseViewSet):
    """
    API endpoint para Salas
    """
    queryset = Sala.objects.all()
    serializer_class = SalaSerializer
    filterset_fields = ['tipo', 'ativa']
    search_fields = ['nome', 'codigo']
    ordering = ['nome']


class TurmaViewSet(BaseViewSet):
    """
    API endpoint para Turmas
    """
    queryset = Turma.objects.all()
    serializer_class = TurmaSerializer
    filterset_fields = ['ano_letivo', 'classe', 'turno', 'ativa']
    search_fields = ['nome']
    ordering = ['nome']
    
    @action(detail=True, methods=['get'])
    def alunos(self, request, pk=None):
        """Retorna alunos matriculados na turma"""
        turma = self.get_object()
        matriculas = turma.matriculas.filter(status='ativa')
        alunos = [m.aluno for m in matriculas]
        serializer = AlunoListSerializer(alunos, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def disciplinas(self, request, pk=None):
        """Retorna disciplinas da turma"""
        turma = self.get_object()
        turma_disciplinas = turma.turma_disciplinas.all()
        serializer = TurmaDisciplinaSerializer(turma_disciplinas, many=True)
        return Response(serializer.data)


class AlunoViewSet(BaseViewSet):
    """
    API endpoint para Alunos
    """
    queryset = Aluno.objects.all()
    filterset_fields = ['sexo', 'ativo']
    search_fields = ['nome', 'numero_aluno', 'bi', 'email']
    ordering_fields = ['nome', 'numero_aluno', 'data_cadastro']
    ordering = ['nome']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AlunoListSerializer
        return AlunoDetailSerializer
    
    @action(detail=True, methods=['get'])
    def matriculas(self, request, pk=None):
        """Retorna histórico de matrículas do aluno"""
        aluno = self.get_object()
        matriculas = aluno.matriculas.all().order_by('-ano_letivo__ano')
        serializer = MatriculaSerializer(matriculas, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def notas(self, request, pk=None):
        """Retorna notas do aluno"""
        aluno = self.get_object()
        notas = aluno.notas.all().order_by('-avaliacao__data')
        serializer = NotaSerializer(notas, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def financeiro(self, request, pk=None):
        """Retorna situação financeira do aluno"""
        aluno = self.get_object()
        propinas_pendentes = aluno.propinas.filter(status='pendente')
        cobrancas_pendentes = aluno.cobrancas.filter(status='pendente')
        
        return Response({
            'propinas_pendentes': PropinaSerializer(propinas_pendentes, many=True).data,
            'cobrancas_pendentes': CobrancaSerializer(cobrancas_pendentes, many=True).data,
            'total_divida': sum([p.valor_total for p in propinas_pendentes]) + 
                           sum([c.valor for c in cobrancas_pendentes])
        })


class MatriculaViewSet(BaseViewSet):
    """
    API endpoint para Matrículas
    """
    queryset = Matricula.objects.all()
    serializer_class = MatriculaSerializer
    filterset_fields = ['aluno', 'turma', 'ano_letivo', 'status', 'tipo']
    search_fields = ['numero_matricula', 'aluno__nome']
    ordering = ['-data_matricula']


class AvaliacaoViewSet(BaseViewSet):
    """
    API endpoint para Avaliações
    """
    queryset = Avaliacao.objects.all()
    serializer_class = AvaliacaoSerializer
    filterset_fields = ['turma', 'disciplina', 'trimestre', 'tipo']
    search_fields = ['descricao']
    ordering = ['-data']


class NotaViewSet(BaseViewSet):
    """
    API endpoint para Notas
    """
    queryset = Nota.objects.all()
    serializer_class = NotaSerializer
    filterset_fields = ['aluno', 'avaliacao']
    ordering = ['-data_lancamento']
    
    @action(detail=False, methods=['post'])
    def lancar_lote(self, request):
        """Lança notas em lote"""
        notas_data = request.data.get('notas', [])
        created = []
        errors = []
        
        for nota_data in notas_data:
            serializer = NotaSerializer(data=nota_data)
            if serializer.is_valid():
                serializer.save()
                created.append(serializer.data)
            else:
                errors.append({
                    'data': nota_data,
                    'errors': serializer.errors
                })
        
        return Response({
            'created': created,
            'errors': errors
        })


class MediaTrimestralViewSet(BaseViewSet):
    """
    API endpoint para Médias Trimestrais
    """
    queryset = MediaTrimestral.objects.all()
    serializer_class = MediaTrimestralSerializer
    filterset_fields = ['aluno', 'disciplina', 'trimestre', 'situacao']
    ordering = ['-data_calculo']


class MediaFinalViewSet(BaseViewSet):
    """
    API endpoint para Médias Finais
    """
    queryset = MediaFinal.objects.all()
    serializer_class = MediaFinalSerializer
    filterset_fields = ['aluno', 'disciplina', 'ano_letivo', 'situacao']
    ordering = ['-data_calculo']


class PresencaViewSet(BaseViewSet):
    """
    API endpoint para Presenças
    """
    queryset = Presenca.objects.all()
    serializer_class = PresencaSerializer
    filterset_fields = ['aluno', 'turma', 'disciplina', 'data', 'presente']
    ordering = ['-data']
    
    @action(detail=False, methods=['post'])
    def registrar_lote(self, request):
        """Registra presenças em lote"""
        presencas_data = request.data.get('presencas', [])
        created = []
        
        for presenca_data in presencas_data:
            serializer = PresencaSerializer(data=presenca_data)
            if serializer.is_valid():
                serializer.save()
                created.append(serializer.data)
        
        return Response({'created': created})


# ============== Financeiro ViewSets ==============

class TipoReceitaViewSet(BaseViewSet):
    """
    API endpoint para Tipos de Receita
    """
    queryset = TipoReceita.objects.all()
    serializer_class = TipoReceitaSerializer
    filterset_fields = ['ativo']
    search_fields = ['nome', 'codigo']
    ordering = ['nome']


class TabelaPropinaViewSet(BaseViewSet):
    """
    API endpoint para Tabela de Propinas
    """
    queryset = TabelaPropina.objects.all()
    serializer_class = TabelaPropinaSerializer
    filterset_fields = ['ano_letivo', 'classe', 'ativo']
    ordering = ['classe__ordem']


class PropinaViewSet(BaseViewSet):
    """
    API endpoint para Propinas
    """
    queryset = Propina.objects.all()
    serializer_class = PropinaSerializer
    filterset_fields = ['aluno', 'ano_letivo', 'mes', 'status']
    search_fields = ['aluno__nome', 'aluno__numero_aluno']
    ordering = ['-ano_letivo__ano', '-mes']
    
    @action(detail=False, methods=['get'])
    def pendentes(self, request):
        """Retorna propinas pendentes"""
        propinas = self.get_queryset().filter(status='pendente')
        serializer = self.get_serializer(propinas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def vencidas(self, request):
        """Retorna propinas vencidas"""
        propinas = self.get_queryset().filter(
            status='pendente',
            data_vencimento__lt=timezone.now().date()
        )
        serializer = self.get_serializer(propinas, many=True)
        return Response(serializer.data)


class PagamentoViewSet(BaseViewSet):
    """
    API endpoint para Pagamentos
    """
    queryset = Pagamento.objects.all()
    serializer_class = PagamentoSerializer
    filterset_fields = ['aluno', 'forma_pagamento', 'cancelado']
    search_fields = ['numero_recibo', 'aluno__nome']
    ordering = ['-data_pagamento']
    
    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        """Cancela um pagamento"""
        pagamento = self.get_object()
        if pagamento.cancelado:
            return Response(
                {'error': 'Pagamento já está cancelado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pagamento.cancelado = True
        pagamento.save()
        
        # Reverter status das propinas
        for pp in pagamento.propinas_pagas.all():
            pp.propina.status = 'pendente'
            pp.propina.data_pagamento = None
            pp.propina.save()
        
        return Response({'detail': 'Pagamento cancelado com sucesso.'})


class CaixaDiarioViewSet(BaseViewSet):
    """
    API endpoint para Caixa Diário
    """
    queryset = CaixaDiario.objects.all()
    serializer_class = CaixaDiarioSerializer
    filterset_fields = ['status', 'operador']
    ordering = ['-data']
    
    @action(detail=True, methods=['post'])
    def fechar(self, request, pk=None):
        """Fecha o caixa do dia"""
        caixa = self.get_object()
        if caixa.status == 'fechado':
            return Response(
                {'error': 'Caixa já está fechado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        caixa.status = 'fechado'
        caixa.saldo_final = caixa.saldo_inicial + caixa.total_entradas - caixa.total_saidas
        caixa.save()
        
        return Response(CaixaDiarioSerializer(caixa).data)


# ============== Contabilidade ViewSets ==============

class PlanoContaViewSet(BaseViewSet):
    """
    API endpoint para Plano de Contas
    """
    queryset = PlanoConta.objects.all()
    serializer_class = PlanoContaSerializer
    filterset_fields = ['grupo', 'natureza', 'tipo', 'ativo']
    search_fields = ['codigo', 'nome']
    ordering = ['codigo']


class CentroCustoViewSet(BaseViewSet):
    """
    API endpoint para Centros de Custo
    """
    queryset = CentroCusto.objects.all()
    serializer_class = CentroCustoSerializer
    filterset_fields = ['ativo']
    search_fields = ['codigo', 'nome']
    ordering = ['codigo']


class ExercicioFiscalViewSet(BaseViewSet):
    """
    API endpoint para Exercícios Fiscais
    """
    queryset = ExercicioFiscal.objects.all()
    serializer_class = ExercicioFiscalSerializer
    filterset_fields = ['status']
    ordering = ['-ano']
    
    @action(detail=True, methods=['post'])
    def gerar_periodos(self, request, pk=None):
        """Gera os 12 períodos contábeis do exercício"""
        exercicio = self.get_object()
        periodos_criados = []
        
        for mes in range(1, 13):
            periodo, created = PeriodoContabil.objects.get_or_create(
                escola=exercicio.escola,
                exercicio=exercicio,
                numero=mes,
                defaults={
                    'mes': mes,
                    'ano': exercicio.ano,
                    'status': 'aberto' if mes == 1 else 'futuro'
                }
            )
            if created:
                periodos_criados.append(PeriodoContabilSerializer(periodo).data)
        
        return Response({
            'detail': f'{len(periodos_criados)} períodos criados.',
            'periodos': periodos_criados
        })


class LancamentoViewSet(BaseViewSet):
    """
    API endpoint para Lançamentos Contábeis
    """
    queryset = Lancamento.objects.all()
    serializer_class = LancamentoSerializer
    filterset_fields = ['tipo_documento', 'periodo', 'status']
    search_fields = ['numero', 'historico']
    ordering = ['-data_lancamento', '-numero']
    
    @action(detail=True, methods=['post'])
    def confirmar(self, request, pk=None):
        """Confirma um lançamento"""
        lancamento = self.get_object()
        if lancamento.status != 'rascunho':
            return Response(
                {'error': 'Lançamento não está em rascunho.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar balanceamento
        total_debitos = lancamento.itens.aggregate(Sum('debito'))['debito__sum'] or 0
        total_creditos = lancamento.itens.aggregate(Sum('credito'))['credito__sum'] or 0
        
        if total_debitos != total_creditos:
            return Response(
                {'error': 'Lançamento não está balanceado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        lancamento.status = 'confirmado'
        lancamento.save()
        
        return Response(LancamentoSerializer(lancamento).data)
    
    @action(detail=True, methods=['post'])
    def estornar(self, request, pk=None):
        """Estorna um lançamento"""
        lancamento = self.get_object()
        if lancamento.status != 'confirmado':
            return Response(
                {'error': 'Somente lançamentos confirmados podem ser estornados.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        lancamento.status = 'estornado'
        lancamento.save()
        
        return Response(LancamentoSerializer(lancamento).data)


# ============== RH ViewSets ==============

class DepartamentoViewSet(BaseViewSet):
    """
    API endpoint para Departamentos
    """
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer
    filterset_fields = ['ativo']
    search_fields = ['nome', 'codigo']
    ordering = ['nome']


class CargoViewSet(BaseViewSet):
    """
    API endpoint para Cargos
    """
    queryset = Cargo.objects.all()
    serializer_class = CargoSerializer
    filterset_fields = ['departamento', 'nivel', 'ativo']
    search_fields = ['nome', 'codigo']
    ordering = ['departamento', 'nivel', 'nome']


class TabelaIRTViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint para Tabela IRT (somente leitura)
    """
    queryset = TabelaIRT.objects.all()
    serializer_class = TabelaIRTSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['ano_referencia', 'vigente']
    ordering = ['escalao']
    
    @action(detail=False, methods=['post'])
    def calcular(self, request):
        """Calcula IRT para um salário"""
        salario = Decimal(str(request.data.get('salario', 0)))
        
        # Buscar escalão
        escalao = TabelaIRT.objects.filter(
            vigente=True,
            limite_inferior__lte=salario
        ).filter(
            models.Q(limite_superior__gte=salario) | models.Q(limite_superior__isnull=True)
        ).first()
        
        if not escalao:
            return Response({'irt': 0, 'escalao': None})
        
        irt = (salario * escalao.taxa / 100) - escalao.parcela_abater
        
        return Response({
            'salario': float(salario),
            'escalao': escalao.escalao,
            'taxa': float(escalao.taxa),
            'parcela_abater': float(escalao.parcela_abater),
            'irt': float(max(0, irt))
        })


class FuncionarioViewSet(BaseViewSet):
    """
    API endpoint para Funcionários
    """
    queryset = Funcionario.objects.all()
    filterset_fields = ['departamento', 'cargo', 'sexo', 'ativo']
    search_fields = ['nome', 'numero_funcionario', 'bi', 'nif', 'email']
    ordering_fields = ['nome', 'numero_funcionario', 'data_admissao']
    ordering = ['nome']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return FuncionarioListSerializer
        return FuncionarioDetailSerializer
    
    @action(detail=True, methods=['get'])
    def contratos(self, request, pk=None):
        """Retorna contratos do funcionário"""
        funcionario = self.get_object()
        contratos = funcionario.contratos.all().order_by('-data_inicio')
        serializer = ContratoSerializer(contratos, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def ferias(self, request, pk=None):
        """Retorna férias do funcionário"""
        funcionario = self.get_object()
        ferias = funcionario.ferias.all().order_by('-data_inicio')
        serializer = FeriasSerializer(ferias, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def folhas(self, request, pk=None):
        """Retorna itens de folha de pagamento do funcionário"""
        funcionario = self.get_object()
        itens = funcionario.itens_folha.all().order_by('-folha__ano', '-folha__mes')
        serializer = ItemFolhaPagamentoSerializer(itens, many=True)
        return Response(serializer.data)


class ContratoViewSet(BaseViewSet):
    """
    API endpoint para Contratos
    """
    queryset = Contrato.objects.all()
    serializer_class = ContratoSerializer
    filterset_fields = ['funcionario', 'tipo', 'status']
    ordering = ['-data_inicio']
    
    @action(detail=True, methods=['post'])
    def finalizar(self, request, pk=None):
        """Finaliza um contrato"""
        contrato = self.get_object()
        motivo = request.data.get('motivo', '')
        
        if contrato.status != 'ativo':
            return Response(
                {'error': 'Contrato não está ativo.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        contrato.status = 'finalizado'
        contrato.data_fim = timezone.now().date()
        contrato.motivo_finalizacao = motivo
        contrato.save()
        
        return Response(ContratoSerializer(contrato).data)


class FolhaPagamentoViewSet(BaseViewSet):
    """
    API endpoint para Folha de Pagamento
    """
    queryset = FolhaPagamento.objects.all()
    serializer_class = FolhaPagamentoSerializer
    filterset_fields = ['ano', 'mes', 'status']
    ordering = ['-ano', '-mes']
    
    @action(detail=True, methods=['post'])
    def gerar_itens(self, request, pk=None):
        """Gera itens para todos funcionários ativos"""
        folha = self.get_object()
        
        if folha.status != 'rascunho':
            return Response(
                {'error': 'Folha não está em rascunho.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        funcionarios = Funcionario.objects.filter(
            escola=folha.escola,
            ativo=True
        )
        
        itens_criados = []
        for func in funcionarios:
            contrato = func.contrato_atual
            if contrato:
                item, created = ItemFolhaPagamento.objects.get_or_create(
                    folha=folha,
                    funcionario=func,
                    defaults={
                        'contrato': contrato,
                        'salario_base': contrato.salario_base,
                        'subsidio_alimentacao': contrato.subsidio_alimentacao,
                        'subsidio_transporte': contrato.subsidio_transporte,
                        'subsidio_comunicacao': contrato.subsidio_comunicacao,
                    }
                )
                if created:
                    itens_criados.append(ItemFolhaPagamentoSerializer(item).data)
        
        return Response({
            'detail': f'{len(itens_criados)} itens criados.',
            'itens': itens_criados
        })
    
    @action(detail=True, methods=['post'])
    def calcular(self, request, pk=None):
        """Calcula a folha de pagamento"""
        folha = self.get_object()
        
        if folha.status not in ['rascunho', 'calculada']:
            return Response(
                {'error': 'Folha não pode ser calculada neste status.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calcular cada item
        for item in folha.itens.all():
            item.calcular()
        
        # Atualizar totais da folha
        totais = folha.itens.aggregate(
            total_bruto=Sum('total_proventos'),
            total_inss_func=Sum('inss_funcionario'),
            total_irt=Sum('irt'),
            total_outros=Sum('outros_descontos'),
            total_liquido=Sum('salario_liquido')
        )
        
        folha.total_funcionarios = folha.itens.count()
        folha.total_bruto = totais['total_bruto'] or 0
        folha.total_inss_funcionario = totais['total_inss_func'] or 0
        folha.total_irt = totais['total_irt'] or 0
        folha.total_outros_descontos = totais['total_outros'] or 0
        folha.total_liquido = totais['total_liquido'] or 0
        folha.status = 'calculada'
        folha.data_calculo = timezone.now()
        folha.save()
        
        return Response(FolhaPagamentoSerializer(folha).data)
    
    @action(detail=True, methods=['post'])
    def aprovar(self, request, pk=None):
        """Aprova a folha de pagamento"""
        folha = self.get_object()
        
        if folha.status != 'calculada':
            return Response(
                {'error': 'Folha precisa estar calculada para ser aprovada.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        folha.status = 'aprovada'
        folha.data_aprovacao = timezone.now()
        folha.aprovado_por = request.user
        folha.save()
        
        return Response(FolhaPagamentoSerializer(folha).data)
    
    @action(detail=True, methods=['post'])
    def pagar(self, request, pk=None):
        """Marca folha como paga"""
        folha = self.get_object()
        
        if folha.status != 'aprovada':
            return Response(
                {'error': 'Folha precisa estar aprovada para ser paga.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        folha.status = 'paga'
        folha.data_pagamento = timezone.now()
        folha.save()
        
        return Response(FolhaPagamentoSerializer(folha).data)


class FeriasViewSet(BaseViewSet):
    """
    API endpoint para Férias
    """
    queryset = Ferias.objects.all()
    serializer_class = FeriasSerializer
    filterset_fields = ['funcionario', 'ano_referencia', 'status']
    ordering = ['-data_inicio']
    
    @action(detail=True, methods=['post'])
    def aprovar(self, request, pk=None):
        """Aprova solicitação de férias"""
        ferias = self.get_object()
        
        if ferias.status != 'solicitada':
            return Response(
                {'error': 'Férias não está em status de solicitação.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ferias.status = 'aprovada'
        ferias.aprovado_por = request.user
        ferias.data_aprovacao = timezone.now()
        ferias.save()
        
        return Response(FeriasSerializer(ferias).data)
    
    @action(detail=True, methods=['post'])
    def rejeitar(self, request, pk=None):
        """Rejeita solicitação de férias"""
        ferias = self.get_object()
        motivo = request.data.get('motivo', '')
        
        if ferias.status != 'solicitada':
            return Response(
                {'error': 'Férias não está em status de solicitação.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ferias.status = 'rejeitada'
        ferias.observacoes = motivo
        ferias.save()
        
        return Response(FeriasSerializer(ferias).data)


class FaltaViewSet(BaseViewSet):
    """
    API endpoint para Faltas
    """
    queryset = Falta.objects.all()
    serializer_class = FaltaSerializer
    filterset_fields = ['funcionario', 'tipo', 'justificada', 'desconta_salario']
    ordering = ['-data']


class RegistroPontoViewSet(BaseViewSet):
    """
    API endpoint para Registro de Ponto
    """
    queryset = RegistroPonto.objects.all()
    serializer_class = RegistroPontoSerializer
    filterset_fields = ['funcionario', 'data', 'tipo_registro']
    ordering = ['-data']
    
    @action(detail=False, methods=['post'])
    def registrar(self, request):
        """Registra ponto do funcionário logado"""
        funcionario_id = request.data.get('funcionario_id')
        tipo = request.data.get('tipo')  # entrada, saida_almoco, retorno_almoco, saida
        
        try:
            funcionario = Funcionario.objects.get(pk=funcionario_id)
        except Funcionario.DoesNotExist:
            return Response(
                {'error': 'Funcionário não encontrado.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        hoje = timezone.now().date()
        hora_atual = timezone.now().time()
        
        registro, created = RegistroPonto.objects.get_or_create(
            escola=funcionario.escola,
            funcionario=funcionario,
            data=hoje,
            defaults={'tipo_registro': 'manual'}
        )
        
        if tipo == 'entrada':
            registro.entrada = hora_atual
        elif tipo == 'saida_almoco':
            registro.saida_almoco = hora_atual
        elif tipo == 'retorno_almoco':
            registro.retorno_almoco = hora_atual
        elif tipo == 'saida':
            registro.saida = hora_atual
        
        registro.save()
        
        return Response(RegistroPontoSerializer(registro).data)


class AvisoViewSet(BaseViewSet):
    """
    API endpoint para Avisos/Advertências
    """
    queryset = Aviso.objects.all()
    serializer_class = AvisoSerializer
    filterset_fields = ['funcionario', 'tipo']
    ordering = ['-data']


# ============== Dashboard API ==============

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    """
    Retorna estatísticas gerais para o dashboard
    """
    escola = request.user.escola
    
    if not escola:
        return Response({'error': 'Usuário sem escola associada.'}, status=400)
    
    from apps.pedagogico.models import Aluno, Turma, Matricula
    from apps.financeiro.models import Propina, Pagamento
    from apps.rh.models import Funcionario
    
    hoje = timezone.now().date()
    mes_atual = hoje.month
    ano_atual = hoje.year
    
    # Estatísticas gerais
    stats = {
        'pedagogico': {
            'total_alunos': Aluno.objects.filter(escola=escola, ativo=True).count(),
            'total_turmas': Turma.objects.filter(escola=escola, ativa=True).count(),
            'matriculas_ativas': Matricula.objects.filter(
                turma__escola=escola, status='ativa'
            ).count(),
        },
        'financeiro': {
            'propinas_pendentes': Propina.objects.filter(
                aluno__escola=escola, status='pendente'
            ).count(),
            'valor_pendente': float(
                Propina.objects.filter(
                    aluno__escola=escola, status='pendente'
                ).aggregate(total=Sum('valor_base'))['total'] or 0
            ),
            'recebimentos_mes': float(
                Pagamento.objects.filter(
                    aluno__escola=escola,
                    data_pagamento__month=mes_atual,
                    data_pagamento__year=ano_atual,
                    cancelado=False
                ).aggregate(total=Sum('valor_total'))['total'] or 0
            ),
        },
        'rh': {
            'total_funcionarios': Funcionario.objects.filter(
                escola=escola, ativo=True
            ).count(),
            'funcionarios_por_departamento': list(
                Funcionario.objects.filter(escola=escola, ativo=True)
                .values('departamento__nome')
                .annotate(total=Count('id'))
            ),
        }
    }
    
    return Response(stats)
