"""
Management command para popular dados iniciais de Angola
Províncias, Municípios, Tabela IRT, Tipos de Avaliação, etc.
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.core.models import Provincia, Municipio, NivelEnsino, Classe
from apps.pedagogico.models import TipoAvaliacao, Disciplina
from apps.rh.models import TabelaIRT, Departamento, Cargo
from apps.contabilidade.models import ClasseConta, PlanoConta


class Command(BaseCommand):
    help = 'Popula o banco de dados com dados iniciais para Angola'

    def handle(self, *args, **options):
        self.stdout.write('Iniciando população de dados...\n')
        
        with transaction.atomic():
            self.criar_provincias_municipios()
            self.criar_niveis_classes()
            self.criar_tipos_avaliacao()
            self.criar_disciplinas()
            self.criar_tabela_irt()
            self.criar_departamentos_cargos()
            self.criar_plano_contas()
        
        self.stdout.write(self.style.SUCCESS('\n✅ Dados iniciais criados com sucesso!'))

    def criar_provincias_municipios(self):
        """Cria as 18 províncias de Angola e seus municípios"""
        self.stdout.write('Criando províncias e municípios de Angola...')
        
        provincias_data = {
            'Bengo': ['Ambriz', 'Bula Atumba', 'Dande', 'Dembos', 'Nambuangongo', 'Pango Aluquém'],
            'Benguela': ['Benguela', 'Balombo', 'Baía Farta', 'Bocoio', 'Caimbambo', 'Catumbela', 'Chongoroi', 'Cubal', 'Ganda', 'Lobito'],
            'Bié': ['Cuíto', 'Andulo', 'Camacupa', 'Catabola', 'Chinguar', 'Chitembo', 'Cuemba', 'Cunhinga', 'Nharea'],
            'Cabinda': ['Cabinda', 'Belize', 'Buco-Zau', 'Cacongo'],
            'Cuando Cubango': ['Menongue', 'Calai', 'Cuangar', 'Cuchi', 'Cuito Cuanavale', 'Dirico', 'Mavinga', 'Nancova', 'Rivungo'],
            'Cuanza Norte': ['N\'dalatando', 'Ambaca', 'Banga', 'Bolongongo', 'Cambambe', 'Cazengo', 'Golungo Alto', 'Gonguembo', 'Lucala', 'Quiculungo', 'Samba Caju'],
            'Cuanza Sul': ['Sumbe', 'Amboim', 'Cassongue', 'Cela', 'Conda', 'Ebo', 'Libolo', 'Mussende', 'Porto Amboim', 'Quibala', 'Quilenda', 'Seles'],
            'Cunene': ['Ondjiva', 'Cahama', 'Cuanhama', 'Curoca', 'Cuvelai', 'Namacunde', 'Ombadja'],
            'Huambo': ['Huambo', 'Bailundo', 'Cachiungo', 'Caála', 'Ecunha', 'Londuimbali', 'Longonjo', 'Mungo', 'Chicala-Cholohanga', 'Chinjenje', 'Ucuma'],
            'Huíla': ['Lubango', 'Caconda', 'Cacula', 'Caluquembe', 'Chiange', 'Chibia', 'Chicomba', 'Chipindo', 'Cuvango', 'Humpata', 'Jamba', 'Matala', 'Quilengues', 'Quipungo'],
            'Luanda': ['Luanda', 'Belas', 'Cacuaco', 'Cazenga', 'Icolo e Bengo', 'Quilamba Quiaxi', 'Talatona', 'Viana'],
            'Lunda Norte': ['Dundo', 'Cambulo', 'Capenda-Camulemba', 'Caungula', 'Chitato', 'Cuango', 'Cuílo', 'Lucapa', 'Xá-Muteba'],
            'Lunda Sul': ['Saurimo', 'Cacolo', 'Dala', 'Muconda', 'Saurímo'],
            'Malanje': ['Malanje', 'Cacuso', 'Calandula', 'Cambundi-Catembo', 'Cangandala', 'Cuaba Nzoji', 'Cunda-Dia-Baze', 'Luquembo', 'Marimba', 'Massango', 'Mucari', 'Quela', 'Quirima'],
            'Moxico': ['Luena', 'Alto Zambeze', 'Bundas', 'Camanongue', 'Cameia', 'Léua', 'Luacano', 'Luchazes', 'Moxico'],
            'Namibe': ['Moçâmedes', 'Bibala', 'Camucuio', 'Tômbwa', 'Virei'],
            'Uíge': ['Uíge', 'Alto Cauale', 'Ambuíla', 'Bembe', 'Buengas', 'Bungo', 'Damba', 'Maquela do Zombo', 'Milunga', 'Mucaba', 'Negage', 'Puri', 'Quimbele', 'Quitexe', 'Sanza Pombo', 'Songo'],
            'Zaire': ['M\'banza Kongo', 'Cuimba', 'Nóqui', 'Nzeto', 'Soyo', 'Tomboco'],
        }
        
        for provincia_nome, municipios in provincias_data.items():
            provincia, created = Provincia.objects.get_or_create(
                nome=provincia_nome,
                defaults={'codigo': provincia_nome[:2].upper()}
            )
            
            for municipio_nome in municipios:
                Municipio.objects.get_or_create(
                    nome=municipio_nome,
                    provincia=provincia
                )
        
        self.stdout.write(f'  ✓ {Provincia.objects.count()} províncias e {Municipio.objects.count()} municípios criados')

    def criar_niveis_classes(self):
        """Cria níveis de ensino e classes de Angola"""
        self.stdout.write('Criando níveis de ensino e classes...')
        
        niveis_data = [
            ('INI', 'Iniciação', 0),
            ('PRI', 'Ensino Primário', 1),
            ('IC', 'I Ciclo do Ensino Secundário', 2),
            ('IIC', 'II Ciclo do Ensino Secundário', 3),
        ]
        
        classes_data = [
            ('INI', 'Iniciação', 'INI'),
            ('1', '1ª Classe', 'PRI'),
            ('2', '2ª Classe', 'PRI'),
            ('3', '3ª Classe', 'PRI'),
            ('4', '4ª Classe', 'PRI'),
            ('5', '5ª Classe', 'PRI'),
            ('6', '6ª Classe', 'PRI'),
            ('7', '7ª Classe', 'IC'),
            ('8', '8ª Classe', 'IC'),
            ('9', '9ª Classe', 'IC'),
            ('10', '10ª Classe', 'IIC'),
            ('11', '11ª Classe', 'IIC'),
            ('12', '12ª Classe', 'IIC'),
            ('13', '13ª Classe', 'IIC'),
        ]
        
        for codigo, nome, ordem in niveis_data:
            NivelEnsino.objects.get_or_create(
                codigo=codigo,
                defaults={'nome': nome, 'ordem': ordem}
            )
        
        for numero, nome, nivel_codigo in classes_data:
            nivel = NivelEnsino.objects.get(codigo=nivel_codigo)
            Classe.objects.get_or_create(
                numero=numero,
                defaults={'nome': nome, 'nivel_ensino': nivel}
            )
        
        self.stdout.write(f'  ✓ {NivelEnsino.objects.count()} níveis e {Classe.objects.count()} classes criadas')

    def criar_tipos_avaliacao(self):
        """Cria tipos de avaliação do sistema angolano"""
        self.stdout.write('Criando tipos de avaliação...')
        
        tipos = [
            ('MAC', 'Média de Avaliação Contínua', 40),
            ('PROVA', 'Prova Trimestral', 60),
            ('PP', 'Prova do Professor', 0),
            ('PT', 'Participação', 0),
            ('TPC', 'Trabalho de Casa', 0),
            ('TG', 'Trabalho de Grupo', 0),
        ]
        
        for codigo, descricao, peso in tipos:
            TipoAvaliacao.objects.get_or_create(
                codigo=codigo,
                defaults={'descricao': descricao, 'peso_percentual': peso}
            )
        
        self.stdout.write(f'  ✓ {TipoAvaliacao.objects.count()} tipos de avaliação criados')

    def criar_disciplinas(self):
        """Cria disciplinas comuns do currículo angolano"""
        self.stdout.write('Criando disciplinas...')
        
        disciplinas = [
            ('LP', 'Língua Portuguesa'),
            ('MAT', 'Matemática'),
            ('FIS', 'Física'),
            ('QUI', 'Química'),
            ('BIO', 'Biologia'),
            ('GEO', 'Geografia'),
            ('HIS', 'História'),
            ('ING', 'Inglês'),
            ('FRA', 'Francês'),
            ('FIL', 'Filosofia'),
            ('EDF', 'Educação Física'),
            ('EMC', 'Educação Moral e Cívica'),
            ('EV', 'Educação Visual'),
            ('ET', 'Educação Tecnológica'),
            ('INF', 'Informática'),
            ('MAN', 'Educação Manual e Plástica'),
            ('MUS', 'Educação Musical'),
            ('EST', 'Estudo do Meio'),
        ]
        
        for codigo, nome in disciplinas:
            Disciplina.objects.get_or_create(
                codigo=codigo,
                defaults={'nome': nome, 'carga_horaria_semanal': 4}
            )
        
        self.stdout.write(f'  ✓ {Disciplina.objects.count()} disciplinas criadas')

    def criar_tabela_irt(self):
        """Cria tabela de IRT Angola 2024"""
        self.stdout.write('Criando tabela IRT 2024...')
        
        # Limpar tabela existente
        TabelaIRT.objects.all().delete()
        
        escaloes = [
            (1, 0, 70000, 0, 0),
            (2, 70001, 100000, 10, 7000),
            (3, 100001, 150000, 13, 10000),
            (4, 150001, 200000, 16, 14500),
            (5, 200001, 300000, 18, 18500),
            (6, 300001, 500000, 19, 21500),
            (7, 500001, 1000000, 20, 26500),
            (8, 1000001, 1500000, 21, 36500),
            (9, 1500001, 2000000, 22, 51500),
            (10, 2000001, 999999999, 25, 111500),
        ]
        
        for escalao, limite_inferior, limite_superior, taxa, parcela_abater in escaloes:
            TabelaIRT.objects.create(
                escalao=escalao,
                limite_inferior=limite_inferior,
                limite_superior=limite_superior,
                taxa_percentual=taxa,
                parcela_abater=parcela_abater,
                ano=2024,
                activo=True
            )
        
        self.stdout.write(f'  ✓ {TabelaIRT.objects.count()} escalões IRT criados')

    def criar_departamentos_cargos(self):
        """Cria departamentos e cargos padrão"""
        self.stdout.write('Criando departamentos e cargos...')
        
        departamentos = [
            ('DIR', 'Direcção'),
            ('PED', 'Pedagógico'),
            ('ADM', 'Administrativo'),
            ('FIN', 'Financeiro'),
            ('AUX', 'Auxiliar'),
        ]
        
        for codigo, nome in departamentos:
            Departamento.objects.get_or_create(
                codigo=codigo,
                defaults={'nome': nome}
            )
        
        cargos = [
            ('Director Geral', 'DIR'),
            ('Director Pedagógico', 'DIR'),
            ('Director Administrativo', 'DIR'),
            ('Coordenador', 'PED'),
            ('Professor', 'PED'),
            ('Professor Auxiliar', 'PED'),
            ('Secretário', 'ADM'),
            ('Administrativo', 'ADM'),
            ('Recepcionista', 'ADM'),
            ('Tesoureiro', 'FIN'),
            ('Contabilista', 'FIN'),
            ('Auxiliar de Limpeza', 'AUX'),
            ('Segurança', 'AUX'),
            ('Motorista', 'AUX'),
        ]
        
        for nome, dept_codigo in cargos:
            dept = Departamento.objects.get(codigo=dept_codigo)
            Cargo.objects.get_or_create(
                nome=nome,
                defaults={'departamento': dept}
            )
        
        self.stdout.write(f'  ✓ {Departamento.objects.count()} departamentos e {Cargo.objects.count()} cargos criados')

    def criar_plano_contas(self):
        """Cria plano de contas PGCA Angola"""
        self.stdout.write('Criando plano de contas PGCA...')
        
        # Classes de contas
        classes = [
            (1, 'Meios Fixos e Investimentos', 'D'),
            (2, 'Existências', 'D'),
            (3, 'Terceiros', 'D'),
            (4, 'Meios Monetários', 'D'),
            (5, 'Capital e Reservas', 'C'),
            (6, 'Custos e Perdas', 'D'),
            (7, 'Proveitos e Ganhos', 'C'),
            (8, 'Resultados', 'C'),
        ]
        
        for numero, descricao, natureza in classes:
            ClasseConta.objects.get_or_create(
                numero=numero,
                defaults={'descricao': descricao, 'natureza': natureza}
            )
        
        # Contas principais (simplificado)
        contas = [
            ('1.1', 'Imobilizações Corpóreas', 1),
            ('1.1.1', 'Terrenos', 1),
            ('1.1.2', 'Edifícios e Outras Construções', 1),
            ('1.1.3', 'Equipamento Básico', 1),
            ('1.1.4', 'Equipamento de Transporte', 1),
            ('1.1.5', 'Ferramentas e Utensílios', 1),
            ('1.1.6', 'Equipamento Administrativo', 1),
            ('1.2', 'Imobilizações Incorpóreas', 1),
            ('1.3', 'Investimentos Financeiros', 1),
            
            ('2.1', 'Mercadorias', 2),
            ('2.2', 'Matérias-primas', 2),
            ('2.3', 'Produtos Acabados', 2),
            ('2.4', 'Subprodutos', 2),
            
            ('3.1', 'Clientes', 3),
            ('3.1.1', 'Clientes c/c', 3),
            ('3.2', 'Fornecedores', 3),
            ('3.2.1', 'Fornecedores c/c', 3),
            ('3.3', 'Empréstimos Obtidos', 3),
            ('3.4', 'Estado e Outros Entes Públicos', 3),
            ('3.4.1', 'Imposto sobre o Rendimento', 3),
            ('3.4.2', 'IVA', 3),
            ('3.4.3', 'INSS', 3),
            ('3.5', 'Outros Devedores e Credores', 3),
            
            ('4.1', 'Caixa', 4),
            ('4.1.1', 'Caixa Geral', 4),
            ('4.2', 'Depósitos Bancários', 4),
            ('4.2.1', 'Depósitos à Ordem', 4),
            ('4.2.2', 'Depósitos a Prazo', 4),
            
            ('5.1', 'Capital', 5),
            ('5.2', 'Reservas', 5),
            ('5.3', 'Resultados Transitados', 5),
            ('5.4', 'Resultado Líquido do Exercício', 5),
            
            ('6.1', 'Custo das Mercadorias Vendidas', 6),
            ('6.2', 'Fornecimentos e Serviços de Terceiros', 6),
            ('6.3', 'Gastos com Pessoal', 6),
            ('6.3.1', 'Remunerações', 6),
            ('6.3.2', 'Encargos Sociais', 6),
            ('6.4', 'Amortizações e Depreciações', 6),
            ('6.5', 'Impostos', 6),
            ('6.6', 'Outros Custos e Perdas Operacionais', 6),
            ('6.7', 'Custos e Perdas Financeiras', 6),
            
            ('7.1', 'Vendas', 7),
            ('7.1.1', 'Vendas de Mercadorias', 7),
            ('7.1.2', 'Vendas de Produtos', 7),
            ('7.2', 'Prestação de Serviços', 7),
            ('7.2.1', 'Propinas', 7),
            ('7.2.2', 'Matrículas', 7),
            ('7.2.3', 'Taxas', 7),
            ('7.3', 'Proveitos Suplementares', 7),
            ('7.4', 'Outros Proveitos Operacionais', 7),
            ('7.5', 'Proveitos e Ganhos Financeiros', 7),
            
            ('8.1', 'Resultado Operacional', 8),
            ('8.2', 'Resultado Financeiro', 8),
            ('8.3', 'Resultado Corrente', 8),
            ('8.4', 'Resultado Antes de Impostos', 8),
            ('8.5', 'Resultado Líquido do Exercício', 8),
        ]
        
        for codigo, descricao, classe_num in contas:
            classe = ClasseConta.objects.get(numero=classe_num)
            
            # Determinar nível
            partes = codigo.split('.')
            nivel = len(partes)
            
            # Determinar conta pai
            conta_pai = None
            if nivel > 1:
                codigo_pai = '.'.join(partes[:-1])
                try:
                    conta_pai = PlanoConta.objects.get(codigo=codigo_pai)
                except PlanoConta.DoesNotExist:
                    pass
            
            PlanoConta.objects.get_or_create(
                codigo=codigo,
                defaults={
                    'descricao': descricao,
                    'classe': classe,
                    'nivel': nivel,
                    'conta_pai': conta_pai,
                    'aceita_lancamentos': nivel >= 3,
                    'activa': True
                }
            )
        
        self.stdout.write(f'  ✓ {ClasseConta.objects.count()} classes e {PlanoConta.objects.count()} contas criadas')
