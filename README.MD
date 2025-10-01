# 🚀 Nginx Manager - Interface Web para Gerenciamento do Nginx

Interface web moderna e funcional para gerenciar Nginx como servidor web, proxy reverso e load balancer, com suporte completo a aplicações Docker.

![Status](https://img.shields.io/badge/status-stable-green)
![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-blue)

## 📋 Índice

- [Características](#-características)
- [Requisitos](#-requisitos)
- [Instalação](#-instalação)
- [Uso](#-uso)
- [Funcionalidades](#-funcionalidades)
- [Screenshots](#-screenshots)
- [Troubleshooting](#-troubleshooting)
- [Contribuindo](#-contribuindo)

## ✨ Características

- **Interface Web Moderna**: Dashboard intuitivo e responsivo
- **Proxy Reverso**: Configuração visual de proxy reverso para aplicações
- **Load Balancer**: Balanceamento de carga com múltiplos algoritmos
- **Gerenciamento Docker**: Controle total sobre containers e aplicações
- **Sites Estáticos**: Deploy rápido de sites HTML
- **Visualização de Logs**: Logs em tempo real do Nginx
- **Backup Automático**: Sistema de backup das configurações
- **SSL Ready**: Preparado para Let's Encrypt (quando tiver domínio)

## 🔧 Requisitos

- **Sistema Operacional**: Ubuntu 20.04+ (ou outras distros Debian-based)
- **Privilégios**: Root/sudo access
- **RAM**: Mínimo 2GB
- **Disco**: Mínimo 10GB livre
- **Rede**: Conexão com a internet

### Software que será instalado:

- Nginx
- Docker & Docker Compose
- Python 3.8+
- Flask
- UFW (Firewall)

## 📥 Instalação

### Passo 1: Download dos Arquivos

Faça download dos seguintes arquivos:

1. `nginx_manager.py` - Aplicação principal
2. `install.sh` - Script de instalação
3. `manager.sh` - Script de gerenciamento

```bash
# Criar diretório de trabalho
mkdir -p ~/nginx-manager
cd ~/nginx-manager

# Coloque os arquivos aqui
# nginx_manager.py, install.sh, manager.sh
```

### Passo 2: Preparar Instalação

```bash
# Dar permissão de execução
chmod +x install.sh manager.sh

# Copiar o arquivo principal para /tmp
sudo cp nginx_manager.py /tmp/
```

### Passo 3: Executar Instalação

```bash
# Executar instalador (requer sudo)
sudo bash install.sh
```

A instalação irá:
1. ✅ Atualizar o sistema
2. ✅ Instalar Nginx, Docker, Python e dependências
3. ✅ Configurar estrutura de diretórios
4. ✅ Criar snippets de configuração do Nginx
5. ✅ Configurar firewall (UFW)
6. ✅ Criar serviço systemd
7. ✅ Configurar rede Docker

### Passo 4: Copiar Aplicação e Iniciar

```bash
# Copiar aplicação para o diretório correto
sudo cp nginx_manager.py /opt/nginx-manager/

# Iniciar o serviço
sudo systemctl start nginx-manager

# Habilitar inicialização automática
sudo systemctl enable nginx-manager

# Verificar status
sudo systemctl status nginx-manager
```

### Passo 5: Acessar Interface

Abra seu navegador e acesse:

```
http://SEU_IP:5000
```

Para descobrir seu IP local:
```bash
hostname -I | awk '{print $1}'
```

## 🎮 Uso

### Gerenciamento via CLI

Use o script `manager.sh` para controlar o serviço:

```bash
# Ver ajuda
sudo ./manager.sh

# Iniciar serviço
sudo ./manager.sh start

# Parar serviço
sudo ./manager.sh stop

# Reiniciar
sudo ./manager.sh restart

# Ver logs em tempo real
sudo ./manager.sh logs

# Ver informações do sistema
sudo ./manager.sh info

# Fazer backup
sudo ./manager.sh backup
```

### Comandos Systemd

```bash
# Iniciar
sudo systemctl start nginx-manager

# Parar
sudo systemctl stop nginx-manager

# Reiniciar
sudo systemctl restart nginx-manager

# Status
sudo systemctl status nginx-manager

# Logs
sudo journalctl -u nginx-manager -f

# Habilitar no boot
sudo systemctl enable nginx-manager

# Desabilitar no boot
sudo systemctl disable nginx-manager
```

## 🎯 Funcionalidades

### 1. Dashboard

- Visão geral do sistema
- Status do Nginx e Docker
- Contadores de sites e containers
- Ações rápidas (reload, restart, test)

### 2. Criar Proxy Reverso

**Por IP e Porta:**
```
Nome: minha-app
Porta: 8081
Backend: http://app-container:80
```

**Por Domínio (quando tiver):**
```
Nome: meu-site
Domínio: app.example.com
Backend: http://app-container:80
SSL: ✓ (opcional)
```

### 3. Load Balancer

Configurar balanceamento de carga entre múltiplas instâncias:

```
Nome: app-cluster
Porta: 8080
Algoritmo: Least Connections
Backends:
  - app1:80
  - app2:80
  - app3:80
```

**Algoritmos disponíveis:**
- Round Robin (padrão)
- Least Connections
- IP Hash

### 4. Aplicações Docker

**Templates disponíveis:**

**Nginx Estático:**
```yaml
version: '3.8'
services:
  app:
    image: nginx:alpine
    container_name: minha-app
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro
```

**Node.js:**
```yaml
version: '3.8'
services:
  app:
    image: node:18-alpine
    container_name: minha-app
    networks:
      - nginx-proxy
    volumes:
      - ./app:/app
    command: npm start
```

**Python Flask:**
```yaml
version: '3.8'
services:
  app:
    image: python:3.11-slim
    container_name: minha-app
    networks:
      - nginx-proxy
    volumes:
      - ./app:/app
    command: python app.py
```

### 5. Sites Estáticos

Deploy rápido de sites HTML:

1. Digite o nome do site
2. Escolha a porta
3. Cole ou edite o HTML
4. Clique em "Criar Site Estático"

O site estará acessível em: `http://SEU_IP:PORTA`

### 6. Logs

Visualização em tempo real dos logs:
- Access Log (requisições)
- Error Log (erros)

Funções:
- Atualizar logs
- Limpar logs
- Filtrar por tipo

### 7. Configurações

- Ver informações do sistema
- Backup de configurações
- Gerenciar sites (ativar/desativar/remover)
- Ver nginx.conf

## 📸 Screenshots

### Dashboard
```
┌─────────────────────────────────────┐
│  🚀 Nginx Manager                   │
├─────────────────────────────────────┤
│  Status do Nginx: ● ATIVO           │
│  Containers Docker: 5               │
│  Sites Ativos: 3                    │
├─────────────────────────────────────┤
│  [Recarregar] [Reiniciar] [Testar] │
└─────────────────────────────────────┘
```

### Exemplo de Uso - Proxy Reverso

**Cenário**: Você tem uma aplicação Node.js rodando no Docker na porta 3000

1. Acesse a aba "🌐 Proxy Reverso"
2. Preencha:
   - Nome: `minha-api`
   - Porta: `8081`
   - Backend: `http://nome-container:3000`
3. Clique em "Criar Proxy Reverso"
4. Acesse: `http://SEU_IP:8081`

## 🐛 Troubleshooting

### Erro: "Porta já em uso"

```bash
# Ver o que está usando a porta
sudo netstat -tlnp | grep :5000

# Matar processo
sudo kill -9 PID

# Ou escolher outra porta editando o arquivo
sudo nano /opt/nginx-manager/nginx_manager.py
# Mude app.run(port=5000) para outra porta
```

### Erro: "Permissão negada"

Certifique-se de estar executando com sudo:
```bash
sudo systemctl restart nginx-manager
```

### Nginx não recarrega

```bash
# Testar configuração
sudo nginx -t

# Ver logs
sudo tail -f /var/log/nginx/error.log

# Reiniciar Nginx
sudo systemctl restart nginx
```

### Docker containers não aparecem

```bash
# Verificar se o Docker está rodando
sudo systemctl status docker

# Verificar rede
docker network ls | grep nginx-proxy

# Criar rede se não existir
docker network create nginx-proxy
```

### Interface não carrega

```bash
# Ver logs do serviço
sudo journalctl -u nginx-manager -f

# Verificar se o arquivo existe
ls -la /opt/nginx-manager/nginx_manager.py

# Verificar permissões
sudo chown root:root /opt/nginx-manager/nginx_manager.py
sudo chmod 644 /opt/nginx-manager/nginx_manager.py
```

### Firewall bloqueando acesso

```bash
# Verificar regras
sudo ufw status

# Permitir porta
sudo ufw allow 5000/tcp

# Recarregar firewall
sudo ufw reload
```

## 🔒 Segurança

### Recomendações:

1. **Firewall**: Mantenha o UFW ativo
2. **Acesso Local**: Por padrão, use apenas em rede local
3. **SSH**: Use autenticação por chave
4. **Atualizações**: Mantenha o sistema atualizado
5. **Senhas**: Use senhas fortes para serviços

### Produção:

Para expor à internet:

1. Configure autenticação no Flask
2. Use HTTPS com certificado válido
3. Configure rate limiting
4. Use WAF (Web Application Firewall)
5. Monitore logs regularmente

## 📂 Estrutura de Diretórios

```
/opt/nginx-manager/          # Aplicação principal
├── nginx_manager.py         # Código principal
└── start.sh                 # Script de inicialização

/etc/nginx/
├── sites-available/         # Configurações disponíveis
├── sites-enabled/           # Configurações ativas
├── snippets/                # Snippets reutilizáveis
│   ├── proxy-params.conf
│   └── security-headers.conf
└── nginx.conf               # Configuração principal

~/apps/                      # Aplicações Docker
├── app1/
│   ├── docker-compose.yml
│   └── html/
├── app2/
│   └── docker-compose.yml
└── app3/
    └── docker-compose.yml

~/backups/                   # Backups
└── nginx-20240101_120000.tar.gz

/var/log/nginx/              # Logs do Nginx
├── access.log
├── error.log
├── app1.access.log
└── app1.error.log
```

## 🚀 Próximos Passos (Após Instalar)

### 1. Criar Primeira Aplicação

```bash
# Exemplo: App Nginx estática
mkdir -p ~/apps/meu-site/html
cd ~/apps/meu-site

# Criar HTML
cat > html/index.html <<EOF
<!DOCTYPE html>
<html>
<head><title>Meu Site</title></head>
<body><h1>Olá Mundo!</h1></body>
</html>
EOF

# Criar docker-compose.yml
cat > docker-compose.yml <<EOF
version: '3.8'
services:
  meu-site:
    image: nginx:alpine
    container_name: meu-site
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro
    restart: unless-stopped

networks:
  nginx-proxy:
    external: true
EOF

# Iniciar
docker-compose up -d
```

### 2. Configurar Proxy via Interface

1. Acesse `http://SEU_IP:5000`
2. Vá em "🌐 Proxy Reverso"
3. Configure:
   - Nome: `meu-site`
   - Porta: `8080`
   - Backend: `http://meu-site:80`
4. Acesse: `http://SEU_IP:8080`

### 3. Quando Tiver Domínio

```bash
# 1. Apontar domínio para seu IP público
# 2. Configurar port forwarding no roteador (80, 443)

# 3. Instalar Certbot
sudo apt install certbot python3-certbot-nginx

# 4. Na interface, ao criar proxy:
#    - Marque "Configurar SSL"
#    - Digite seu email
#    - O sistema obterá certificado automaticamente
```

## 🔄 Atualização

Para atualizar o Nginx Manager:

```bash
# 1. Download da nova versão
wget https://seu-repo/nginx_manager.py -O /tmp/nginx_manager.py

# 2. Usar o script manager
sudo ./manager.sh update

# Ou manualmente:
sudo systemctl stop nginx-manager
sudo cp /tmp/nginx_manager.py /opt/nginx-manager/
sudo systemctl start nginx-manager
```

## 🗑️ Desinstalação

```bash
# Usando o script
sudo ./manager.sh uninstall

# Ou manualmente:
sudo systemctl stop nginx-manager
sudo systemctl disable nginx-manager
sudo rm /etc/systemd/system/nginx-manager.service
sudo rm -rf /opt/nginx-manager
sudo systemctl daemon-reload
```

## 📝 Notas Importantes

1. **Backup Regular**: Faça backups frequentes com `sudo ./manager.sh backup`
2. **Testes**: Sempre teste configurações com `sudo nginx -t`
3. **Logs**: Monitore logs regularmente
4. **Segurança**: Mantenha sistema atualizado
5. **Rede Docker**: Todos os containers devem estar na rede `nginx-proxy`

## 🆘 Suporte

### Comandos Úteis

```bash
# Ver todos os containers
docker ps -a

# Ver logs de um container
docker logs nome-container

# Ver configuração Nginx ativa
sudo nginx -T

# Testar conectividade
curl -I http://localhost:8080

# Ver processos do Nginx
ps aux | grep nginx

# Ver portas abertas
sudo netstat -tlnp | grep nginx
```

## 📚 Recursos Adicionais

- [Documentação do Nginx](https://nginx.org/en/docs/)
- [Docker Compose](https://docs.docker.com/compose/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Let's Encrypt](https://letsencrypt.org/)

## 🎓 Exemplos Práticos

### Exemplo 1: WordPress com Proxy

```bash
# 1. Criar aplicação WordPress
mkdir -p ~/apps/wordpress
cd ~/apps/wordpress

cat > docker-compose.yml <<EOF
version: '3.8'
services:
  wordpress:
    image: wordpress:latest
    container_name: wordpress
    networks:
      - nginx-proxy
    environment:
      WORDPRESS_DB_HOST: db
      WORDPRESS_DB_USER: wordpress
      WORDPRESS_DB_PASSWORD: senha123
      WORDPRESS_DB_NAME: wordpress
    volumes:
      - ./wp-content:/var/www/html/wp-content

  db:
    image: mysql:5.7
    container_name: wordpress-db
    networks:
      - nginx-proxy
    environment:
      MYSQL_DATABASE: wordpress
      MYSQL_USER: wordpress
      MYSQL_PASSWORD: senha123
      MYSQL_ROOT_PASSWORD: rootsenha123
    volumes:
      - ./db-data:/var/lib/mysql

networks:
  nginx-proxy:
    external: true
EOF

docker-compose up -d
```

```
# 2. Na interface web:
#    Nome: wordpress
#    Porta: 8080
#    Backend: http://wordpress:80

# 3. Acesse: http://SEU_IP:8080
```

### Exemplo 2: Load Balancer com 3 Apps

```bash
# Criar 3 instâncias da mesma app
mkdir -p ~/apps/app-cluster
cd ~/apps/app-cluster

cat > docker-compose.yml <<EOF
version: '3.8'
services:
  app1:
    image: nginx:alpine
    container_name: app-lb-1
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

  app2:
    image: nginx:alpine
    container_name: app-lb-2
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

  app3:
    image: nginx:alpine
    container_name: app-lb-3
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

networks:
  nginx-proxy:
    external: true
EOF

mkdir html
echo "<h1>App Load Balanced</h1>" > html/index.html

docker-compose up -d
```

```
# Na interface - aba Load Balancer:
Nome: app-cluster
Porta: 8082
Algoritmo: Least Connections
Backends:
  app-lb-1:80
  app-lb-2:80
  app-lb-3:80

# Testar: http://SEU_IP:8082
# Refresh várias vezes para ver load balancer funcionando
```

## 🏆 Boas Práticas

1. **Nomenclatura**: Use nomes descritivos para sites e containers
2. **Portas**: Organize portas (8081-8090 para apps, 9000+ para serviços)
3. **Logs**: Monitore regularmente
4. **Backups**: Automatize backups semanais
5. **Documentação**: Documente suas configurações
6. **Testes**: Sempre teste antes de aplicar em produção
7. **Segurança**: Mantenha senhas seguras e atualizadas

## 📊 Monitoramento

### Ver Métricas

```bash
# CPU e Memória do Nginx
ps aux | grep nginx

# Conexões ativas
netstat -an | grep :80 | grep ESTABLISHED | wc -l

# Tráfego em tempo real
tail -f /var/log/nginx/access.log

# Requisições por minuto
tail -1000 /var/log/nginx/access.log | wc -l
```

## ✅ Checklist Pós-Instalação

- [ ] Interface web acessível
- [ ] Nginx funcionando
- [ ] Docker funcionando
- [ ] Rede nginx-proxy criada
- [ ] Firewall configurado
- [ ] Primeiro proxy criado e testado
- [ ] Backup inicial feito
- [ ] Serviço habilitado no boot

---

**Desenvolvido para simplificar o gerenciamento do Nginx**

**Versão**: 1.0.0  
**Licença**: MIT  
**Suporte**: Comunidade DevOps