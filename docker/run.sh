#!/bin/bash
# Script para facilitar o uso do Docker

set -e

# Cores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Função para exibir mensagens
info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar se Docker está instalado
if ! command -v docker &> /dev/null; then
    error "Docker não está instalado!"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    error "Docker Compose não está instalado!"
    exit 1
fi

# Mudar para diretório do projeto
cd "$(dirname "$0")/.."

# Menu de opções
show_menu() {
    echo ""
    echo "=== Controle de Gastos - Docker ==="
    echo ""
    echo "1) Iniciar (Produção)"
    echo "2) Iniciar (Desenvolvimento)"
    echo "3) Parar containers"
    echo "4) Ver logs"
    echo "5) Rebuild containers"
    echo "6) Limpar volumes e dados"
    echo "7) Executar comando no container"
    echo "8) Popular banco com dados de exemplo"
    echo "0) Sair"
    echo ""
}

# Iniciar produção
start_prod() {
    info "Iniciando em modo PRODUÇÃO..."
    cd docker
    docker-compose up -d
    info "Aplicativo rodando em: http://localhost:5000"
}

# Iniciar desenvolvimento
start_dev() {
    info "Iniciando em modo DESENVOLVIMENTO..."
    cd docker
    docker-compose -f docker-compose.dev.yml up -d
    info "Aplicativo rodando em: http://localhost:5001"
}

# Parar containers
stop_containers() {
    info "Parando containers..."
    cd docker
    docker-compose down
    docker-compose -f docker-compose.dev.yml down 2>/dev/null || true
    info "Containers parados!"
}

# Ver logs
view_logs() {
    cd docker
    if [ -f docker-compose.yml ]; then
        docker-compose logs -f
    else
        docker-compose -f docker-compose.dev.yml logs -f
    fi
}

# Rebuild
rebuild() {
    info "Rebuilding containers..."
    cd docker
    docker-compose down
    docker-compose build --no-cache
    docker-compose up -d
    info "Rebuild concluído!"
}

# Limpar volumes
clean_volumes() {
    warn "Isso irá DELETAR todos os dados do banco!"
    read -p "Tem certeza? (y/N): " confirm
    if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
        info "Limpando volumes..."
        cd docker
        docker-compose down -v
        docker-compose -f docker-compose.dev.yml down -v 2>/dev/null || true
        info "Volumes limpos!"
    else
        info "Operação cancelada."
    fi
}

# Executar comando
exec_command() {
    read -p "Digite o comando: " cmd
    cd docker
    docker-compose exec app sh -c "$cmd"
}

# Popular banco
populate_db() {
    info "Populando banco com dados de exemplo..."
    cd docker
    docker-compose exec app python populate_db.py
    info "Banco populado!"
}

# Loop principal
while true; do
    show_menu
    read -p "Escolha uma opção: " choice

    case $choice in
        1) start_prod ;;
        2) start_dev ;;
        3) stop_containers ;;
        4) view_logs ;;
        5) rebuild ;;
        6) clean_volumes ;;
        7) exec_command ;;
        8) populate_db ;;
        0)
            info "Saindo..."
            exit 0
            ;;
        *)
            error "Opção inválida!"
            ;;
    esac

    echo ""
    read -p "Pressione ENTER para continuar..."
done
