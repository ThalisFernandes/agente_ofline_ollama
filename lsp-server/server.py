"""
Servidor LSP customizado para o Assistente de Código Offline
Implementa providers para hover, completion e command handling
"""

import asyncio
import json
import logging
from typing import List, Optional, Dict, Any
import httpx
from pygls.server import LanguageServer
from lsprotocol.types import (
    TEXT_DOCUMENT_DID_OPEN,
    TEXT_DOCUMENT_DID_CHANGE,
    TEXT_DOCUMENT_HOVER,
    TEXT_DOCUMENT_COMPLETION,
    WORKSPACE_EXECUTE_COMMAND,
    DidOpenTextDocumentParams,
    DidChangeTextDocumentParams,
    HoverParams,
    CompletionParams,
    ExecuteCommandParams,
    Hover,
    CompletionList,
    CompletionItem,
    CompletionItemKind,
    MarkupContent,
    MarkupKind,
    Range,
    Position,
)

# configuracao de logging pra debug
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# instancia do servidor LSP
server = LanguageServer("assistente-codigo-offline", "v1.0")

# url do backend API
BACKEND_URL = "http://localhost:8000"

# cache local pra melhorar performance
document_cache: Dict[str, str] = {}

def get_language_from_uri(uri: str) -> str:
    """Detecta linguagem baseado na extensao do arquivo"""
    if uri.endswith('.py'):
        return 'python'
    elif uri.endswith('.js') or uri.endswith('.ts'):
        return 'javascript'
    elif uri.endswith('.java'):
        return 'java'
    elif uri.endswith('.cpp') or uri.endswith('.c') or uri.endswith('.h'):
        return 'cpp'
    else:
        return 'text'

async def call_backend_api(endpoint: str, data: dict) -> Optional[dict]:
    """Funcao auxiliar pra chamar o backend API"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BACKEND_URL}/{endpoint}",
                json=data,
                timeout=10.0
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Erro na API: {response.status_code}")
                return None
                
    except Exception as e:
        logger.error(f"Erro na comunicação com backend: {str(e)}")
        return None

@server.feature(TEXT_DOCUMENT_DID_OPEN)
async def did_open(ls: LanguageServer, params: DidOpenTextDocumentParams):
    """Handler pra quando um documento eh aberto"""
    uri = params.text_document.uri
    text = params.text_document.text
    
    # salva no cache local
    document_cache[uri] = text
    logger.info(f"Documento aberto: {uri}")

@server.feature(TEXT_DOCUMENT_DID_CHANGE)
async def did_change(ls: LanguageServer, params: DidChangeTextDocumentParams):
    """Handler pra quando um documento eh modificado"""
    uri = params.text_document.uri
    
    # atualiza cache com as mudancas
    for change in params.content_changes:
        if hasattr(change, 'text'):
            document_cache[uri] = change.text
    
    logger.info(f"Documento modificado: {uri}")

@server.feature(TEXT_DOCUMENT_HOVER)
async def hover(ls: LanguageServer, params: HoverParams) -> Optional[Hover]:
    """Provider pra explicacao quando passa mouse sobre codigo"""
    uri = params.text_document.uri
    position = params.position
    
    if uri not in document_cache:
        return None
    
    text = document_cache[uri]
    lines = text.split('\n')
    
    # pega linha atual
    if position.line >= len(lines):
        return None
    
    current_line = lines[position.line]
    language = get_language_from_uri(uri)
    
    # se a linha tiver conteudo, tenta explicar
    if current_line.strip():
        logger.info(f"Hover request para linha: {current_line.strip()}")
        
        # chama backend pra explicacao
        response = await call_backend_api("explain", {
            "code": current_line.strip(),
            "language": language,
            "context": f"Linha {position.line + 1} do arquivo"
        })
        
        if response and "explanation" in response:
            return Hover(
                contents=MarkupContent(
                    kind=MarkupKind.Markdown,
                    value=f"**Explicação do código:**\n\n{response['explanation']}"
                )
            )
    
    return None

@server.feature(TEXT_DOCUMENT_COMPLETION)
async def completion(ls: LanguageServer, params: CompletionParams) -> Optional[CompletionList]:
    """Provider pra sugestoes de codigo"""
    uri = params.text_document.uri
    position = params.position
    
    if uri not in document_cache:
        return None
    
    text = document_cache[uri]
    lines = text.split('\n')
    language = get_language_from_uri(uri)
    
    # pega contexto ao redor do cursor
    context_lines = []
    start_line = max(0, position.line - 3)
    end_line = min(len(lines), position.line + 2)
    
    for i in range(start_line, end_line):
        if i < len(lines):
            context_lines.append(lines[i])
    
    context_code = '\n'.join(context_lines)
    
    logger.info(f"Completion request para {language}")
    
    # chama backend pra sugestao
    response = await call_backend_api("complete", {
        "code": context_code,
        "language": language,
        "cursor_position": position.character
    })
    
    if response and "suggestion" in response:
        suggestion = response["suggestion"].strip()
        
        # cria item de completion
        completion_item = CompletionItem(
            label="AI Suggestion",
            kind=CompletionItemKind.Snippet,
            detail="Sugestão do Assistente IA",
            documentation=MarkupContent(
                kind=MarkupKind.Markdown,
                value=f"```{language}\n{suggestion}\n```"
            ),
            insert_text=suggestion
        )
        
        return CompletionList(
            is_incomplete=False,
            items=[completion_item]
        )
    
    return None

@server.command("assistente.explicar-codigo")
async def explicar_codigo_command(ls: LanguageServer, args: List[Any]) -> None:
    """Comando pra explicar codigo selecionado"""
    if not args or len(args) < 3:
        ls.show_message("Erro: argumentos insuficientes para explicar código")
        return
    
    uri = args[0]
    selected_text = args[1]
    language = args[2] if len(args) > 2 else get_language_from_uri(uri)
    
    logger.info(f"Comando explicar código executado para {language}")
    
    # chama backend pra explicacao
    response = await call_backend_api("explain", {
        "code": selected_text,
        "language": language,
        "context": "Código selecionado pelo usuário"
    })
    
    if response and "explanation" in response:
        # mostra explicacao em uma janela
        ls.show_message(f"Explicação do código:\n\n{response['explanation']}")
    else:
        ls.show_message("Erro ao obter explicação do código")

@server.command("assistente.gerar-testes")
async def gerar_testes_command(ls: LanguageServer, args: List[Any]) -> None:
    """Comando pra gerar testes unitarios"""
    if not args or len(args) < 3:
        ls.show_message("Erro: argumentos insuficientes para gerar testes")
        return
    
    uri = args[0]
    function_code = args[1]
    function_name = args[2] if len(args) > 2 else "função"
    language = args[3] if len(args) > 3 else get_language_from_uri(uri)
    
    logger.info(f"Comando gerar testes executado para função: {function_name}")
    
    # chama backend pra geracao de testes
    response = await call_backend_api("testgen", {
        "function_code": function_code,
        "language": language,
        "function_name": function_name
    })
    
    if response and "tests" in response:
        # mostra testes gerados
        ls.show_message(f"Testes gerados:\n\n{response['tests']}")
    else:
        ls.show_message("Erro ao gerar testes unitários")

@server.feature(WORKSPACE_EXECUTE_COMMAND)
async def execute_command(ls: LanguageServer, params: ExecuteCommandParams):
    """Handler geral pra execucao de comandos"""
    command = params.command
    args = params.arguments or []
    
    logger.info(f"Executando comando: {command}")
    
    if command == "assistente.explicar-codigo":
        await explicar_codigo_command(ls, args)
    elif command == "assistente.gerar-testes":
        await gerar_testes_command(ls, args)
    else:
        ls.show_message(f"Comando não reconhecido: {command}")

def start_server():
    """Inicia o servidor LSP"""
    logger.info("Iniciando servidor LSP do Assistente de Código...")
    server.start_io()

if __name__ == "__main__":
    start_server()