# 🤖 Assistente de IA Offline

Um assistente de código inteligente que funciona completamente offline, usando Ollama e o modelo Mistral para análise, explicação e geração de código diretamente no VSCode.

## ✨ Funcionalidades

- **Explicação de Código**: Analisa e explica qualquer trecho de código selecionado
- **Geração de Funções**: Cria funções baseadas em comentários ou descrições
- **Geração de Testes**: Gera testes unitários automaticamente para suas funções
- **Cache Inteligente**: Sistema de cache persistente para respostas mais rápidas
- **Status em Tempo Real**: Monitoramento do status dos serviços na barra de status
- **Completamente Offline**: Nenhum dado é enviado para serviços externos

## 🚀 Instalação Rápida

### 1. Pré-requisitos

- **Python 3.8+**
- **Node.js 16+** 
- **VSCode**

### 2. Instalar Ollama

Execute o script de instalação automática:

```bash
python scripts/install_ollama.py
```

Ou instale manualmente:
- **Windows**: Baixe de [ollama.ai](https://ollama.ai/download)
- **macOS**: `brew install ollama`
- **Linux**: `curl -fsSL https://ollama.ai/install.sh | sh`

### 3. Configurar o Projeto

```bash
# Clone ou baixe o projeto
cd assistente-ia-offline

# Execute o script de inicialização
python scripts/start_services.py
```

### 4. Instalar Extensão VSCode

1. Abra o VSCode
2. Vá para a pasta `vscode-extension/`
3. Execute:
   ```bash
   npm install
   npm run compile
   ```
4. Pressione `F5` para abrir uma nova janela com a extensão carregada

## 🎯 Como Usar

### Comandos Disponíveis

- **Ctrl+Shift+P** → `Assistente IA: Explicar Código`
- **Ctrl+Shift+P** → `Assistente IA: Gerar Função`  
- **Ctrl+Shift+P** → `Assistente IA: Gerar Testes`
- **Ctrl+Shift+P** → `Assistente IA: Ver Cache`
- **Ctrl+Shift+P** → `Assistente IA: Limpar Cache`

### Status Bar

O ícone na barra de status mostra o estado dos serviços:
- ✅ **Verde**: Tudo funcionando
- ⚠️ **Amarelo**: Problemas parciais
- ❌ **Vermelho**: Serviços offline

Clique no ícone para acessar ações rápidas.

### Exemplos de Uso

#### 1. Explicar Código
```python
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
```
Selecione o código → Execute "Explicar Código" → Receba explicação detalhada

#### 2. Gerar Função
```python
# cria uma funcao que calcula a media de uma lista de numeros
```
Posicione o cursor → Execute "Gerar Função" → Função será gerada automaticamente

#### 3. Gerar Testes
```python
def somar(a, b):
    return a + b
```
Selecione a função → Execute "Gerar Testes" → Testes unitários serão criados

## ⚙️ Configuração

### Configurações da Extensão

```json
{
    "assistente.backendUrl": "http://localhost:8000",
    "assistente.modelTemperature": 0.7,
    "assistente.maxTokens": 2000,
    "assistente.autoStart": true
}
```

### Configuração do Backend

Edite `backend/main.py` para ajustar:
- Porta do servidor
- Configurações do modelo
- TTL do cache
- Níveis de log

## 🔧 Desenvolvimento

### Estrutura do Projeto

```
assistente-ia-offline/
├── backend/                 # API FastAPI
│   ├── main.py             # Servidor principal
│   ├── cache_manager.py    # Sistema de cache
│   ├── logger_config.py    # Configuração de logs
│   └── requirements.txt    # Dependências Python
├── lsp-server/             # Servidor LSP
│   ├── server.py          # Servidor LSP principal
│   └── requirements.txt   # Dependências LSP
├── vscode-extension/       # Extensão VSCode
│   ├── src/               # Código TypeScript
│   ├── package.json       # Configuração da extensão
│   └── tsconfig.json      # Configuração TypeScript
└── scripts/               # Scripts utilitários
    ├── install_ollama.py  # Instalação do Ollama
    ├── start_services.py  # Inicialização dos serviços
    └── test_backend.py    # Testes do backend
```

### Executar em Modo Desenvolvimento

```bash
# Terminal 1 - Backend
cd backend
python -m uvicorn main:app --reload --port 8000

# Terminal 2 - LSP Server  
cd lsp-server
python server.py

# Terminal 3 - Extensão VSCode
cd vscode-extension
npm run watch
```

### Executar Testes

```bash
# Testar backend
python scripts/test_backend.py

# Testar extensão
cd vscode-extension
npm test
```

## 📊 Cache e Performance

O sistema inclui cache inteligente que:
- Armazena respostas no disco
- TTL configurável (padrão: 1 hora)
- Limpeza automática de entradas expiradas
- Estatísticas detalhadas de uso

### Gerenciar Cache

```bash
# Ver estatísticas
curl http://localhost:8000/cache/stats

# Limpar cache
curl -X DELETE http://localhost:8000/cache
```

## 🐛 Solução de Problemas

### Ollama não está rodando
```bash
# Verificar status
ollama list

# Iniciar Ollama
ollama serve

# Baixar modelo Mistral
ollama pull mistral
```

### Backend não conecta
```bash
# Verificar se está rodando
curl http://localhost:8000/health

# Verificar logs
tail -f backend/logs/app.log
```

### Extensão não funciona
1. Verifique se o backend está rodando
2. Confirme a URL nas configurações
3. Recarregue a janela do VSCode
4. Verifique o console de desenvolvedor (`Help > Toggle Developer Tools`)

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🙏 Agradecimentos

- [Ollama](https://ollama.ai/) - Por tornar modelos de IA acessíveis localmente
- [Mistral AI](https://mistral.ai/) - Pelo excelente modelo de linguagem
- [FastAPI](https://fastapi.tiangolo.com/) - Framework web rápido e moderno
- [VSCode](https://code.visualstudio.com/) - Editor de código extensível

---

**Desenvolvido com ❤️ para a comunidade de desenvolvedores**