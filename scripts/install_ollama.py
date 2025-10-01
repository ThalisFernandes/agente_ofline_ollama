#!/usr/bin/env python3
"""
Script auxiliar pra ajudar na instalacao e configuracao do Ollama
Verifica sistema e fornece instrucoes especificas
"""

import platform
import subprocess
import sys
import requests
import time

def detect_system():
    """Detecta o sistema operacional"""
    system = platform.system().lower()
    arch = platform.machine().lower()
    
    print(f"🖥️  Sistema detectado: {system} ({arch})")
    return system, arch

def check_ollama_installed():
    """Verifica se Ollama ja ta instalado"""
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"✅ Ollama já instalado: {version}")
            return True
        else:
            print("❌ Ollama não encontrado")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ Ollama não encontrado no PATH")
        return False

def check_ollama_running():
    """Verifica se Ollama ta rodando"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=3)
        if response.status_code == 200:
            print("✅ Ollama está rodando")
            return True
        else:
            print("❌ Ollama não está respondendo")
            return False
    except:
        print("❌ Ollama não está rodando")
        return False

def check_mistral_model():
    """Verifica se modelo Mistral ta disponivel"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            mistral_models = [m for m in models if 'mistral' in m.get('name', '').lower()]
            
            if mistral_models:
                print(f"✅ Modelo Mistral encontrado: {mistral_models[0]['name']}")
                return True
            else:
                print("❌ Modelo Mistral não encontrado")
                return False
        else:
            return False
    except:
        return False

def show_installation_instructions(system):
    """Mostra instrucoes de instalacao especificas do sistema"""
    print("\n📋 INSTRUÇÕES DE INSTALAÇÃO DO OLLAMA:")
    print("=" * 50)
    
    if system == "windows":
        print("🪟 WINDOWS:")
        print("1. Baixe o instalador de: https://ollama.ai/download/windows")
        print("2. Execute o arquivo .exe baixado")
        print("3. Siga as instruções do instalador")
        print("4. Reinicie o terminal/prompt de comando")
        
    elif system == "darwin":  # macOS
        print("🍎 macOS:")
        print("1. Baixe o app de: https://ollama.ai/download/mac")
        print("2. Arraste para a pasta Applications")
        print("3. Execute o Ollama.app")
        print("4. Ou use Homebrew: brew install ollama")
        
    elif system == "linux":
        print("🐧 LINUX:")
        print("1. Execute o comando:")
        print("   curl -fsSL https://ollama.ai/install.sh | sh")
        print("2. Ou baixe manualmente de: https://ollama.ai/download/linux")
        
    else:
        print("❓ Sistema não reconhecido")
        print("Visite: https://ollama.ai/download")

def show_usage_instructions():
    """Mostra instrucoes de uso do Ollama"""
    print("\n🚀 APÓS A INSTALAÇÃO:")
    print("=" * 30)
    print("1. Inicie o serviço Ollama:")
    print("   ollama serve")
    print()
    print("2. Em outro terminal, baixe o modelo Mistral:")
    print("   ollama pull mistral")
    print()
    print("3. Teste o modelo:")
    print("   ollama run mistral")
    print()
    print("4. Execute novamente este script para verificar:")
    print("   python scripts/install_ollama.py")

def try_start_ollama():
    """Tenta iniciar o servico Ollama"""
    print("\n🚀 Tentando iniciar Ollama...")
    
    try:
        # tenta iniciar ollama serve em background
        if platform.system().lower() == "windows":
            subprocess.Popen(['ollama', 'serve'], 
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen(['ollama', 'serve'])
        
        print("⏳ Aguardando Ollama iniciar...")
        time.sleep(5)
        
        if check_ollama_running():
            return True
        else:
            print("❌ Falha ao iniciar Ollama automaticamente")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao tentar iniciar Ollama: {e}")
        return False

def try_pull_mistral():
    """Tenta baixar o modelo Mistral"""
    print("\n📥 Tentando baixar modelo Mistral...")
    print("⚠️  Isso pode demorar alguns minutos...")
    
    try:
        result = subprocess.run(['ollama', 'pull', 'mistral'], 
                              timeout=300)  # 5 minutos timeout
        
        if result.returncode == 0:
            print("✅ Modelo Mistral baixado com sucesso!")
            return True
        else:
            print("❌ Falha ao baixar modelo Mistral")
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Timeout ao baixar modelo (muito lento)")
        return False
    except Exception as e:
        print(f"❌ Erro ao baixar modelo: {e}")
        return False

def main():
    """Funcao principal"""
    print("🤖 ASSISTENTE DE INSTALAÇÃO DO OLLAMA")
    print("=" * 40)
    
    system, arch = detect_system()
    
    # verifica se ollama ta instalado
    if not check_ollama_installed():
        show_installation_instructions(system)
        print("\n💡 Execute este script novamente após a instalação!")
        return
    
    # verifica se ta rodando
    if not check_ollama_running():
        print("\n🔄 Ollama instalado mas não está rodando...")
        
        if try_start_ollama():
            print("✅ Ollama iniciado com sucesso!")
        else:
            print("\n📋 INICIE MANUALMENTE:")
            print("Execute em um terminal separado: ollama serve")
            return
    
    # verifica modelo mistral
    if not check_mistral_model():
        print("\n🤖 Modelo Mistral não encontrado...")
        
        user_input = input("Deseja baixar o modelo Mistral agora? (s/n): ")
        if user_input.lower() in ['s', 'sim', 'y', 'yes']:
            if try_pull_mistral():
                print("✅ Modelo Mistral configurado!")
            else:
                print("\n📋 BAIXE MANUALMENTE:")
                print("Execute: ollama pull mistral")
                return
        else:
            print("\n📋 BAIXE MANUALMENTE QUANDO QUISER:")
            print("Execute: ollama pull mistral")
            return
    
    # tudo configurado
    print("\n🎉 OLLAMA CONFIGURADO COM SUCESSO!")
    print("=" * 35)
    print("✅ Ollama instalado e rodando")
    print("✅ Modelo Mistral disponível")
    print()
    print("🚀 Agora você pode executar:")
    print("   python scripts/start_services.py")

if __name__ == "__main__":
    main()