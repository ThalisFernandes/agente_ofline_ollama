# 📦 Guia de Instalação - Assistente de IA Offline

Este guia fornece instruções detalhadas para instalar e configurar o Assistente de IA Offline em diferentes sistemas operacionais.

## 🖥️ Requisitos do Sistema

### Mínimos
- **RAM**: 4GB (8GB recomendado)
- **Armazenamento**: 2GB livres
- **CPU**: Qualquer processador moderno
- **Internet**: Apenas para instalação inicial

### Software
- **Python**: 3.8 ou superior
- **Node.js**: 16.0 ou superior  
- **VSCode**: Versão mais recente
- **Git**: Para controle de versão (opcional)

## 🚀 Instalação Automática (Recomendada)

### 1. Baixar o Projeto

```bash
# Opção 1: Git
git clone https://github.com/seu-usuario/assistente-ia-offline.git
cd assistente-ia-offline

# Opção 2: Download direto
# Baixe o ZIP e extraia em uma pasta
```

### 2. Executar Script de Instalação

```bash
# Instala Ollama automaticamente
python scripts/install_ollama.py

# Configura e inicia todos os serviços
python scripts/start_services.py
```

### 3. Instalar Extensão VSCode

```bash
cd vscode-extension
npm install
npm run compile
```

No VSCode:
1. Pressione `Ctrl+Shift+P`
2. Digite "Extensions: Install from VSIX"
3. Ou pressione `F5` para modo desenvolvimento

## 🔧 Instalação Manual

### Passo 1: Instalar Ollama

#### Windows
1. Baixe o instalador: https://ollama.ai/download/windows
2. Execute o arquivo `.exe`
3. Siga o assistente de instalação
4. Abra o PowerShell e execute:
   ```powershell
   ollama serve
   ollama pull mistral
   ```

#### macOS
```bash
# Usando Homebrew
brew install ollama

# Ou baixe direto
curl -fsSL https://ollama.ai/install.sh | sh

# Iniciar serviços
ollama serve
ollama pull mistral
```

#### Linux (Ubuntu/Debian)
```bash
# Instalação automática
curl -fsSL https://ollama.ai/install.sh | sh

# Ou instalação manual
wget https://ollama.ai/download/linux-amd64
chmod +x linux-amd64
sudo mv linux-amd64 /usr/local/bin/ollama

# Iniciar serviços
ollama serve
ollama pull mistral
```

### Passo 2: Configurar Backend

```bash
cd backend

# Criar ambiente virtual (recomendado)
python -m venv venv

# Ativar ambiente virtual
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Testar instalação
python -m uvicorn main:app --reload --port 8000
```

### Passo 3: Configurar LSP Server

```bash
cd lsp-server

# Usar o mesmo ambiente virtual ou criar novo
pip install -r requirements.txt

# Testar LSP server
python server.py
```

### Passo 4: Configurar Extensão VSCode

```bash
cd vscode-extension

# Instalar dependências Node.js
npm install

# Compilar TypeScript
npm run compile

# Executar testes (opcional)
npm test
```

## ⚙️ Configuração Avançada

### Configurar Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Backend
BACKEND_HOST=localhost
BACKEND_PORT=8000
OLLAMA_HOST=http://localhost:11434

# Cache
CACHE_TTL=3600
CACHE_DIR=./cache

# Logging
LOG_LEVEL=INFO
LOG_DIR=./logs

# Modelo
MODEL_NAME=mistral
MODEL_TEMPERATURE=0.7
MAX_TOKENS=2000
```

### Configurar Proxy (se necessário)

```bash
# Para Ollama
export OLLAMA_HOST=http://proxy.empresa.com:11434

# Para pip
pip install --proxy http://proxy.empresa.com:8080 -r requirements.txt

# Para npm
npm config set proxy http://proxy.empresa.com:8080
npm config set https-proxy http://proxy.empresa.com:8080
```

### Configurar Firewall

Certifique-se de que as seguintes portas estão abertas:
- **8000**: Backend API
- **8001**: LSP Server  
- **11434**: Ollama

#### Windows Firewall
```powershell
# Permitir portas
netsh advfirewall firewall add rule name="Assistente IA Backend" dir=in action=allow protocol=TCP localport=8000
netsh advfirewall firewall add rule name="Assistente IA LSP" dir=in action=allow protocol=TCP localport=8001
netsh advfirewall firewall add rule name="Ollama" dir=in action=allow protocol=TCP localport=11434
```

#### Linux (ufw)
```bash
sudo ufw allow 8000
sudo ufw allow 8001  
sudo ufw allow 11434
```

## 🧪 Verificação da Instalação

### 1. Testar Ollama
```bash
# Verificar se está rodando
curl http://localhost:11434/api/version

# Testar modelo Mistral
curl http://localhost:11434/api/generate -d '{
  "model": "mistral",
  "prompt": "Hello world"
}'
```

### 2. Testar Backend
```bash
# Verificar saúde
curl http://localhost:8000/health

# Testar endpoint
curl -X POST http://localhost:8000/explain \
  -H "Content-Type: application/json" \
  -d '{"code": "print(\"hello\")"}'
```

### 3. Testar LSP Server
```bash
# Verificar se está escutando
netstat -an | grep 8001
# ou
lsof -i :8001
```

### 4. Executar Testes Automatizados
```bash
# Testar tudo
python scripts/test_backend.py

# Resultado esperado:
# ✅ Health check: OK
# ✅ Explain endpoint: OK  
# ✅ Complete endpoint: OK
# ✅ Test generation: OK
# ✅ Cache functionality: OK
```

## 🐛 Solução de Problemas Comuns

### Erro: "Ollama not found"
```bash
# Verificar instalação
which ollama
ollama --version

# Reinstalar se necessário
curl -fsSL https://ollama.ai/install.sh | sh
```

### Erro: "Model mistral not found"
```bash
# Baixar modelo
ollama pull mistral

# Verificar modelos instalados
ollama list
```

### Erro: "Port already in use"
```bash
# Encontrar processo usando a porta
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/macOS:
lsof -ti:8000 | xargs kill -9
```

### Erro: "Permission denied"
```bash
# Linux/macOS - ajustar permissões
chmod +x scripts/*.py
sudo chown -R $USER:$USER .
```

### Erro: "Module not found"
```bash
# Verificar ambiente virtual
which python
pip list

# Reinstalar dependências
pip install -r requirements.txt --force-reinstall
```

## 🔄 Atualizações

### Atualizar Ollama
```bash
# Baixar nova versão
curl -fsSL https://ollama.ai/install.sh | sh

# Atualizar modelo
ollama pull mistral
```

### Atualizar Projeto
```bash
# Git
git pull origin main

# Atualizar dependências
pip install -r requirements.txt --upgrade
cd vscode-extension && npm update
```

## 🚀 Próximos Passos

Após a instalação bem-sucedida:

1. **Leia o [README.md](README.md)** para aprender a usar
2. **Configure suas preferências** no VSCode
3. **Teste os comandos** com código de exemplo
4. **Explore as funcionalidades** de cache e logging

## 📞 Suporte

Se encontrar problemas:

1. **Verifique os logs**: `backend/logs/app.log`
2. **Execute os testes**: `python scripts/test_backend.py`
3. **Consulte issues**: GitHub Issues
4. **Reporte bugs**: Crie uma nova issue com logs detalhados

---

**Instalação concluída! 🎉 Agora você tem um assistente de IA completamente offline.**