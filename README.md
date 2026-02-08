# SIGESC - Sistema de Gestão Escolar

![Angola](https://img.shields.io/badge/Mercado-Angola-red)
![Django](https://img.shields.io/badge/Django-5.0.1-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

Sistema SaaS completo de gestão escolar desenvolvido especificamente para o mercado angolano, com suporte multi-tenant, módulos pedagógico, financeiro, contabilístico e de recursos humanos.

## 📋 Características Principais

### 🎓 Módulo Pedagógico
- Gestão de alunos e matrículas
- Sistema de avaliação angolano (notas 0-20)
- Cálculo automático: MAC (40%) + Prova (60%)
- Classes 1ª a 13ª (Iniciação, Primário, I e II Ciclo)
- Gestão de turmas e disciplinas
- Controlo de presenças
- Pauta trimestral e final
- Registo de ocorrências disciplinares

### 💰 Módulo Financeiro
- Gestão de propinas mensais
- Cálculo automático de multas (atraso)
- Sistema de descontos
- Processamento de pagamentos
- Emissão de recibos
- Controlo de caixa diário
- Contas a receber
- Relatórios financeiros

### 📊 Módulo Contabilístico
- Plano Geral de Contabilidade de Angola (PGCA)
- 8 Classes de contas (X.X.X.XX.XXX)
- Lançamentos em partidas dobradas
- Centros de custo
- Exercícios e períodos fiscais
- Balancete
- Demonstração de Resultados (DRE)
- Balanço Patrimonial
- Razão Analítico
- Livro Diário

### 👥 Módulo de Recursos Humanos
- Gestão de funcionários
- Departamentos e cargos
- Contratos de trabalho
- Folha de pagamento
- **IRT Angola 2024** (10 escalões)
- **INSS** (3% trabalhador + 8% entidade)
- Registo de ponto
- Gestão de férias e faltas
- Recibos de vencimento

## 🇦🇴 Adaptações para Angola

- **Moeda:** Kwanza (AOA/Kz)
- **NIF:** 14 dígitos
- **Telefone:** +244 XXX XXX XXX
- **18 Províncias** com todos os municípios
- **Sistema de notas:** 0-20 (aprovação ≥ 10)
- **Tabela IRT 2024:** 10 escalões (isento até 70.000 Kz)
- **INSS:** 3% trabalhador + 8% entidade patronal
- **Salário Mínimo:** 32.181 Kz
- **PGCA:** Plano Geral de Contabilidade de Angola
- **Idioma:** Português (pt-ao)
- **Timezone:** Africa/Luanda

## 🚀 Instalação

### Pré-requisitos

- Python 3.11+
- PostgreSQL 15+
- Node.js (opcional, para assets)

### 1. Clonar o repositório

```bash
git clone https://github.com/seu-usuario/sigesc.git
cd sigesc
```

### 2. Criar ambiente virtual

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar variáveis de ambiente

```bash
cp .env.example .env
# Editar .env com suas configurações
```

### 5. Criar banco de dados PostgreSQL

```sql
CREATE DATABASE sigesc;
CREATE USER sigesc_user WITH PASSWORD 'sua_senha';
GRANT ALL PRIVILEGES ON DATABASE sigesc TO sigesc_user;
```

### 6. Executar migrações

```bash
python manage.py makemigrations core pedagogico financeiro contabilidade rh api
python manage.py migrate
```

### 7. Popular dados iniciais de Angola

```bash
python manage.py popular_dados_angola
```

### 8. Criar superusuário

```bash
python manage.py createsuperuser
```

### 9. Executar servidor de desenvolvimento

```bash
python manage.py runserver
```

Acesse: http://localhost:8000

## 📁 Estrutura do Projeto

```
escola_saas/
├── apps/
│   ├── core/           # App principal (escola, usuário, config)
│   ├── pedagogico/     # Gestão pedagógica
│   ├── financeiro/     # Gestão financeira
│   ├── contabilidade/  # Contabilidade PGCA
│   ├── rh/             # Recursos humanos
│   └── api/            # API REST
├── config/
│   ├── settings.py     # Configurações Django
│   ├── urls.py         # URLs principais
│   └── wsgi.py         # WSGI
├── templates/          # Templates HTML
│   ├── base/           # Template base
│   ├── components/     # Componentes reutilizáveis
│   ├── core/           # Templates core
│   ├── pedagogico/     # Templates pedagógico
│   ├── financeiro/     # Templates financeiro
│   ├── contabilidade/  # Templates contabilidade
│   └── rh/             # Templates RH
├── static/
│   ├── css/            # Estilos CSS
│   ├── js/             # JavaScript
│   └── img/            # Imagens
├── manage.py
├── requirements.txt
└── README.md
```

## 🔧 Configuração

### Variáveis de Ambiente (.env)

```env
# Django
DEBUG=True
SECRET_KEY=sua-chave-secreta-aqui
ALLOWED_HOSTS=localhost,127.0.0.1

# Banco de Dados PostgreSQL
DATABASE_URL=postgres://sigesc_user:senha@localhost:5432/sigesc

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=seu-email@gmail.com
EMAIL_HOST_PASSWORD=sua-senha-app
EMAIL_USE_TLS=True

# Configurações Angola
DEFAULT_CURRENCY=AOA
DEFAULT_TIMEZONE=Africa/Luanda
DEFAULT_LANGUAGE=pt-ao
```

## 📚 API REST

### Autenticação (JWT)

```bash
# Obter token
POST /api/v1/auth/token/
{
    "username": "usuario",
    "password": "senha"
}

# Usar token
Authorization: Bearer <token>
```

### Endpoints Principais

| Módulo | Endpoint | Descrição |
|--------|----------|-----------|
| Core | `/api/v1/escolas/` | Gestão de escolas |
| Core | `/api/v1/usuarios/` | Gestão de usuários |
| Pedagógico | `/api/v1/alunos/` | Gestão de alunos |
| Pedagógico | `/api/v1/matriculas/` | Matrículas |
| Pedagógico | `/api/v1/notas/` | Lançamento de notas |
| Financeiro | `/api/v1/propinas/` | Propinas |
| Financeiro | `/api/v1/pagamentos/` | Pagamentos |
| Contabilidade | `/api/v1/lancamentos/` | Lançamentos contábeis |
| RH | `/api/v1/funcionarios/` | Funcionários |
| RH | `/api/v1/folhas/` | Folhas de pagamento |

### Dashboards

- `GET /api/v1/dashboard/geral/` - Dashboard geral
- `GET /api/v1/dashboard/pedagogico/` - Dashboard pedagógico
- `GET /api/v1/dashboard/financeiro/` - Dashboard financeiro
- `GET /api/v1/dashboard/rh/` - Dashboard RH

## 🧪 Testes

```bash
# Executar todos os testes
python manage.py test

# Testes específicos
python manage.py test apps.pedagogico
python manage.py test apps.financeiro

# Com cobertura
coverage run --source='.' manage.py test
coverage report
```

## 🚀 Deploy em Produção

### Usando Docker

```dockerfile
# Dockerfile incluído no projeto
docker build -t sigesc .
docker run -p 8000:8000 sigesc
```

### Usando Gunicorn + Nginx

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Configuração Nginx

```nginx
server {
    listen 80;
    server_name sigesc.ao;
    
    location /static/ {
        alias /var/www/sigesc/static/;
    }
    
    location /media/ {
        alias /var/www/sigesc/media/;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📊 Tabela IRT Angola 2024

| Escalão | Rendimento Mensal (Kz) | Taxa | Parcela a Abater (Kz) |
|---------|------------------------|------|----------------------|
| 1 | Até 70.000 | Isento | - |
| 2 | 70.001 - 100.000 | 10% | 7.000 |
| 3 | 100.001 - 150.000 | 13% | 10.000 |
| 4 | 150.001 - 200.000 | 16% | 14.500 |
| 5 | 200.001 - 300.000 | 18% | 18.500 |
| 6 | 300.001 - 500.000 | 19% | 21.500 |
| 7 | 500.001 - 1.000.000 | 20% | 26.500 |
| 8 | 1.000.001 - 1.500.000 | 21% | 36.500 |
| 9 | 1.500.001 - 2.000.000 | 22% | 51.500 |
| 10 | Acima de 2.000.000 | 25% | 111.500 |

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 📞 Suporte

- Email: suporte@sigesc.ao
- Documentação: https://docs.sigesc.ao
- Issues: https://github.com/seu-usuario/sigesc/issues

---

**Desenvolvido com ❤️ para Angola**

© 2024 SIGESC - Sistema de Gestão Escolar
