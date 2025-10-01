#!/bin/bash

# Nginx Manager CLI - Script de gerenciamento
# Uso: sudo ./manager.sh [comando]

APP_DIR="/opt/nginx-manager"
SERVICE_NAME="nginx-manager"
LOCAL_IP=$(hostname -I | awk '{print $1}')

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para mostrar uso
show_usage() {
    echo -e "${BLUE}========================================"
    echo "  NGINX MANAGER - CLI"
    echo -e "========================================${NC}"
    echo ""
    echo "Uso: sudo ./manager.sh [comando]"
    echo ""
    echo "Comandos disponíveis:"
    echo "  start       - Iniciar o serviço"
    echo "  stop        - Parar o serviço"
    echo "  restart     - Reiniciar o serviço"
    echo "  status      - Ver status do serviço"
    echo "  logs        - Ver logs em tempo real"
    echo "  enable      - Habilitar inicialização automática"
    echo "  disable     - Desabilitar inicialização automática"
    echo "  update      - Atualizar o Nginx Manager"
    echo "  backup      - Fazer backup das configurações"
    echo "  info        - Mostrar informações do sistema"
    echo "  uninstall   - Desinstalar completamente"
    echo ""
}

# Verificar se está rodando como root
check_root() {
    if [ "$EUID" -ne 0 ]; then 
        echo -e "${RED}❌ Este script precisa ser executado como root (sudo)${NC}"
        exit 1
    fi
}

# Status do serviço
service_status() {
    if systemctl is-active --quiet $SERVICE_NAME; then
        echo -e "${GREEN}●${NC} Nginx Manager está ${GREEN}ATIVO${NC}"
    else
        echo -e "${RED}●${NC} Nginx Manager está ${RED}INATIVO${NC}"
    fi
}

# Comandos
case "$1" in
    start)
        check_root
        echo "🚀 Iniciando Nginx Manager..."
        systemctl start $SERVICE_NAME
        sleep 2
        service_status
        echo ""
        echo -e "${GREEN}✅ Serviço iniciado!${NC}"
        echo -e "🌐 Acesse: ${BLUE}http://$LOCAL_IP:5000${NC}"
        ;;
    
    stop)
        check_root
        echo "⏸️  Parando Nginx Manager..."
        systemctl stop $SERVICE_NAME
        sleep 1
        service_status
        echo -e "${YELLOW}✅ Serviço parado!${NC}"
        ;;
    
    restart)
        check_root
        echo "🔄 Reiniciando Nginx Manager..."
        systemctl restart $SERVICE_NAME
        sleep 2
        service_status
        echo -e "${GREEN}✅ Serviço reiniciado!${NC}"
        echo -e "🌐 Acesse: ${BLUE}http://$LOCAL_IP:5000${NC}"
        ;;
    
    status)
        echo "📊 Status do Nginx Manager:"
        echo ""
        service_status
        echo ""
        systemctl status $SERVICE_NAME --no-pager -l
        ;;
    
    logs)
        echo "📋 Logs em tempo real (Ctrl+C para sair):"
        echo ""
        journalctl -u $SERVICE_NAME -f
        ;;
    
    enable)
        check_root
        echo "⚡ Habilitando inicialização automática..."
        systemctl enable $SERVICE_NAME
        echo -e "${GREEN}✅ Nginx Manager irá iniciar automaticamente no boot!${NC}"
        ;;
    
    disable)
        check_root
        echo "⚠️  Desabilitando inicialização automática..."
        systemctl disable $SERVICE_NAME
        echo -e "${YELLOW}✅ Inicialização automática desabilitada!${NC}"
        ;;
    
    update)
        check_root
        echo "📥 Atualizando Nginx Manager..."
        echo ""
        echo "⚠️  Certifique-se de ter o novo nginx_manager.py em /tmp/"
        read -p "Continuar? (s/N) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Ss]$ ]]; then
            systemctl stop $SERVICE_NAME
            if [ -f "/tmp/nginx_manager.py" ]; then
                cp /tmp/nginx_manager.py $APP_DIR/
                echo -e "${GREEN}✅ Arquivo atualizado!${NC}"
                systemctl start $SERVICE_NAME
                sleep 2
                service_status
            else
                echo -e "${RED}❌ Arquivo não encontrado em /tmp/nginx_manager.py${NC}"
            fi
        else
            echo "Atualização cancelada."
        fi
        ;;
    
    backup)
        check_root
        echo "💾 Criando backup..."
        TIMESTAMP=$(date +%Y%m%d_%H%M%S)
        BACKUP_DIR="$HOME/backups/nginx-manager-$TIMESTAMP"
        mkdir -p $BACKUP_DIR
        
        # Backup das configurações Nginx
        cp -r /etc/nginx/sites-available $BACKUP_DIR/
        cp -r /etc/nginx/snippets $BACKUP_DIR/
        cp /etc/nginx/nginx.conf $BACKUP_DIR/
        
        # Backup do app
        cp -r $APP_DIR $BACKUP_DIR/nginx-manager-app
        
        # Criar tarball
        tar -czf "$BACKUP_DIR.tar.gz" -C $(dirname $BACKUP_DIR) $(basename $BACKUP_DIR)
        rm -rf $BACKUP_DIR
        
        echo -e "${GREEN}✅ Backup criado: $BACKUP_DIR.tar.gz${NC}"
        ;;
    
    info)
        echo -e "${BLUE}========================================"
        echo "  INFORMAÇÕES DO SISTEMA"
        echo -e "========================================${NC}"
        echo ""
        echo "🌐 Nginx Manager:"
        service_status
        echo ""
        echo "📍 Endereços de acesso:"
        echo "   Local:  http://localhost:5000"
        echo "   Rede:   http://$LOCAL_IP:5000"
        echo ""
        echo "📁 Diretórios:"
        echo "   App:     $APP_DIR"
        echo "   Nginx:   /etc/nginx"
        echo "   Apps:    $HOME/apps"
        echo "   Backups: $HOME/backups"
        echo ""
        echo "🐳 Docker:"
        DOCKER_RUNNING=$(docker ps -q | wc -l)
        echo "   Containers ativos: $DOCKER_RUNNING"
        echo "   Rede nginx-proxy: $(docker network ls | grep nginx-proxy &>/dev/null && echo 'OK' || echo 'NÃO CRIADA')"
        echo ""
        echo "📊 Nginx:"
        echo "   Status: $(systemctl is-active nginx)"
        echo "   Versão: $(nginx -v 2>&1 | cut -d'/' -f2)"
        echo "   Sites ativos: $(ls -1 /etc/nginx/sites-enabled/ | wc -l)"
        echo ""
        echo "💾 Espaço em disco:"
        df -h / | tail -1 | awk '{print "   Usado: "$3" / "$2" ("$5")"}'
        echo ""
        ;;
    
    uninstall)
        check_root
        echo -e "${RED}⚠️  ATENÇÃO: Isso irá remover o Nginx Manager completamente!${NC}"
        echo "   (Nginx e Docker não serão removidos)"
        echo ""
        read -p "Tem certeza? Digite 'SIM' para confirmar: " -r
        echo
        if [[ $REPLY == "SIM" ]]; then
            echo "🗑️  Removendo Nginx Manager..."
            systemctl stop $SERVICE_NAME 2>/dev/null
            systemctl disable $SERVICE_NAME 2>/dev/null
            rm -f /etc/systemd/system/$SERVICE_NAME.service
            systemctl daemon-reload
            rm -rf $APP_DIR
            ufw delete allow 5000/tcp 2>/dev/null
            echo -e "${GREEN}✅ Nginx Manager removido!${NC}"
        else
            echo "Desinstalação cancelada."
        fi
        ;;
    
    *)
        show_usage
        ;;
esac