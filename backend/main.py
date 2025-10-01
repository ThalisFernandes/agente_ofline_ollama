"""
Backend API para o Assistente de Código Offline
Integração com Ollama/Mistral para sugestões e explicações de código
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import json
import logging
from typing import Optional, Dict, Any
import hashlib
import time

# configuracao de logging pra debug das requisicoes
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Assistente de Código Offline", version="1.0.0")

# middleware pra permitir requisicoes do vscode
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# cache simples em memoria pra evitar recomputacao
cache: Dict[str, Any] = {}
CACHE_TTL = 300  # 5 minutos

# modelos de request/response
class CodeRequest(BaseModel):
    code: str
    language: str
    context: Optional[str] = None

class CompletionRequest(BaseModel):
    code: str
    language: str
    cursor_position: Optional[int] = None

class TestGenRequest(BaseModel):
    function_code: str
    language: str
    function_name: str

class OllamaResponse(BaseModel):
    response: str

# funcao pra gerar chave do cache
def generate_cache_key(data: str) -> str:
    return hashlib.md5(data.encode()).hexdigest()

# funcao pra verificar se cache ainda eh valido
def is_cache_valid(timestamp: float) -> bool:
    return time.time() - timestamp < CACHE_TTL

# funcao pra fazer requisicao pro ollama
async def call_ollama(prompt: str) -> str:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "mistral",
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                logger.error(f"Erro na requisição Ollama: {response.status_code}")
                raise HTTPException(status_code=500, detail="Erro na comunicação com Ollama")
                
    except httpx.TimeoutException:
        logger.error("Timeout na requisição para Ollama")
        raise HTTPException(status_code=504, detail="Timeout na comunicação com Ollama")
    except Exception as e:
        logger.error(f"Erro inesperado: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@app.get("/")
async def root():
    return {"message": "Assistente de Código Offline - API funcionando!"}

@app.post("/complete")
async def complete_code(request: CompletionRequest):
    """Endpoint pra sugestoes de codigo"""
    logger.info(f"Requisição de completion para linguagem: {request.language}")
    
    # gera chave do cache
    cache_key = generate_cache_key(f"complete_{request.code}_{request.language}")
    
    # verifica cache
    if cache_key in cache and is_cache_valid(cache[cache_key]["timestamp"]):
        logger.info("Retornando resposta do cache")
        return {"suggestion": cache[cache_key]["data"]}
    
    # monta prompt otimizado pra completion
    prompt = f"""Você é um assistente especialista em {request.language}. 
Complete o seguinte código de forma concisa e funcional:

```{request.language}
{request.code}
```

Retorne apenas o código de completion, sem explicações adicionais."""

    try:
        response = await call_ollama(prompt)
        
        # salva no cache
        cache[cache_key] = {
            "data": response,
            "timestamp": time.time()
        }
        
        return {"suggestion": response}
        
    except Exception as e:
        logger.error(f"Erro no completion: {str(e)}")
        raise e

@app.post("/explain")
async def explain_code(request: CodeRequest):
    """Endpoint pra explicacao de trechos de codigo"""
    logger.info(f"Requisição de explicação para linguagem: {request.language}")
    
    # gera chave do cache
    cache_key = generate_cache_key(f"explain_{request.code}_{request.language}")
    
    # verifica cache
    if cache_key in cache and is_cache_valid(cache[cache_key]["timestamp"]):
        logger.info("Retornando explicação do cache")
        return {"explanation": cache[cache_key]["data"]}
    
    # monta prompt pra explicacao
    prompt = f"""Você é um assistente especialista em {request.language}.
Explique o seguinte código de forma clara e didática:

```{request.language}
{request.code}
```

Contexto adicional: {request.context or "Nenhum"}

Forneça uma explicação detalhada mas concisa do que o código faz."""

    try:
        response = await call_ollama(prompt)
        
        # salva no cache
        cache[cache_key] = {
            "data": response,
            "timestamp": time.time()
        }
        
        return {"explanation": response}
        
    except Exception as e:
        logger.error(f"Erro na explicação: {str(e)}")
        raise e

@app.post("/testgen")
async def generate_tests(request: TestGenRequest):
    """Endpoint pra geracao de testes unitarios"""
    logger.info(f"Requisição de geração de testes para: {request.function_name}")
    
    # gera chave do cache
    cache_key = generate_cache_key(f"testgen_{request.function_code}_{request.language}")
    
    # verifica cache
    if cache_key in cache and is_cache_valid(cache[cache_key]["timestamp"]):
        logger.info("Retornando testes do cache")
        return {"tests": cache[cache_key]["data"]}
    
    # monta prompt pra geracao de testes
    prompt = f"""Você é um especialista em testes unitários para {request.language}.
Gere testes unitários completos para a seguinte função:

```{request.language}
{request.function_code}
```

Nome da função: {request.function_name}

Crie testes que cubram:
- Casos normais de uso
- Casos extremos (edge cases)
- Casos de erro quando aplicável

Retorne apenas o código dos testes, pronto para uso."""

    try:
        response = await call_ollama(prompt)
        
        # salva no cache
        cache[cache_key] = {
            "data": response,
            "timestamp": time.time()
        }
        
        return {"tests": response}
        
    except Exception as e:
        logger.error(f"Erro na geração de testes: {str(e)}")
        raise e

@app.get("/health")
async def health_check():
    """Endpoint pra verificar se o servico ta funcionando"""
    try:
        # testa conexao com ollama
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:11434/api/tags", timeout=5.0)
            ollama_status = "ok" if response.status_code == 200 else "error"
    except:
        ollama_status = "error"
    
    return {
        "status": "ok",
        "ollama_connection": ollama_status,
        "cache_size": len(cache)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)