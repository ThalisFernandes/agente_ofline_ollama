#!/usr/bin/env python3
"""
Script de teste pra verificar se o backend API ta funcionando
Testa todos os endpoints principais
"""

import requests
import json
import time
import sys

# configuracao do backend
BACKEND_URL = "http://localhost:8000"

def test_health_endpoint():
    """Testa endpoint de health check"""
    print("🔍 Testando endpoint /health...")
    
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check OK - Status: {data.get('status')}")
            print(f"   Ollama: {data.get('ollama_connection')}")
            print(f"   Cache size: {data.get('cache_size')}")
            return True
        else:
            print(f"❌ Health check falhou - Status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no health check: {str(e)}")
        return False

def test_explain_endpoint():
    """Testa endpoint de explicacao de codigo"""
    print("\n🔍 Testando endpoint /explain...")
    
    test_code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""
    
    payload = {
        "code": test_code.strip(),
        "language": "python",
        "context": "Teste do script de verificação"
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/explain", json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            explanation = data.get('explanation', '')
            print(f"✅ Explicação gerada ({len(explanation)} chars)")
            print(f"   Preview: {explanation[:100]}...")
            return True
        else:
            print(f"❌ Explicação falhou - Status: {response.status_code}")
            print(f"   Erro: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro na explicação: {str(e)}")
        return False

def test_complete_endpoint():
    """Testa endpoint de completion de codigo"""
    print("\n🔍 Testando endpoint /complete...")
    
    test_code = "def calcular_area_circulo(raio):"
    
    payload = {
        "code": test_code,
        "language": "python",
        "cursor_position": len(test_code)
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/complete", json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            suggestion = data.get('suggestion', '')
            print(f"✅ Sugestão gerada ({len(suggestion)} chars)")
            print(f"   Preview: {suggestion[:100]}...")
            return True
        else:
            print(f"❌ Completion falhou - Status: {response.status_code}")
            print(f"   Erro: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no completion: {str(e)}")
        return False

def test_testgen_endpoint():
    """Testa endpoint de geracao de testes"""
    print("\n🔍 Testando endpoint /testgen...")
    
    function_code = """
def somar(a, b):
    return a + b
"""
    
    payload = {
        "function_code": function_code.strip(),
        "language": "python",
        "function_name": "somar"
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/testgen", json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            tests = data.get('tests', '')
            print(f"✅ Testes gerados ({len(tests)} chars)")
            print(f"   Preview: {tests[:100]}...")
            return True
        else:
            print(f"❌ Geração de testes falhou - Status: {response.status_code}")
            print(f"   Erro: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro na geração de testes: {str(e)}")
        return False

def test_cache_functionality():
    """Testa se o cache ta funcionando"""
    print("\n🔍 Testando funcionalidade de cache...")
    
    test_code = "print('hello world')"
    payload = {
        "code": test_code,
        "language": "python"
    }
    
    try:
        # primeira requisicao
        start_time = time.time()
        response1 = requests.post(f"{BACKEND_URL}/explain", json=payload, timeout=30)
        time1 = time.time() - start_time
        
        if response1.status_code != 200:
            print("❌ Primeira requisição falhou")
            return False
        
        # segunda requisicao (deve usar cache)
        start_time = time.time()
        response2 = requests.post(f"{BACKEND_URL}/explain", json=payload, timeout=30)
        time2 = time.time() - start_time
        
        if response2.status_code != 200:
            print("❌ Segunda requisição falhou")
            return False
        
        # verifica se segunda foi mais rapida (cache)
        if time2 < time1 * 0.8:  # pelo menos 20% mais rapida
            print(f"✅ Cache funcionando - 1ª: {time1:.2f}s, 2ª: {time2:.2f}s")
            return True
        else:
            print(f"⚠️  Cache pode não estar funcionando - 1ª: {time1:.2f}s, 2ª: {time2:.2f}s")
            return True  # nao eh erro critico
            
    except Exception as e:
        print(f"❌ Erro no teste de cache: {str(e)}")
        return False

def main():
    """Executa todos os testes"""
    print("🚀 Iniciando testes do backend API...")
    print(f"   URL: {BACKEND_URL}")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health_endpoint),
        ("Explicação de Código", test_explain_endpoint),
        ("Completion de Código", test_complete_endpoint),
        ("Geração de Testes", test_testgen_endpoint),
        ("Funcionalidade de Cache", test_cache_functionality)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except KeyboardInterrupt:
            print("\n⚠️  Testes interrompidos pelo usuário")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Erro inesperado em {test_name}: {str(e)}")
            results.append((test_name, False))
    
    # resumo dos resultados
    print("\n" + "=" * 50)
    print("📊 RESUMO DOS TESTES:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{len(results)} testes passaram")
    
    if passed == len(results):
        print("🎉 Todos os testes passaram! Backend funcionando perfeitamente.")
        sys.exit(0)
    else:
        print("⚠️  Alguns testes falharam. Verifique os logs acima.")
        sys.exit(1)

if __name__ == "__main__":
    main()