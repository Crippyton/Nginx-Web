# ⚡ Guia Rápido - Nginx Manager

## 🚀 Instalação Rápida (5 minutos)

### 1. Preparar Arquivos

```bash
# Criar diretório
mkdir ~/nginx-manager && cd ~/nginx-manager

# Coloque aqui os arquivos:
# - nginx_manager.py
# - install.sh
# - manager.sh
# - README.md (opcional)

# Dar permissões
chmod +x install.sh manager.sh
```

### 2. Instalar

```bash
# Copiar app para /tmp
sudo cp nginx_manager.py /tmp/

# Executar instalador
sudo bash install.sh

# Aguarde 3-5 minutos...
```

### 3. Iniciar

```bash
# Copiar app para local correto
sudo cp nginx_manager.py /opt/nginx-manager/

# Iniciar serviço
sudo systemctl start nginx-manager

# Habilitar no boot
sudo systemctl enable nginx-manager
```

### 4. Acessar

```bash
# Ver seu IP
hostname -I | awk '{print $1}'

# Abrir navegador em:
# http://SEU_IP:5000
```

## 🎯 Primeiros Passos

### Criar Sua Primeira Aplicação

**Opção A: Pela Interface Web**

1. Acesse `http://SEU_IP:5000`
2. Vá em "🐳 Docker Apps"
3. Preencha:
   - Nome: `meu-site`
   - Tipo: `Nginx Estático`
4. Clique em "Criar Aplicação"
5. Clique em "▶️ Iniciar"

**Opção B: Via Terminal**

```bash
# Criar estrutura
mkdir -p ~/apps/meu-site/html
cd ~/apps/meu-site

# Criar conteúdo
cat > html/index.html <<'EOF'
<!DOCTYPE html>
<html>
<head>
    <title>Meu Site</title>
    <style>
        body {
            font-family: Arial;
            text-align: center;
            padding: 50px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
    </style>
</head>
<body>
    <h1>🚀 Meu Primeiro Site!</h1>
    <p>Funcionando com Nginx Manager</p>
</body>
</html>
EOF

# Criar docker-compose
cat > docker-compose.yml <<'EOF'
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

### Configurar Proxy Reverso

1. Na interface, vá em "🌐 Proxy Reverso"
2. Preencha:
   ```
   Nome: meu-site
   Porta: 8080
   Backend: http://meu-site:80
   ```
3. Clique em "Criar Proxy Reverso"
4. Acesse: `http://SEU_IP:8080`

**Pronto! Seu site está no ar! 🎉**

## 📊 Comandos Essenciais

```bash
# Ver status
sudo systemctl status nginx-manager

# Ver logs
sudo journalctl -u nginx-manager -f

# Reiniciar
sudo systemctl restart nginx-manager

# Parar
sudo systemctl stop nginx-manager

# Backup
sudo ./manager.sh backup

# Informações do sistema
sudo ./manager.sh info
```

## 🐳 Exemplos Rápidos de Apps

### App Node.js

```bash
mkdir -p ~/apps/node-app/app && cd ~/apps/node-app

# Criar app
cat > app/index.js <<'EOF'
const http = require('http');
const server = http.createServer((req, res) => {
  res.writeHead(200, {'Content-Type': 'text/html'});
  res.end('<h1>App Node.js funcionando!</h1>');
});
server.listen(3000);
console.log('Server running on port 3000');
EOF

# Criar package.json
cat > app/package.json <<'EOF'
{
  "name": "node-app",
  "version": "1.0.0",
  "main": "index.js",
  "scripts": {
    "start": "node index.js"
  }
}
EOF

# Docker compose
cat > docker-compose.yml <<'EOF'
version: '3.8'
services:
  node-app:
    image: node:18-alpine
    container_name: node-app
    networks:
      - nginx-proxy
    volumes:
      - ./app:/app
    working_dir: /app
    command: npm start
    restart: unless-stopped

networks:
  nginx-proxy:
    external: true
EOF

docker-compose up -d
```

**Configure proxy na interface:**
- Nome: `node-app`
- Porta: `8081`
- Backend: `http://node-app:3000`

### App Python Flask

```bash
mkdir -p ~/apps/flask-app/app && cd ~/apps/flask-app

# Criar app
cat > app/app.py <<'EOF'
from flask import Flask
app = Flask(__name__)

@app.route('/')
def hello():
    return '<h1>App Flask funcionando!</h1>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
EOF

# Requirements
echo "flask" > app/requirements.txt

# Dockerfile
cat > Dockerfile <<'EOF'
FROM python:3.11-slim
WORKDIR /app
COPY app/requirements.txt .
RUN pip install -r requirements.txt
COPY app/ .
CMD ["python", "app.py"]
EOF

# Docker compose
cat > docker-compose.yml <<'EOF'
version: '3.8'
services:
  flask-app:
    build: .
    container_name: flask-app
    networks:
      - nginx-proxy
    restart: unless-stopped

networks:
  nginx-proxy:
    external: true
EOF

docker-compose up -d --build
```

**Configure proxy:**
- Nome: `flask-app`
- Porta: `8082`
- Backend: `http://flask-app:5000`

## ⚖️ Load Balancer Rápido

```bash
# Criar cluster com 3 instâncias
mkdir -p ~/apps/cluster/html && cd ~/apps/cluster

# HTML
cat > html/index.html <<'EOF'
<!DOCTYPE html>
<html>
<head><title>Load Balanced App</title></head>
<body>
    <h1>App Load Balanced</h1>
    <p>Container: <span id="host"></span></p>
    <script>
        fetch('/api/hostname')
            .then(r => r.text())
            .then(data => document.getElementById('host').textContent = data);
    </script>
</body>
</html>
EOF

# Docker compose com 3 instâncias
cat > docker-compose.yml <<'EOF'
version: '3.8'
services:
  app1:
    image: nginx:alpine
    container_name: cluster-1
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

  app2:
    image: nginx:alpine
    container_name: cluster-2
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

  app3:
    image: nginx:alpine
    container_name: cluster-3
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

networks:
  nginx-proxy:
    external: true
EOF

docker-compose up -d
```

**Configure Load Balancer na interface:**
- Nome: `cluster`
- Porta: `8083`
- Algoritmo: `Least Connections`
- Backends:
  ```
  cluster-1:80
  cluster-2:80
  cluster-3:80
  ```

**Testar:**
```bash
# Fazer múltiplas requisições
for i in {1..10}; do
  curl http://SEU_IP:8083
  sleep 0.5
done
```

## 🔍 Verificação Rápida

```bash
# Nginx rodando?
sudo systemctl is-active nginx

# Nginx Manager rodando?
sudo systemctl is-active nginx-manager

# Docker rodando?
sudo systemctl is-active docker

# Quantos containers?
docker ps | wc -l

# Rede existe?
docker network ls | grep nginx-proxy

# Sites ativos?
ls /etc/nginx/sites-enabled/

# Portas abertas?
sudo netstat -tlnp | grep -E ':(80|443|5000|808)'
```

## 🆘 Problemas Comuns

### Interface não abre

```bash
# Verificar serviço
sudo systemctl status nginx-manager

# Ver logs
sudo journalctl -u nginx-manager -n 50

# Reiniciar
sudo systemctl restart nginx-manager

# Verificar porta
sudo netstat -tlnp | grep :5000
```

### Container não aparece no Nginx

```bash
# Container está rodando?
docker ps -a

# Container está na rede correta?
docker inspect nome-container | grep nginx-proxy

# Adicionar à rede
docker network connect nginx-proxy nome-container
```

### Nginx dá erro

```bash
# Testar configuração
sudo nginx -t

# Ver erro específico
sudo tail -f /var/log/nginx/error.log

# Recarregar
sudo systemctl reload nginx
```

### Não consigo acessar de outro computador

```bash
# Firewall permite?
sudo ufw status

# Permitir porta
sudo ufw allow 8080/tcp

# Verificar IP
hostname -I
```

## 📱 Acessar de Outros Dispositivos

### No mesmo WiFi:

1. Pegue o IP do servidor:
   ```bash
   hostname -I | awk '{print $1}'
   # Exemplo: 192.168.1.100
   ```

2. No celular/outro PC, acesse:
   ```
   http://192.168.1.100:5000  (Interface)
   http://192.168.1.100:8080  (Sua app)
   ```

### Configurar hosts locais (opcional):

**Windows** (`C:\Windows\System32\drivers\etc\hosts`):
```
192.168.1.100  nginx.local
192.168.1.100  app1.local
192.168.1.100  app2.local
```

**Linux/Mac** (`/etc/hosts`):
```bash
sudo nano /etc/hosts
# Adicionar:
192.168.1.100  nginx.local
192.168.1.100  app1.local
```

Depois acesse: `http://app1.local:8080`

## 🎨 Templates Prontos

### Landing Page Moderna

```bash
mkdir -p ~/apps/landing/html && cd ~/apps/landing

cat > html/index.html <<'EOF'
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Minha Landing Page</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
        }
        .container {
            text-align: center;
            padding: 40px;
            animation: fadeIn 1s ease;
        }
        h1 {
            font-size: 3em;
            margin-bottom: 20px;
            animation: slideDown 0.8s ease;
        }
        p {
            font-size: 1.2em;
            margin-bottom: 30px;
            opacity: 0.9;
        }
        .btn {
            display: inline-block;
            padding: 15px 40px;
            background: white;
            color: #667eea;
            text-decoration: none;
            border-radius: 50px;
            font-weight: bold;
            transition: transform 0.3s ease;
        }
        .btn:hover {
            transform: translateY(-5px);
        }
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        @keyframes slideDown {
            from { transform: translateY(-50px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Bem-vindo!</h1>
        <p>Sua aplicação está online e funcionando perfeitamente</p>
        <a href="#" class="btn">Começar Agora</a>
    </div>
</body>
</html>
EOF

cat > docker-compose.yml <<'EOF'
version: '3.8'
services:
  landing:
    image: nginx:alpine
    container_name: landing
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

networks:
  nginx-proxy:
    external: true
EOF

docker-compose up -d
```

### Dashboard Admin

```bash
mkdir -p ~/apps/dashboard/html && cd ~/apps/dashboard

cat > html/index.html <<'EOF'
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard Admin</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', sans-serif;
            background: #f5f5f5;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .container {
            max-width: 1200px;
            margin: 20px auto;
            padding: 20px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .card {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }
        .card:hover {
            transform: translateY(-5px);
        }
        .card h3 {
            color: #667eea;
            margin-bottom: 10px;
        }
        .number {
            font-size: 2.5em;
            font-weight: bold;
            color: #333;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Dashboard Administrativo</h1>
    </div>
    <div class="container">
        <div class="grid">
            <div class="card">
                <h3>Usuários</h3>
                <div class="number">1,234</div>
            </div>
            <div class="card">
                <h3>Vendas</h3>
                <div class="number">R$ 45,678</div>
            </div>
            <div class="card">
                <h3>Visitas</h3>
                <div class="number">8,910</div>
            </div>
            <div class="card">
                <h3>Conversões</h3>
                <div class="number">23%</div>
            </div>
        </div>
    </div>
</body>
</html>
EOF

cat > docker-compose.yml <<'EOF'
version: '3.8'
services:
  dashboard:
    image: nginx:alpine
    container_name: dashboard
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro

networks:
  nginx-proxy:
    external: true
EOF

docker-compose up -d
```

## 🔧 Manutenção Rápida

### Backup Diário Automatizado

```bash
# Criar script de backup
sudo tee /usr/local/bin/nginx-backup.sh > /dev/null <<'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d)
BACKUP_DIR="$HOME/backups/daily"
mkdir -p $BACKUP_DIR

# Backup Nginx
tar -czf $BACKUP_DIR/nginx-$DATE.tar.gz /etc/nginx/sites-available /etc/nginx/snippets

# Backup Apps Docker
tar -czf $BACKUP_DIR/apps-$DATE.tar.gz $HOME/apps

# Manter últimos 7 dias
find $BACKUP_DIR -type f -mtime +7 -delete

echo "Backup concluído: $BACKUP_DIR"
EOF

sudo chmod +x /usr/local/bin/nginx-backup.sh

# Adicionar ao cron (diário às 2h)
(crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/nginx-backup.sh") | crontab -
```

### Monitoramento Simples

```bash
# Criar script de status
cat > ~/check-status.sh <<'EOF'
#!/bin/bash

echo "=== STATUS DO SISTEMA ==="
echo ""

# Nginx Manager
echo -n "Nginx Manager: "
systemctl is-active nginx-manager && echo "✅ OK" || echo "❌ ERRO"

# Nginx
echo -n "Nginx: "
systemctl is-active nginx && echo "✅ OK" || echo "❌ ERRO"

# Docker
echo -n "Docker: "
systemctl is-active docker && echo "✅ OK" || echo "❌ ERRO"

# Containers
echo ""
echo "Containers ativos: $(docker ps -q | wc -l)"

# Sites
echo "Sites habilitados: $(ls -1 /etc/nginx/sites-enabled/ | wc -l)"

# Disco
echo ""
echo "=== ESPAÇO EM DISCO ==="
df -h / | tail -1 | awk '{print "Usado: "$3" / "$2" ("$5")"}'

# Memória
echo ""
echo "=== MEMÓRIA ==="
free -h | grep Mem | awk '{print "Usado: "$3" / "$2}'
EOF

chmod +x ~/check-status.sh

# Executar
./check-status.sh
```

### Limpeza de Logs

```bash
# Script de limpeza
sudo tee /usr/local/bin/clean-logs.sh > /dev/null <<'EOF'
#!/bin/bash

echo "Limpando logs antigos..."

# Limpar logs Nginx maiores que 100MB
find /var/log/nginx -type f -size +100M -exec truncate -s 50M {} \;

# Limpar logs Docker
docker system prune -f --volumes

echo "Limpeza concluída!"
EOF

sudo chmod +x /usr/local/bin/clean-logs.sh

# Executar semanalmente
(crontab -l 2>/dev/null; echo "0 3 * * 0 /usr/local/bin/clean-logs.sh") | crontab -
```

## 📈 Métricas e Analytics

### Ver Requisições em Tempo Real

```bash
# Top 10 IPs mais ativos
sudo tail -10000 /var/log/nginx/access.log | awk '{print $1}' | sort | uniq -c | sort -rn | head -10

# Páginas mais acessadas
sudo tail -10000 /var/log/nginx/access.log | awk '{print $7}' | sort | uniq -c | sort -rn | head -10

# Status codes
sudo tail -10000 /var/log/nginx/access.log | awk '{print $9}' | sort | uniq -c | sort -rn

# Bandwidth por hora
sudo tail -10000 /var/log/nginx/access.log | awk '{print $10}' | awk '{s+=$1} END {print s/1024/1024 " MB"}'
```

### Monitor Simples em Python

```bash
mkdir ~/monitor && cd ~/monitor

cat > monitor.py <<'EOF'
#!/usr/bin/env python3
import subprocess
import time
import os

def get_nginx_status():
    result = subprocess.run(['systemctl', 'is-active', 'nginx'], 
                          capture_output=True, text=True)
    return result.stdout.strip() == 'active'

def get_container_count():
    result = subprocess.run(['docker', 'ps', '-q'], 
                          capture_output=True, text=True)
    return len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0

def get_connections():
    result = subprocess.run(['netstat', '-an'], 
                          capture_output=True, text=True)
    return result.stdout.count('ESTABLISHED')

while True:
    os.system('clear')
    print("=" * 50)
    print("  MONITOR DO SISTEMA")
    print("=" * 50)
    print(f"\nNginx: {'✅ Ativo' if get_nginx_status() else '❌ Inativo'}")
    print(f"Containers: {get_container_count()}")
    print(f"Conexões: {get_connections()}")
    print("\nPressione Ctrl+C para sair")
    time.sleep(5)
EOF

chmod +x monitor.py

# Executar
./monitor.py
```

## 🎓 Próximos Níveis

### Nível 1: Básico ✅
- [x] Instalar Nginx Manager
- [x] Criar primeira app
- [x] Configurar proxy reverso

### Nível 2: Intermediário
- [ ] Criar load balancer com 3+ instâncias
- [ ] Configurar site estático com HTML/CSS
- [ ] Usar diferentes portas para apps
- [ ] Configurar logs personalizados

### Nível 3: Avançado
- [ ] Obter domínio e configurar SSL
- [ ] Implementar CI/CD com GitHub Actions
- [ ] Configurar rate limiting
- [ ] Adicionar autenticação HTTP Basic
- [ ] Configurar cache de conteúdo estático

### Nível 4: Expert
- [ ] WAF (ModSecurity)
- [ ] Monitoring com Prometheus + Grafana
- [ ] Fail2ban para proteção
- [ ] Backup automatizado em nuvem
- [ ] Cluster multi-servidor

## 💡 Dicas Pro

1. **Organize suas apps por categoria**
   ```
   ~/apps/
   ├── sites/          # Sites estáticos
   ├── apis/           # APIs REST
   ├── databases/      # Bancos de dados
   └── services/       # Microserviços
   ```

2. **Use variáveis de ambiente**
   ```yaml
   environment:
     - NODE_ENV=production
     - API_KEY=${API_KEY}
   ```

3. **Documente suas apps**
   ```bash
   echo "# Minha App" > ~/apps/minha-app/README.md
   echo "Porta: 8080" >> ~/apps/minha-app/README.md
   echo "URL: http://192.168.1.100:8080" >> ~/apps/minha-app/README.md
   ```

4. **Teste antes de aplicar**
   ```bash
   sudo nginx -t  # Sempre teste!
   ```

5. **Monitore recursos**
   ```bash
   docker stats  # Ver uso de CPU/RAM
   ```

## 🔗 Links Úteis

- **Documentação Completa**: README.md
- **Nginx Docs**: https://nginx.org/en/docs/
- **Docker Hub**: https://hub.docker.com/
- **Nginx Config Generator**: https://www.digitalocean.com/community/tools/nginx

## ✅ Checklist Final

Antes de considerar pronto:

- [ ] Interface web acessível
- [ ] Pelo menos 1 app rodando
- [ ] Proxy reverso funcionando
- [ ] Logs visíveis na interface
- [ ] Backup inicial realizado
- [ ] Serviço habilitado no boot
- [ ] Firewall configurado
- [ ] Documentação das apps criada
- [ ] Testes de acesso de outro dispositivo
- [ ] Script de monitoramento rodando

---

## 🚀 Começar Agora

```bash
# 1. Instalar
sudo bash install.sh

# 2. Copiar app
sudo cp nginx_manager.py /opt/nginx-manager/

# 3. Iniciar
sudo systemctl start nginx-manager
sudo systemctl enable nginx-manager

# 4. Acessar
# http://SEU_IP:5000

# 5. Criar primeira app
# Use a interface web! 😊
```

**Pronto para começar? Vamos lá! 🎉**

---

**Precisa de ajuda?**
- Revise o README.md completo
- Verifique a seção de Troubleshooting
- Execute `./manager.sh info` para diagnóstico

**Boa sorte! 🍀**