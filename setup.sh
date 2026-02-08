#!/bin/bash
# SIGESC - Sistema de Gestão Escolar Angola
# Script de Inicialização

set -e

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                                                               ║"
echo "║   ███████╗██╗ ██████╗ ███████╗███████╗ ██████╗               ║"
echo "║   ██╔════╝██║██╔════╝ ██╔════╝██╔════╝██╔════╝               ║"
echo "║   ███████╗██║██║  ███╗█████╗  ███████╗██║                    ║"
echo "║   ╚════██║██║██║   ██║██╔══╝  ╚════██║██║                    ║"
echo "║   ███████║██║╚██████╔╝███████╗███████║╚██████╗               ║"
echo "║   ╚══════╝╚═╝ ╚═════╝ ╚══════╝╚══════╝ ╚═════╝               ║"
echo "║                                                               ║"
echo "║       Sistema de Gestão Escolar - Angola                     ║"
echo "║                                                               ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Função para exibir mensagens
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar Python
check_python() {
    log_info "Verificando Python..."
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
        log_success "Python $PYTHON_VERSION encontrado"
    else
        log_error "Python 3 não encontrado. Por favor, instale Python 3.11+"
        exit 1
    fi
}

# Verificar PostgreSQL
check_postgres() {
    log_info "Verificando PostgreSQL..."
    if command -v psql &> /dev/null; then
        PSQL_VERSION=$(psql --version 2>&1 | awk '{print $3}')
        log_success "PostgreSQL $PSQL_VERSION encontrado"
    else
        log_warning "PostgreSQL não encontrado localmente. Use Docker ou instale PostgreSQL 15+"
    fi
}

# Criar ambiente virtual
create_venv() {
    log_info "Criando ambiente virtual..."
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        log_success "Ambiente virtual criado"
    else
        log_warning "Ambiente virtual já existe"
    fi
}

# Ativar ambiente virtual
activate_venv() {
    log_info "Ativando ambiente virtual..."
    source venv/bin/activate
    log_success "Ambiente virtual ativado"
}

# Instalar dependências
install_dependencies() {
    log_info "Instalando dependências..."
    pip install --upgrade pip
    pip install -r requirements.txt
    log_success "Dependências instaladas"
}

# Configurar ambiente
setup_env() {
    log_info "Configurando variáveis de ambiente..."
    if [ ! -f ".env" ]; then
        cp .env.example .env
        log_warning "Arquivo .env criado a partir de .env.example"
        log_warning "Por favor, edite o arquivo .env com suas configurações"
    else
        log_success "Arquivo .env já existe"
    fi
}

# Criar banco de dados
create_database() {
    log_info "Criando banco de dados..."
    
    DB_NAME=${DB_NAME:-sigesc_db}
    DB_USER=${DB_USER:-sigesc_user}
    DB_PASSWORD=${DB_PASSWORD:-sigesc_password_2024}
    
    if command -v psql &> /dev/null; then
        sudo -u postgres psql -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';" 2>/dev/null || true
        sudo -u postgres psql -c "CREATE DATABASE $DB_NAME OWNER $DB_USER;" 2>/dev/null || true
        sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;" 2>/dev/null || true
        log_success "Banco de dados configurado"
    else
        log_warning "PostgreSQL não disponível localmente. Configure manualmente ou use Docker."
    fi
}

# Executar migrações
run_migrations() {
    log_info "Executando migrações..."
    python manage.py makemigrations core
    python manage.py makemigrations pedagogico
    python manage.py makemigrations financeiro
    python manage.py makemigrations contabilidade
    python manage.py makemigrations rh
    python manage.py makemigrations api
    python manage.py migrate
    log_success "Migrações executadas"
}

# Popular dados iniciais
populate_data() {
    log_info "Populando dados iniciais de Angola..."
    python manage.py popular_dados_angola
    log_success "Dados de Angola populados"
}

# Criar superusuário
create_superuser() {
    log_info "Criando superusuário..."
    echo -e "${YELLOW}Por favor, forneça os dados do administrador:${NC}"
    python manage.py createsuperuser
    log_success "Superusuário criado"
}

# Coletar arquivos estáticos
collect_static() {
    log_info "Coletando arquivos estáticos..."
    python manage.py collectstatic --noinput
    log_success "Arquivos estáticos coletados"
}

# Iniciar servidor de desenvolvimento
start_server() {
    log_info "Iniciando servidor de desenvolvimento..."
    echo -e "${GREEN}"
    echo "╔═══════════════════════════════════════════════════════════════╗"
    echo "║                                                               ║"
    echo "║   Servidor iniciado em: http://127.0.0.1:8000                ║"
    echo "║   Admin: http://127.0.0.1:8000/admin                         ║"
    echo "║   API: http://127.0.0.1:8000/api/v1/                         ║"
    echo "║                                                               ║"
    echo "║   Pressione Ctrl+C para parar o servidor                     ║"
    echo "║                                                               ║"
    echo "╚═══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    python manage.py runserver
}

# Menu de opções
show_menu() {
    echo -e "${BLUE}Opções de instalação:${NC}"
    echo "1) Instalação completa (recomendado)"
    echo "2) Apenas criar ambiente virtual e instalar dependências"
    echo "3) Apenas executar migrações"
    echo "4) Apenas popular dados de Angola"
    echo "5) Apenas criar superusuário"
    echo "6) Iniciar servidor de desenvolvimento"
    echo "7) Instalação com Docker"
    echo "0) Sair"
    echo ""
    read -p "Escolha uma opção: " choice
    
    case $choice in
        1)
            check_python
            check_postgres
            create_venv
            activate_venv
            install_dependencies
            setup_env
            create_database
            run_migrations
            populate_data
            create_superuser
            collect_static
            start_server
            ;;
        2)
            check_python
            create_venv
            activate_venv
            install_dependencies
            setup_env
            log_success "Ambiente configurado. Execute as migrações manualmente."
            ;;
        3)
            activate_venv
            run_migrations
            ;;
        4)
            activate_venv
            populate_data
            ;;
        5)
            activate_venv
            create_superuser
            ;;
        6)
            activate_venv
            start_server
            ;;
        7)
            log_info "Iniciando com Docker..."
            docker-compose up -d --build
            log_success "Containers iniciados. Acesse http://localhost:8000"
            ;;
        0)
            log_info "Saindo..."
            exit 0
            ;;
        *)
            log_error "Opção inválida"
            show_menu
            ;;
    esac
}

# Executar
show_menu
