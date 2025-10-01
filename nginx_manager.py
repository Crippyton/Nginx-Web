#!/usr/bin/env python3
"""
Nginx Manager - Interface Web para gerenciar Nginx
Autor: Sistema de Gerenciamento DevOps
Versão: 1.0.0
"""

from flask import Flask, render_template_string, request, jsonify, send_file
import subprocess
import json
import os
from datetime import datetime
import re

app = Flask(__name__)

# Configurações
NGINX_SITES_AVAILABLE = '/etc/nginx/sites-available'
NGINX_SITES_ENABLED = '/etc/nginx/sites-enabled'
NGINX_SNIPPETS = '/etc/nginx/snippets'
NGINX_LOGS = '/var/log/nginx'
DOCKER_COMPOSE_DIR = os.path.expanduser('~/apps')

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nginx Manager - Painel de Controle</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        header {
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }

        h1 {
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .status-bar {
            display: flex;
            gap: 20px;
            margin-top: 20px;
        }

        .status-item {
            flex: 1;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }

        .status-item.active {
            border-left-color: #4caf50;
        }

        .status-item.inactive {
            border-left-color: #f44336;
        }

        .status-label {
            font-size: 0.85em;
            color: #666;
            margin-bottom: 5px;
        }

        .status-value {
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
        }

        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }

        .tab {
            padding: 15px 30px;
            background: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1em;
            font-weight: 600;
            color: #667eea;
            transition: all 0.3s ease;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }

        .tab:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        }

        .tab.active {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .content {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            min-height: 500px;
        }

        .tab-content {
            display: none;
        }

        .tab-content.active {
            display: block;
            animation: fadeIn 0.3s ease;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #333;
        }

        input, select, textarea {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 1em;
            transition: border-color 0.3s ease;
        }

        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
        }

        textarea {
            min-height: 150px;
            font-family: 'Courier New', monospace;
        }

        .btn {
            padding: 12px 30px;
            border: none;
            border-radius: 5px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-right: 10px;
        }

        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }

        .btn-success {
            background: #4caf50;
            color: white;
        }

        .btn-danger {
            background: #f44336;
            color: white;
        }

        .btn-warning {
            background: #ff9800;
            color: white;
        }

        .btn-info {
            background: #2196f3;
            color: white;
        }

        .card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 15px;
            border-left: 4px solid #667eea;
        }

        .card h3 {
            color: #333;
            margin-bottom: 10px;
        }

        .card-actions {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }

        .alert {
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            display: none;
        }

        .alert.show {
            display: block;
            animation: slideDown 0.3s ease;
        }

        @keyframes slideDown {
            from { opacity: 0; transform: translateY(-10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .alert-success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }

        .alert-error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }

        .alert-info {
            background: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }

        .log-viewer {
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 20px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            max-height: 400px;
            overflow-y: auto;
        }

        .log-line {
            margin-bottom: 5px;
            padding: 5px;
            border-radius: 3px;
        }

        .log-line:hover {
            background: rgba(255,255,255,0.1);
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }

        .loading.show {
            display: block;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .badge {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 3px;
            font-size: 0.85em;
            font-weight: 600;
            margin-right: 5px;
        }

        .badge-success {
            background: #4caf50;
            color: white;
        }

        .badge-danger {
            background: #f44336;
            color: white;
        }

        .badge-info {
            background: #2196f3;
            color: white;
        }

        .badge-warning {
            background: #ff9800;
            color: white;
        }

        .config-preview {
            background: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            margin-top: 10px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            white-space: pre-wrap;
            max-height: 300px;
            overflow-y: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }

        th {
            background: #f5f5f5;
            font-weight: 600;
            color: #333;
        }

        tr:hover {
            background: #f9f9f9;
        }

        .quick-actions {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }

        .metric {
            flex: 1;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 8px;
            text-align: center;
        }

        .metric-value {
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 5px;
        }

        .metric-label {
            font-size: 0.9em;
            opacity: 0.9;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚀 Nginx Manager</h1>
            <p style="color: #666; margin-top: 10px;">Painel de Controle e Gerenciamento</p>
            
            <div class="status-bar">
                <div class="status-item" id="nginx-status">
                    <div class="status-label">Status do Nginx</div>
                    <div class="status-value">Verificando...</div>
                </div>
                <div class="status-item" id="docker-status">
                    <div class="status-label">Containers Docker</div>
                    <div class="status-value">-</div>
                </div>
                <div class="status-item" id="sites-status">
                    <div class="status-label">Sites Ativos</div>
                    <div class="status-value">-</div>
                </div>
            </div>
        </header>

        <div class="tabs">
            <button class="tab active" onclick="showTab('dashboard')">📊 Dashboard</button>
            <button class="tab" onclick="showTab('proxy')">🌐 Proxy Reverso</button>
            <button class="tab" onclick="showTab('loadbalancer')">⚖️ Load Balancer</button>
            <button class="tab" onclick="showTab('docker')">🐳 Docker Apps</button>
            <button class="tab" onclick="showTab('static')">📄 Sites Estáticos</button>
            <button class="tab" onclick="showTab('logs')">📋 Logs</button>
            <button class="tab" onclick="showTab('config')">⚙️ Configurações</button>
        </div>

        <div class="content">
            <div id="alert" class="alert"></div>
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p style="margin-top: 10px;">Processando...</p>
            </div>

            <!-- Dashboard -->
            <div id="dashboard" class="tab-content active">
                <h2>Dashboard do Sistema</h2>
                
                <div class="quick-actions">
                    <button class="btn btn-success" onclick="nginxAction('reload')">♻️ Recarregar Nginx</button>
                    <button class="btn btn-danger" onclick="nginxAction('restart')">🔄 Reiniciar Nginx</button>
                    <button class="btn btn-info" onclick="nginxAction('test')">✅ Testar Config</button>
                    <button class="btn btn-warning" onclick="refreshDashboard()">🔃 Atualizar</button>
                </div>

                <div class="grid">
                    <div class="metric">
                        <div class="metric-value" id="metric-requests">0</div>
                        <div class="metric-label">Requisições Totais</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value" id="metric-containers">0</div>
                        <div class="metric-label">Containers Ativos</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value" id="metric-sites">0</div>
                        <div class="metric-label">Sites Configurados</div>
                    </div>
                </div>

                <h3 style="margin-top: 30px;">Sites Ativos</h3>
                <div id="active-sites"></div>

                <h3 style="margin-top: 30px;">Containers Docker</h3>
                <div id="docker-containers"></div>
            </div>

            <!-- Proxy Reverso -->
            <div id="proxy" class="tab-content">
                <h2>Criar Proxy Reverso</h2>
                <form onsubmit="createProxy(event)">
                    <div class="form-group">
                        <label>Nome do Site *</label>
                        <input type="text" name="site_name" placeholder="app1, meusite, etc" required>
                    </div>

                    <div class="form-group">
                        <label>Tipo de Servidor</label>
                        <select name="server_type" onchange="toggleServerFields(this.value)">
                            <option value="port">IP:Porta (ex: 192.168.1.100:8081)</option>
                            <option value="domain">Domínio (ex: app1.local)</option>
                        </select>
                    </div>

                    <div class="form-group" id="port-field">
                        <label>Porta de Escuta *</label>
                        <input type="number" name="listen_port" placeholder="8080" value="8080" required>
                    </div>

                    <div class="form-group" id="domain-field" style="display: none;">
                        <label>Domínio *</label>
                        <input type="text" name="server_name" placeholder="app1.local ou app1.example.com">
                    </div>

                    <div class="form-group">
                        <label>Backend (Destino) *</label>
                        <input type="text" name="backend" placeholder="http://app1:80 ou http://192.168.1.50:3000" required>
                    </div>

                    <div class="form-group">
                        <label>
                            <input type="checkbox" name="websocket"> Suporte WebSocket
                        </label>
                    </div>

                    <div class="form-group">
                        <label>
                            <input type="checkbox" name="ssl" id="ssl-checkbox" onchange="toggleSSL()"> Configurar SSL (requer domínio)
                        </label>
                    </div>

                    <div id="ssl-fields" style="display: none;">
                        <div class="form-group">
                            <label>Email para Let's Encrypt</label>
                            <input type="email" name="ssl_email" placeholder="seu@email.com">
                        </div>
                    </div>

                    <button type="submit" class="btn btn-primary">Criar Proxy Reverso</button>
                    <button type="button" class="btn btn-info" onclick="previewProxy()">👁️ Prévia da Config</button>
                </form>

                <div id="proxy-preview" class="config-preview" style="display: none;"></div>
            </div>

            <!-- Load Balancer -->
            <div id="loadbalancer" class="tab-content">
                <h2>Criar Load Balancer</h2>
                <form onsubmit="createLoadBalancer(event)">
                    <div class="form-group">
                        <label>Nome do Load Balancer *</label>
                        <input type="text" name="lb_name" placeholder="app-cluster" required>
                    </div>

                    <div class="form-group">
                        <label>Tipo de Servidor</label>
                        <select name="lb_server_type">
                            <option value="port">IP:Porta</option>
                            <option value="domain">Domínio</option>
                        </select>
                    </div>

                    <div class="form-group">
                        <label>Porta de Escuta</label>
                        <input type="number" name="lb_port" value="8080">
                    </div>

                    <div class="form-group">
                        <label>Algoritmo de Balanceamento</label>
                        <select name="lb_method">
                            <option value="round_robin">Round Robin (padrão)</option>
                            <option value="least_conn">Least Connections</option>
                            <option value="ip_hash">IP Hash</option>
                        </select>
                    </div>

                    <div class="form-group">
                        <label>Backends (um por linha) *</label>
                        <textarea name="lb_backends" placeholder="app1:80&#10;app2:80&#10;app3:80" required></textarea>
                        <small style="color: #666;">Formato: host:porta (ex: app1:80)</small>
                    </div>

                    <div class="form-group">
                        <label>Health Check</label>
                        <input type="text" name="health_check" placeholder="/health" value="/health">
                    </div>

                    <button type="submit" class="btn btn-primary">Criar Load Balancer</button>
                </form>
            </div>

            <!-- Docker Apps -->
            <div id="docker" class="tab-content">
                <h2>Gerenciar Aplicações Docker</h2>
                
                <div class="card">
                    <h3>Nova Aplicação Docker</h3>
                    <form onsubmit="createDockerApp(event)">
                        <div class="form-group">
                            <label>Nome da Aplicação *</label>
                            <input type="text" name="app_name" placeholder="minha-app" required>
                        </div>

                        <div class="form-group">
                            <label>Tipo de Aplicação</label>
                            <select name="app_type" onchange="showDockerTemplate(this.value)">
                                <option value="nginx">Nginx Estático</option>
                                <option value="node">Node.js</option>
                                <option value="python">Python Flask</option>
                                <option value="custom">Docker Compose Customizado</option>
                            </select>
                        </div>

                        <div class="form-group" id="docker-compose-field">
                            <label>Docker Compose</label>
                            <textarea name="docker_compose" id="docker-compose-content" rows="15"></textarea>
                        </div>

                        <button type="submit" class="btn btn-primary">Criar Aplicação</button>
                        <button type="button" class="btn btn-success" onclick="startDockerApp()">▶️ Iniciar</button>
                    </form>
                </div>

                <h3 style="margin-top: 30px;">Aplicações Existentes</h3>
                <div id="docker-apps-list"></div>
            </div>

            <!-- Sites Estáticos -->
            <div id="static" class="tab-content">
                <h2>Sites Estáticos</h2>
                
                <div class="card">
                    <h3>Criar Novo Site Estático</h3>
                    <form onsubmit="createStaticSite(event)">
                        <div class="form-group">
                            <label>Nome do Site *</label>
                            <input type="text" name="static_name" placeholder="meu-site" required>
                        </div>

                        <div class="form-group">
                            <label>Porta</label>
                            <input type="number" name="static_port" value="8080">
                        </div>

                        <div class="form-group">
                            <label>Conteúdo HTML Inicial</label>
                            <textarea name="static_content" rows="10"><!DOCTYPE html>
<html>
<head>
    <title>Meu Site</title>
</head>
<body>
    <h1>Bem-vindo!</h1>
</body>
</html></textarea>
                        </div>

                        <button type="submit" class="btn btn-primary">Criar Site Estático</button>
                    </form>
                </div>

                <h3 style="margin-top: 30px;">Sites Existentes</h3>
                <div id="static-sites-list"></div>
            </div>

            <!-- Logs -->
            <div id="logs" class="tab-content">
                <h2>Visualizar Logs</h2>
                
                <div class="form-group">
                    <label>Selecionar Log</label>
                    <select id="log-select" onchange="loadLog(this.value)">
                        <option value="access">Access Log</option>
                        <option value="error">Error Log</option>
                    </select>
                </div>

                <div class="form-group">
                    <button class="btn btn-info" onclick="loadLog(document.getElementById('log-select').value)">🔄 Atualizar</button>
                    <button class="btn btn-warning" onclick="clearLog()">🗑️ Limpar Log</button>
                </div>

                <div class="log-viewer" id="log-content">
                    <div>Carregando logs...</div>
                </div>
            </div>

            <!-- Configurações -->
            <div id="config" class="tab-content">
                <h2>Configurações do Sistema</h2>
                
                <div class="card">
                    <h3>Informações do Sistema</h3>
                    <table>
                        <tr>
                            <td><strong>Versão do Nginx:</strong></td>
                            <td id="nginx-version">-</td>
                        </tr>
                        <tr>
                            <td><strong>Diretório de Sites:</strong></td>
                            <td>/etc/nginx/sites-available</td>
                        </tr>
                        <tr>
                            <td><strong>Diretório de Logs:</strong></td>
                            <td>/var/log/nginx</td>
                        </tr>
                        <tr>
                            <td><strong>Docker Apps:</strong></td>
                            <td id="docker-dir">-</td>
                        </tr>
                    </table>
                </div>

                <div class="card">
                    <h3>Ações de Manutenção</h3>
                    <button class="btn btn-warning" onclick="backupConfig()">💾 Backup Configurações</button>
                    <button class="btn btn-info" onclick="viewNginxConf()">📄 Ver nginx.conf</button>
                    <button class="btn btn-danger" onclick="if(confirm('Tem certeza?')) removeAllSites()">🗑️ Remover Todos os Sites</button>
                </div>

                <div class="card">
                    <h3>Sites Configurados</h3>
                    <div id="all-sites-list"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Funções de UI
        function showTab(tabName) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            
            event.target.classList.add('active');
            document.getElementById(tabName).classList.add('active');
            
            if (tabName === 'dashboard') refreshDashboard();
            if (tabName === 'docker') loadDockerApps();
            if (tabName === 'static') loadStaticSites();
            if (tabName === 'config') loadSystemInfo();
        }

        function showAlert(message, type = 'success') {
            const alert = document.getElementById('alert');
            alert.className = `alert alert-${type} show`;
            alert.textContent = message;
            setTimeout(() => alert.classList.remove('show'), 5000);
        }

        function showLoading() {
            document.getElementById('loading').classList.add('show');
        }

        function hideLoading() {
            document.getElementById('loading').classList.remove('show');
        }

        function toggleServerFields(type) {
            document.getElementById('port-field').style.display = type === 'port' ? 'block' : 'none';
            document.getElementById('domain-field').style.display = type === 'domain' ? 'block' : 'none';
        }

        function toggleSSL() {
            const checked = document.getElementById('ssl-checkbox').checked;
            document.getElementById('ssl-fields').style.display = checked ? 'block' : 'none';
        }

        // API Calls
        async function apiCall(endpoint, method = 'GET', data = null) {
            try {
                showLoading();
                const options = {
                    method,
                    headers: {'Content-Type': 'application/json'}
                };
                if (data) options.body = JSON.stringify(data);
                
                const response = await fetch(endpoint, options);
                const result = await response.json();
                hideLoading();
                return result;
            } catch (error) {
                hideLoading();
                showAlert('Erro: ' + error.message, 'error');
                return {success: false, error: error.message};
            }
        }

        // Dashboard
        async function refreshDashboard() {
            const status = await apiCall('/api/status');
            if (status.success) {
                updateStatusBar(status.data);
                loadActiveSites();
                loadDockerContainers();
            }
        }

        function updateStatusBar(data) {
            const nginxStatus = document.getElementById('nginx-status');
            nginxStatus.classList.remove('active', 'inactive');
            nginxStatus.classList.add(data.nginx_running ? 'active' : 'inactive');
            nginxStatus.querySelector('.status-value').textContent = 
                data.nginx_running ? 'Ativo' : 'Inativo';

            document.getElementById('docker-status').querySelector('.status-value').textContent = 
                data.docker_containers || '0';
            
            document.getElementById('sites-status').querySelector('.status-value').textContent = 
                data.active_sites || '0';

            document.getElementById('metric-containers').textContent = data.docker_containers || '0';
            document.getElementById('metric-sites').textContent = data.active_sites || '0';
        }

        async function loadActiveSites() {
            const result = await apiCall('/api/sites/list');
            if (result.success) {
                const container = document.getElementById('active-sites');
                container.innerHTML = result.data.map(site => `
                    <div class="card">
                        <h3>${site.name} <span class="badge badge-success">Ativo</span></h3>
                        <p><strong>Backend:</strong> ${site.backend || 'N/A'}</p>
                        <p><strong>Porta:</strong> ${site.port || 'N/A'}</p>
                        <div class="card-actions">
                            <button class="btn btn-danger" onclick="deleteSite('${site.name}')">🗑️ Remover</button>
                            <button class="btn btn-info" onclick="viewSiteConfig('${site.name}')">👁️ Ver Config</button>
                        </div>
                    </div>
                `).join('');
            }
        }

        async function loadDockerContainers() {
            const result = await apiCall('/api/docker/list');
            if (result.success) {
                const container = document.getElementById('docker-containers');
                container.innerHTML = result.data.map(c => `
                    <div class="card">
                        <h3>${c.name} <span class="badge ${c.status === 'running' ? 'badge-success' : 'badge-danger'}">${c.status}</span></h3>
                        <p><strong>Imagem:</strong> ${c.image}</p>
                        <div class="card-actions">
                            <button class="btn btn-success" onclick="dockerAction('${c.name}', 'start')">▶️ Start</button>
                            <button class="btn btn-warning" onclick="dockerAction('${c.name}', 'stop')">⏸️ Stop</button>
                            <button class="btn btn-danger" onclick="dockerAction('${c.name}', 'remove')">🗑️ Remove</button>
                        </div>
                    </div>
                `).join('');
            }
        }

        // Nginx Actions
        async function nginxAction(action) {
            const result = await apiCall('/api/nginx/' + action, 'POST');
            if (result.success) {
                showAlert(result.message, 'success');
                refreshDashboard();
            } else {
                showAlert(result.error, 'error');
            }
        }

        // Proxy Reverso
        async function createProxy(event) {
            event.preventDefault();
            const formData = new FormData(event.target);
            const data = Object.fromEntries(formData);
            
            const result = await apiCall('/api/proxy/create', 'POST', data);
            if (result.success) {
                showAlert('Proxy reverso criado com sucesso!', 'success');
                event.target.reset();
                refreshDashboard();
            } else {
                showAlert(result.error, 'error');
            }
        }

        function previewProxy() {
            const form = document.querySelector('#proxy form');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData);
            
            // Gerar prévia da configuração
            let config = `server {\n`;
            config += `    listen ${data.listen_port || '80'};\n`;
            config += `    server_name ${data.server_name || '_'};\n\n`;
            config += `    access_log /var/log/nginx/${data.site_name}.access.log;\n`;
            config += `    error_log /var/log/nginx/${data.site_name}.error.log;\n\n`;
            config += `    location / {\n`;
            config += `        proxy_pass ${data.backend};\n`;
            config += `        include snippets/proxy-params.conf;\n`;
            if (data.websocket) {
                config += `        proxy_set_header Upgrade $http_upgrade;\n`;
                config += `        proxy_set_header Connection "upgrade";\n`;
            }
            config += `    }\n`;
            config += `}\n`;
            
            const preview = document.getElementById('proxy-preview');
            preview.textContent = config;
            preview.style.display = 'block';
        }

        // Load Balancer
        async function createLoadBalancer(event) {
            event.preventDefault();
            const formData = new FormData(event.target);
            const data = Object.fromEntries(formData);
            
            const result = await apiCall('/api/loadbalancer/create', 'POST', data);
            if (result.success) {
                showAlert('Load balancer criado com sucesso!', 'success');
                event.target.reset();
                refreshDashboard();
            } else {
                showAlert(result.error, 'error');
            }
        }

        // Docker Apps
        async function createDockerApp(event) {
            event.preventDefault();
            const formData = new FormData(event.target);
            const data = Object.fromEntries(formData);
            
            const result = await apiCall('/api/docker/create', 'POST', data);
            if (result.success) {
                showAlert('Aplicação Docker criada com sucesso!', 'success');
                event.target.reset();
                loadDockerApps();
            } else {
                showAlert(result.error, 'error');
            }
        }

        function showDockerTemplate(type) {
            const templates = {
                nginx: `version: '3.8'
services:
  app:
    image: nginx:alpine
    container_name: \${APP_NAME}
    networks:
      - nginx-proxy
    volumes:
      - ./html:/usr/share/nginx/html:ro
    restart: unless-stopped

networks:
  nginx-proxy:
    external: true`,
                node: `version: '3.8'
services:
  app:
    image: node:18-alpine
    container_name: \${APP_NAME}
    networks:
      - nginx-proxy
    volumes:
      - ./app:/app
    working_dir: /app
    command: npm start
    restart: unless-stopped

networks:
  nginx-proxy:
    external: true`,
                python: `version: '3.8'
services:
  app:
    image: python:3.11-slim
    container_name: \${APP_NAME}
    networks:
      - nginx-proxy
    volumes:
      - ./app:/app
    working_dir: /app
    command: python app.py
    restart: unless-stopped

networks:
  nginx-proxy:
    external: true`,
                custom: ``
            };
            
            document.getElementById('docker-compose-content').value = templates[type];
        }

        async function loadDockerApps() {
            const result = await apiCall('/api/docker/apps');
            if (result.success) {
                const container = document.getElementById('docker-apps-list');
                container.innerHTML = result.data.map(app => `
                    <div class="card">
                        <h3>${app.name}</h3>
                        <p><strong>Status:</strong> ${app.status}</p>
                        <div class="card-actions">
                            <button class="btn btn-success" onclick="dockerAppAction('${app.name}', 'up')">▶️ Up</button>
                            <button class="btn btn-warning" onclick="dockerAppAction('${app.name}', 'down')">⏸️ Down</button>
                            <button class="btn btn-info" onclick="dockerAppAction('${app.name}', 'restart')">🔄 Restart</button>
                            <button class="btn btn-danger" onclick="dockerAppAction('${app.name}', 'remove')">🗑️ Remove</button>
                        </div>
                    </div>
                `).join('');
            }
        }

        async function dockerAppAction(appName, action) {
            const result = await apiCall(`/api/docker/app/${appName}/${action}`, 'POST');
            if (result.success) {
                showAlert(result.message, 'success');
                loadDockerApps();
            } else {
                showAlert(result.error, 'error');
            }
        }

        async function dockerAction(containerName, action) {
            const result = await apiCall(`/api/docker/container/${containerName}/${action}`, 'POST');
            if (result.success) {
                showAlert(result.message, 'success');
                loadDockerContainers();
            } else {
                showAlert(result.error, 'error');
            }
        }

        // Sites Estáticos
        async function createStaticSite(event) {
            event.preventDefault();
            const formData = new FormData(event.target);
            const data = Object.fromEntries(formData);
            
            const result = await apiCall('/api/static/create', 'POST', data);
            if (result.success) {
                showAlert('Site estático criado com sucesso!', 'success');
                event.target.reset();
                loadStaticSites();
            } else {
                showAlert(result.error, 'error');
            }
        }

        async function loadStaticSites() {
            const result = await apiCall('/api/static/list');
            if (result.success) {
                const container = document.getElementById('static-sites-list');
                container.innerHTML = result.data.map(site => `
                    <div class="card">
                        <h3>${site.name}</h3>
                        <p><strong>Porta:</strong> ${site.port}</p>
                        <p><strong>Path:</strong> ${site.path}</p>
                        <div class="card-actions">
                            <button class="btn btn-info" onclick="editStaticSite('${site.name}')">✏️ Editar</button>
                            <button class="btn btn-danger" onclick="deleteStaticSite('${site.name}')">🗑️ Remover</button>
                        </div>
                    </div>
                `).join('');
            }
        }

        async function deleteStaticSite(name) {
            if (!confirm(`Remover site ${name}?`)) return;
            const result = await apiCall(`/api/static/delete/${name}`, 'DELETE');
            if (result.success) {
                showAlert('Site removido com sucesso!', 'success');
                loadStaticSites();
            } else {
                showAlert(result.error, 'error');
            }
        }

        // Logs
        async function loadLog(type) {
            const result = await apiCall(`/api/logs/${type}`);
            if (result.success) {
                const logContent = document.getElementById('log-content');
                logContent.innerHTML = result.data.lines.map(line => 
                    `<div class="log-line">${line}</div>`
                ).join('');
            }
        }

        async function clearLog() {
            if (!confirm('Limpar todos os logs?')) return;
            const result = await apiCall('/api/logs/clear', 'POST');
            if (result.success) {
                showAlert('Logs limpos com sucesso!', 'success');
                loadLog('access');
            }
        }

        // Configurações
        async function loadSystemInfo() {
            const result = await apiCall('/api/system/info');
            if (result.success) {
                document.getElementById('nginx-version').textContent = result.data.nginx_version;
                document.getElementById('docker-dir').textContent = result.data.docker_dir;
                loadAllSites();
            }
        }

        async function loadAllSites() {
            const result = await apiCall('/api/sites/all');
            if (result.success) {
                const container = document.getElementById('all-sites-list');
                container.innerHTML = `
                    <table>
                        <thead>
                            <tr>
                                <th>Nome</th>
                                <th>Status</th>
                                <th>Ações</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${result.data.map(site => `
                                <tr>
                                    <td>${site.name}</td>
                                    <td><span class="badge ${site.enabled ? 'badge-success' : 'badge-danger'}">${site.enabled ? 'Ativo' : 'Inativo'}</span></td>
                                    <td>
                                        <button class="btn btn-info" onclick="toggleSite('${site.name}', ${!site.enabled})">
                                            ${site.enabled ? '⏸️ Desativar' : '▶️ Ativar'}
                                        </button>
                                        <button class="btn btn-danger" onclick="deleteSite('${site.name}')">🗑️ Remover</button>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            }
        }

        async function toggleSite(name, enable) {
            const action = enable ? 'enable' : 'disable';
            const result = await apiCall(`/api/sites/${action}/${name}`, 'POST');
            if (result.success) {
                showAlert(result.message, 'success');
                loadAllSites();
                refreshDashboard();
            } else {
                showAlert(result.error, 'error');
            }
        }

        async function deleteSite(name) {
            if (!confirm(`Remover site ${name}?`)) return;
            const result = await apiCall(`/api/sites/delete/${name}`, 'DELETE');
            if (result.success) {
                showAlert('Site removido com sucesso!', 'success');
                loadAllSites();
                refreshDashboard();
            } else {
                showAlert(result.error, 'error');
            }
        }

        async function viewSiteConfig(name) {
            const result = await apiCall(`/api/sites/config/${name}`);
            if (result.success) {
                alert(result.data.config);
            }
        }

        async function backupConfig() {
            const result = await apiCall('/api/backup', 'POST');
            if (result.success) {
                showAlert('Backup criado: ' + result.data.backup_file, 'success');
            } else {
                showAlert(result.error, 'error');
            }
        }

        async function viewNginxConf() {
            const result = await apiCall('/api/nginx/config');
            if (result.success) {
                const win = window.open('', '_blank');
                win.document.write(`<pre>${result.data.config}</pre>`);
            }
        }

        // Inicializar
        document.addEventListener('DOMContentLoaded', () => {
            refreshDashboard();
            showDockerTemplate('nginx');
        });
    </script>
</body>
</html>
'''

# ==================== ROTAS API ====================

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/status')
def api_status():
    """Retorna status geral do sistema"""
    try:
        nginx_running = subprocess.run(['systemctl', 'is-active', 'nginx'],
                                       capture_output=True, text=True).stdout.strip() == 'active'
        docker_count = subprocess.run(['docker', 'ps', '-q'],
                                      capture_output=True, text=True).stdout.strip()
        docker_containers = len(docker_count.split('\n')) if docker_count else 0
        active_sites = len([f for f in os.listdir(NGINX_SITES_ENABLED)
                            if os.path.islink(os.path.join(NGINX_SITES_ENABLED, f))])
        return jsonify({
            'success': True,
            'data': {
                'nginx_running': nginx_running,
                'docker_containers': docker_containers,
                'active_sites': active_sites
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/nginx/<action>', methods=['POST'])
def nginx_action(action):
    """Ações do Nginx: reload, restart, test"""
    try:
        if action == 'test':
            result = subprocess.run(['nginx', '-t'], capture_output=True, text=True)
            return jsonify({
                'success': result.returncode == 0,
                'message': result.stderr if result.returncode == 0 else 'Erro na configuração',
                'output': result.stderr
            })
        elif action in ['reload', 'restart']:
            subprocess.run(['systemctl', action, 'nginx'], check=True)
            return jsonify({'success': True, 'message': f'Nginx {action} executado com sucesso'})
        else:
            return jsonify({'success': False, 'error': 'Ação inválida'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# ------------------ PROXY REVERSO ------------------
@app.route('/api/proxy/create', methods=['POST'])
def create_proxy():
    """Criar configuração de proxy reverso"""
    try:
        data = request.get_json(force=True, silent=True) or request.form
        site_name = data.get('site_name')
        server_type = data.get('server_type', 'port')
        listen_port = data.get('listen_port', '8080')
        server_name = data.get('server_name', '_')
        backend = data.get('backend')
        websocket = data.get('websocket') in ['on', 'true', True]
        ssl = data.get('ssl') in ['on', 'true', True]
        ssl_email = data.get('ssl_email', '')

        if not site_name or not backend:
            return jsonify({'success': False, 'error': 'Nome e backend são obrigatórios'})

        config = f"""server {{
    listen {listen_port if server_type == 'port' else '80'};
    server_name {server_name if server_type == 'domain' else '_'};

    access_log /var/log/nginx/{site_name}.access.log;
    error_log /var/log/nginx/{site_name}.error.log;

    location / {{
        proxy_pass {backend};
        include snippets/proxy-params.conf;
        include snippets/security-headers.conf;
"""
        if websocket:
            config += """        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
"""
        config += """    }

    location /health {
        access_log off;
        return 200 "OK\\n";
        add_header Content-Type text/plain;
    }
}
"""

        config_file = os.path.join(NGINX_SITES_AVAILABLE, site_name)
        with open(config_file, 'w') as f:
            f.write(config)

        enabled_link = os.path.join(NGINX_SITES_ENABLED, site_name)
        if not os.path.exists(enabled_link):
            os.symlink(config_file, enabled_link)

        test_result = subprocess.run(['nginx', '-t'], capture_output=True, text=True)
        if test_result.returncode == 0:
            subprocess.run(['systemctl', 'reload', 'nginx'])
            return jsonify({'success': True, 'message': f'Proxy reverso {site_name} criado com sucesso!'})
        else:
            os.remove(config_file)
            if os.path.exists(enabled_link):
                os.remove(enabled_link)
            return jsonify({'success': False, 'error': f'Erro na configuração: {test_result.stderr}'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# ------------------ LOAD BALANCER ------------------
@app.route('/api/loadbalancer/create', methods=['POST'])
def create_loadbalancer():
    """Criar configuração de load balancer"""
    try:
        data = request.get_json(force=True, silent=True) or request.form
        lb_name = data.get('lb_name')
        lb_port = data.get('lb_port', '8080')
        lb_method = data.get('lb_method', 'round_robin')
        backends = data.get('lb_backends', '').strip().split('\n')
        health_check = data.get('health_check', '/health')

        if not lb_name or not backends:
            return jsonify({'success': False, 'error': 'Nome e backends são obrigatórios'})

        method_directive = ''
        if lb_method == 'least_conn':
            method_directive = '    least_conn;'
        elif lb_method == 'ip_hash':
            method_directive = '    ip_hash;'

        backend_servers = '\n'.join([f"    server {b.strip()} max_fails=3 fail_timeout=30s;" for b in backends if b.strip()])

        config = f"""upstream {lb_name}_backend {{
{method_directive}
{backend_servers}
}}

server {{
    listen {lb_port};
    server_name _;

    access_log /var/log/nginx/{lb_name}.access.log;
    error_log /var/log/nginx/{lb_name}.error.log;

    location / {{
        proxy_pass http://{lb_name}_backend;
        include snippets/proxy-params.conf;
        include snippets/security-headers.conf;
        proxy_next_upstream error timeout invalid_header http_500 http_502 http_503;
        proxy_connect_timeout 5s;
    }}

    location {health_check} {{
        access_log off;
        return 200 "Load Balancer OK\\n";
        add_header Content-Type text/plain;
    }}
}}
"""

        config_file = os.path.join(NGINX_SITES_AVAILABLE, lb_name)
        with open(config_file, 'w') as f:
            f.write(config)

        enabled_link = os.path.join(NGINX_SITES_ENABLED, lb_name)
        if not os.path.exists(enabled_link):
            os.symlink(config_file, enabled_link)

        test_result = subprocess.run(['nginx', '-t'], capture_output=True, text=True)
        if test_result.returncode == 0:
            subprocess.run(['systemctl', 'reload', 'nginx'])
            return jsonify({'success': True, 'message': f'Load balancer {lb_name} criado com sucesso!'})
        else:
            os.remove(config_file)
            if os.path.exists(enabled_link):
                os.remove(enabled_link)
            return jsonify({'success': False, 'error': f'Erro na configuração: {test_result.stderr}'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# ------------------ DOCKER ------------------
@app.route('/api/docker/create', methods=['POST'])
def create_docker_app():
    """Criar nova aplicação Docker"""
    try:
        data = request.get_json(force=True, silent=True) or request.form
        app_name = data.get('app_name')
        docker_compose = data.get('docker_compose')

        if not app_name or not docker_compose:
            return jsonify({'success': False, 'error': 'Nome e docker-compose são obrigatórios'})

        app_dir = os.path.join(DOCKER_COMPOSE_DIR, app_name)
        os.makedirs(app_dir, exist_ok=True)
        os.makedirs(os.path.join(app_dir, 'html'), exist_ok=True)

        docker_compose = docker_compose.replace('${APP_NAME}', app_name)
        with open(os.path.join(app_dir, 'docker-compose.yml'), 'w') as f:
            f.write(docker_compose)

        if 'nginx:alpine' in docker_compose:
            with open(os.path.join(app_dir, 'html', 'index.html'), 'w') as f:
                f.write(f"""<!DOCTYPE html>
<html>
<head><title>{app_name}</title></head>
<body>
    <h1>Aplicação: {app_name}</h1>
    <p>Funcionando!</p>
</body>
</html>""")

        return jsonify({'success': True, 'message': f'Aplicação {app_name} criada com sucesso!'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# ------------------ SITE ESTÁTICO ------------------
@app.route('/api/static/create', methods=['POST'])
def create_static_site():
    """Criar site estático"""
    try:
        data = request.get_json(force=True, silent=True) or request.form
        site_name = data.get('static_name')
        port = data.get('static_port', '8080')
        content = data.get('static_content', '<h1>Site Estático</h1>')

        if not site_name:
            return jsonify({'success': False, 'error': 'Nome é obrigatório'})

        site_dir = f'/var/www/{site_name}'
        os.makedirs(site_dir, exist_ok=True)

        with open(os.path.join(site_dir, 'index.html'), 'w') as f:
            f.write(content)

        config = f"""server {{
    listen {port};
    server_name _;

    root {site_dir};
    index index.html;

    access_log /var/log/nginx/{site_name}.access.log;
    error_log /var/log/nginx/{site_name}.error.log;

    location / {{
        try_files $uri $uri/ =404;
    }}
}}
"""

        config_file = os.path.join(NGINX_SITES_AVAILABLE, site_name)
        with open(config_file, 'w') as f:
            f.write(config)

        enabled_link = os.path.join(NGINX_SITES_ENABLED, site_name)
        if not os.path.exists(enabled_link):
            os.symlink(config_file, enabled_link)

        subprocess.run(['chown', '-R', 'www-data:www-data', site_dir])

        test_result = subprocess.run(['nginx', '-t'], capture_output=True, text=True)
        if test_result.returncode == 0:
            subprocess.run(['systemctl', 'reload', 'nginx'])
            return jsonify({'success': True, 'message': f'Site {site_name} criado com sucesso!'})
        else:
            return jsonify({'success': False, 'error': test_result.stderr})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# ------------------ LISTAR SITES ESTÁTICOS ------------------
@app.route('/api/static/list')
def list_static_sites():
    """Listar sites estáticos"""
    try:
        sites = []
        www_dir = '/var/www'
        if os.path.exists(www_dir):
            for site in os.listdir(www_dir):
                site_path = os.path.join(www_dir, site)
                if os.path.isdir(site_path) and site != 'html':
                    config_file = os.path.join(NGINX_SITES_AVAILABLE, site)
                    port = 'N/A'
                    if os.path.exists(config_file):
                        with open(config_file, 'r') as f:
                            content = f.read()
                            match = re.search(r'listen (\d+);', content)
                            if match:
                                port = match.group(1)
                    sites.append({
                        'name': site,
                        'port': port,
                        'path': site_path
                    })
        return jsonify({'success': True, 'data': sites})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


# ================================================================
# MAIN
# ================================================================
if __name__ == '__main__':
    if os.geteuid() != 0:
        print("AVISO: Este script precisa de privilégios root para funcionar corretamente.")
        print("Execute com: sudo python3 nginx_manager.py")

    os.makedirs(DOCKER_COMPOSE_DIR, exist_ok=True)
    os.makedirs(os.path.expanduser('~/backups'), exist_ok=True)

    print("=" * 60)
    print("🚀 NGINX MANAGER - Interface Web")
    print("=" * 60)
    print(f"\n✅ Servidor iniciado!")
    print(f"🌐 Acesse: http://localhost:5000")
    print(f"🌐 Ou via IP local: http://SEU_IP:5000")
    print(f"\n📁 Diretório de Apps Docker: {DOCKER_COMPOSE_DIR}")
    print(f"📁 Sites Nginx: {NGINX_SITES_AVAILABLE}")
    print(f"\n⚠️  IMPORTANTE: Execute como root/sudo para ter acesso completo!")
    print("=" * 60)

    app.run(host='0.0.0.0', port=5000, debug=False)