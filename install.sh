#!/bin/bash

# Script de Instalação do Nginx Manager
# Execute com: sudo bash install.sh

set -e

echo "========================================"
echo "  NGINX MANAGER - Instalação"
echo "========================================"
echo ""

# Verificar se está rodando como root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Este script precisa ser executado como root (sudo)"
    exit 1
fi

echo "✅ Verificando privilégios... OK"

# Detectar IP local
LOCAL_IP=$(hostname -I | awk '{print $1}')
echo "📍 IP Local detectado: $LOCAL_IP"
echo ""

# 1. Atualizar sistema
echo "📦 [1/8] Atualizando sistema..."
apt update -qq
apt upgrade -y -qq

# 2. Instalar dependências
echo "📦 [2/8] Instalando dependências..."
apt install -y -qq nginx python3 python3-pip python3-venv curl git docker.io docker-compose-plugin ufw

# 3. Configurar Docker
echo "🐳 [3/8] Configurando Docker..."
systemctl enable docker
systemctl start docker
usermod -aG docker $SUDO_USER || true

# Criar rede Docker
docker network create nginx-proxy 2>/dev/null || echo "   Rede nginx-proxy já existe"

# 4. Configurar estrutura Nginx
echo "🌐 [4/8] Configurando Nginx..."
mkdir -p /etc/nginx/{sites-available,sites-enabled,snippets}
mkdir -p /var/log/nginx
mkdir -p /var/www/html

# Criar snippets
cat > /etc/nginx/snippets/proxy-params.conf <<'EOF'
proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_set_header X-Forwarded-Proto $scheme;
proxy_buffering off;
proxy_request_buffering off;
proxy_http_version 1.1;
proxy_intercept_errors on;

# WebSocket support
proxy_set_header Upgrade $http_upgrade;
proxy_set_header Connection "upgrade";
EOF

cat > /etc/nginx/snippets/security-headers.conf <<'EOF'
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
EOF

# Otimizar nginx.conf
if ! grep -q "worker_processes auto" /etc/nginx/nginx.conf; then
    echo "   Otimizando nginx.conf..."
    cat > /etc/nginx/nginx.conf <<'EOF'
user www-data;
worker_processes auto;
pid /run/nginx.pid;
include /etc/nginx/modules-enabled/*.conf;

events {
    worker_connections 2048;
    multi_accept on;
    use epoll;
}

http {
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    server_tokens off;
    
    client_max_body_size 100M;

    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    access_log /var/log/nginx/access.log;
    error_log /var/log/nginx/error.log;

    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml text/javascript 
               application/json application/javascript application/xml+rss;

    include /etc/nginx/conf.d/*.conf;
    include /etc/nginx/sites-enabled/*;
}
EOF
fi

# Testar configuração
nginx -t
systemctl enable nginx
systemctl restart nginx

# 5. Criar estrutura de diretórios para apps
echo "📁 [5/8] Criando estrutura de diretórios..."
mkdir -p /home/$SUDO_USER/apps
mkdir -p /home/$SUDO_USER/backups
chown -R $SUDO_USER:$SUDO_USER /home/$SUDO_USER/apps
chown -R $SUDO_USER:$SUDO_USER /home/$SUDO_USER/backups

# 6. Instalar Flask e dependências Python
echo "🐍 [6/8] Configurando ambiente Python..."
pip3 install --break-system-packages --ignore-installed -q flask gunicorn

# 7. Criar diretório da aplicação
APP_DIR="/opt/nginx-manager"
mkdir -p $APP_DIR
cd $APP_DIR

# Baixar ou criar o arquivo nginx_manager.py
echo "📥 [7/8] Instalando Nginx Manager..."
if [ -f "/tmp/nginx_manager.py" ]; then
    cp /tmp/nginx_manager.py $APP_DIR/
else
    echo "   ⚠️  Arquivo nginx_manager.py não encontrado em /tmp/"
    echo "   Por favor, coloque o arquivo nginx_manager.py em $APP_DIR/"
    echo "   Você pode continuar a instalação manualmente depois."
fi

# Criar script de inicialização
cat > $APP_DIR/start.sh <<'EOF'
#!/bin/bash
cd /opt/nginx-manager
python3 nginx_manager.py
EOF

chmod +x $APP_DIR/start.sh

# Criar serviço systemd
cat > /etc/systemd/system/nginx-manager.service <<EOF
[Unit]
Description=Nginx Manager Web Interface
After=network.target nginx.service

[Service]
Type=simple
User=root
WorkingDirectory=$APP_DIR
ExecStart=/usr/bin/python3 $APP_DIR/nginx_manager.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 8. Configurar firewall
echo "🔥 [8/8] Configurando firewall..."
ufw --force enable
ufw allow 22/tcp      # SSH
ufw allow 80/tcp      # HTTP
ufw allow 443/tcp     # HTTPS
ufw allow 5000/tcp    # Nginx Manager
ufw allow 8080:8090/tcp  # Portas para apps
ufw reload

echo ""
echo "========================================"
echo "  ✅ INSTALAÇÃO CONCLUÍDA!"
echo "========================================"
echo ""
echo "📋 Informações:"
echo "   - Nginx Manager instalado em: $APP_DIR"
echo "   - Apps Docker em: /home/$SUDO_USER/apps"
echo "   - Backups em: /home/$SUDO_USER/backups"
echo ""
echo "🚀 Para iniciar o Nginx Manager:"
echo "   sudo systemctl start nginx-manager"
echo "   sudo systemctl enable nginx-manager  # Iniciar no boot"
echo ""
echo "🌐 Acesso via navegador:"
echo "   Local:  http://localhost:5000"
echo "   Rede:   http://$LOCAL_IP:5000"
echo ""
echo "📊 Status dos serviços:"
echo "   - Nginx:         $(systemctl is-active nginx)"
echo "   - Docker:        $(systemctl is-active docker)"
echo ""
echo "⚡ Comandos úteis:"
echo "   sudo systemctl status nginx-manager   # Ver status"
echo "   sudo systemctl restart nginx-manager  # Reiniciar"
echo "   sudo journalctl -u nginx-manager -f   # Ver logs"
echo ""
echo "📝 Próximos passos:"
echo "   1. Copie o arquivo nginx_manager.py para $APP_DIR/"
echo "   2. Execute: sudo systemctl start nginx-manager"
echo "   3. Acesse http://$LOCAL_IP:5000"
echo ""
echo "========================================"
