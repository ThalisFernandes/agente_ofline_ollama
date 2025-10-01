#!/usr/bin/env python3
"""
Script pra iniciar todos os servicos do Assistente de Codigo Offline
Verifica dependencias e inicia backend + LSP server
"""

import subprocess
import sys
import os
import time
import requests
from pathlib import Path

def check_python_version():
    """Verifica se a versao do python eh compativel"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        return False
    
    print(f"✅ Python {sys.version.split()[0]} detectado")
    return True

def check_ollama_running():
    """Verifica se o Ollama ta rodando"""
    print("🔍 Verificando Ollama...")
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            mistral_found = any('mistral' in model.get('name', '') for model in models)
            
            if mistral_found:
                print("✅ Ollama rodando com modelo Mistral")
                return True
            else:
                print("⚠️  Ollama rodando mas modelo Mistral não encontrado")
                print("   Execute: ollama pull mistral")
                return False
        else:
            print("❌ Ollama não está respondendo")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao conectar com Ollama: {str(e)}")
        print("   Certifique-se que Ollama está instalado e rodando")
        print("   Execute: ollama serve")
        return False

def install_backend_dependencies():
    """Instala dependencias do backend"""
    print("📦 Instalando dependências do backend...")
    
    backend_dir = Path(__file__).parent.parent / "backend"
    requirements_file = backend_dir / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ Arquivo requirements.txt não encontrado no backend")
        return False
    
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ], check=True, cwd=backend_dir)
        
        print("✅ Dependências do backend instaladas")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências do backend: {e}")
        return False

def install_lsp_dependencies():
    """Instala dependencias do servidor LSP"""
    print("📦 Instalando dependências do servidor LSP...")
    
    lsp_dir = Path(__file__).parent.parent / "lsp-server"
    requirements_file = lsp_dir / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ Arquivo requirements.txt não encontrado no LSP server")
        return False
    
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ], check=True, cwd=lsp_dir)
        
        print("✅ Dependências do LSP server instaladas")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências do LSP: {e}")
        return False

def start_backend_server():
    """Inicia o servidor backend"""
    print("🚀 Iniciando servidor backend...")
    
    backend_dir = Path(__file__).parent.parent / "backend"
    main_file = backend_dir / "main.py"
    
    if not main_file.exists():
        print("❌ Arquivo main.py não encontrado no backend")
        return None
    
    try:
        # inicia servidor em processo separado
        process = subprocess.Popen([
            sys.executable, str(main_file)
        ], cwd=backend_dir)
        
        # aguarda um pouco pra servidor iniciar
        time.sleep(3)
        
        # verifica se ta rodando
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ Servidor backend iniciado (http://localhost:8000)")
                return process
            else:
                print("❌ Servidor backend não está respondendo")
                process.terminate()
                return None
        except:
            print("❌ Erro ao verificar servidor backend")
            process.terminate()
            return None
            
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor backend: {e}")
        return None

def start_lsp_server():
    """Inicia o servidor LSP"""
    print("🚀 Iniciando servidor LSP...")
    
    lsp_dir = Path(__file__).parent.parent / "lsp-server"
    server_file = lsp_dir / "server.py"
    
    if not server_file.exists():
        print("❌ Arquivo server.py não encontrado no LSP server")
        return None
    
    try:
        # inicia servidor LSP em processo separado
        process = subprocess.Popen([
            sys.executable, str(server_file)
        ], cwd=lsp_dir)
        
        print("✅ Servidor LSP iniciado")
        return process
        
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor LSP: {e}")
        return None

def show_usage_instructions():
    """Mostra instrucoes de uso"""
    print("\n" + "=" * 60)
    print("🎉 SERVIÇOS INICIADOS COM SUCESSO!")
    print("=" * 60)
    print()
    print("📋 PRÓXIMOS PASSOS:")
    print("1. Abra o VSCode")
    print("2. Instale a extensão do projeto:")
    print("   - Abra a pasta vscode-extension no VSCode")
    print("   - Pressione F5 para executar em modo debug")
    print("   - Ou execute: code --install-extension vscode-extension")
    print()
    print("🔧 COMANDOS DISPONÍVEIS NO VSCODE:")
    print("- Ctrl+Shift+P → 'Explicar código selecionado'")
    print("- Ctrl+Shift+P → 'Gerar função a partir de prompt'")
    print("- Ctrl+Shift+P → 'Gerar testes unitários'")
    print("- Hover sobre código para explicações automáticas")
    print()
    print("🌐 ENDPOINTS DO BACKEND:")
    print("- http://localhost:8000/health - Status dos serviços")
    print("- http://localhost:8000/docs - Documentação da API")
    print()
    print("⚠️  Para parar os serviços, pressione Ctrl+C")

def main():
    """Funcao principal"""
    print("🚀 ASSISTENTE DE CÓDIGO OFFLINE - INICIALIZADOR")
    print("=" * 60)
    
    # verificacoes iniciais
    if not check_python_version():
        sys.exit(1)
    
    if not check_ollama_running():
        print("\n💡 DICA: Para instalar Ollama:")
        print("   1. Baixe de: https://ollama.ai/")
        print("   2. Execute: ollama serve")
        print("   3. Execute: ollama pull mistral")
        sys.exit(1)
    
    # instala dependencias
    if not install_backend_dependencies():
        sys.exit(1)
    
    if not install_lsp_dependencies():
        sys.exit(1)
    
    # inicia servicos
    backend_process = start_backend_server()
    if not backend_process:
        sys.exit(1)
    
    lsp_process = start_lsp_server()
    if not lsp_process:
        backend_process.terminate()
        sys.exit(1)
    
    # mostra instrucoes
    show_usage_instructions()
    
    try:
        # mantem servicos rodando
        while True:
            time.sleep(1)
            
            # verifica se processos ainda tao rodando
            if backend_process.poll() is not None:
                print("❌ Servidor backend parou inesperadamente")
                break
                
            if lsp_process.poll() is not None:
                print("❌ Servidor LSP parou inesperadamente")
                break
                
    except KeyboardInterrupt:
        print("\n🛑 Parando serviços...")
        
        if backend_process:
            backend_process.terminate()
            print("✅ Servidor backend parado")
            
        if lsp_process:
            lsp_process.terminate()
            print("✅ Servidor LSP parado")
        
        print("👋 Serviços finalizados com sucesso!")

if __name__ == "__main__":
    main()