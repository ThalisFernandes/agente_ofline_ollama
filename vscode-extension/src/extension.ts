import * as vscode from 'vscode';
import * as path from 'path';
import axios from 'axios';
import { LanguageClient, LanguageClientOptions, ServerOptions, TransportKind } from 'vscode-languageclient/node';
import { StatusBarManager, NotificationManager, ConfigManager } from './statusBar';

let client: LanguageClient | undefined;
let statusBarManager: StatusBarManager | undefined;

export async function activate(context: vscode.ExtensionContext) {
    console.log('Ativando extensao Assistente de IA Offline');
    
    // inicializa gerenciador da barra de status
    statusBarManager = new StatusBarManager();
    context.subscriptions.push(statusBarManager);
    
    // registra comandos
    registerCommands(context);
    
    // inicia servidor LSP se configurado
    if (ConfigManager.getAutoStart()) {
        await startLanguageServer(context);
    }
    
    NotificationManager.showInfo('Assistente de IA Offline ativado com sucesso!');
}

function startLanguageServer(context: vscode.ExtensionContext) {
    // caminho pro servidor LSP
    const serverPath = path.join(context.extensionPath, '..', '..', 'lsp-server', 'server.py');
    
    // opcoes do servidor
    const serverOptions: ServerOptions = {
        command: 'python',
        args: [serverPath],
        options: {
            cwd: path.dirname(serverPath)
        }
    };

    // opcoes do cliente
    const clientOptions: LanguageClientOptions = {
        documentSelector: [
            { scheme: 'file', language: 'python' },
            { scheme: 'file', language: 'javascript' },
            { scheme: 'file', language: 'java' },
            { scheme: 'file', language: 'cpp' },
            { scheme: 'file', language: 'c' }
        ],
        synchronize: {
            fileEvents: vscode.workspace.createFileSystemWatcher('**/.clientrc')
        }
    };

    // cria e inicia cliente LSP
    client = new LanguageClient(
        'assistente-lsp',
        'Assistente de Código LSP',
        serverOptions,
        clientOptions
    );

    // inicia cliente
    client.start();
}

function registerCommands(context: vscode.ExtensionContext) {
    // comando pra explicar codigo selecionado
    const explicarCodigo = vscode.commands.registerCommand('assistente.explicarCodigo', async () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            NotificationManager.showWarning('Nenhum editor ativo encontrado');
            return;
        }

        const selection = editor.selection;
        const selectedText = editor.document.getText(selection);
        
        if (!selectedText.trim()) {
            NotificationManager.showWarning('Selecione um trecho de código para explicar');
            return;
        }

        const language = getLanguageFromDocument(editor.document);
        
        try {
            await NotificationManager.showProgress('Explicando código...', async (progress) => {
                progress.report({ message: 'Enviando código para análise...' });
                
                const response = await axios.post(`${ConfigManager.getBackendUrl()}/explain`, {
                    code: selectedText,
                    language: language
                }, { timeout: 30000 });

                progress.report({ message: 'Preparando explicação...' });
                
                await showExplanationPanel(response.data.explanation, selectedText, language);
            });
            
        } catch (error: any) {
            NotificationManager.showError(`Erro ao explicar código: ${error.message}`);
        }
    });

    // comando pra gerar funcao a partir de prompt
    const gerarFuncao = vscode.commands.registerCommand('assistente.gerarFuncao', async () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            NotificationManager.showWarning('Nenhum editor ativo encontrado');
            return;
        }

        const prompt = await vscode.window.showInputBox({
            prompt: 'Descreva a função que deseja gerar',
            placeHolder: 'Ex: função para calcular fibonacci recursivo'
        });

        if (!prompt) {
            return;
        }

        const language = getLanguageFromDocument(editor.document);
        
        try {
            await NotificationManager.showProgress('Gerando função...', async (progress) => {
                progress.report({ message: 'Processando prompt...' });
                
                const response = await axios.post(`${ConfigManager.getBackendUrl()}/complete`, {
                    code: `// ${prompt}`,
                    language: language
                }, { timeout: 30000 });

                progress.report({ message: 'Inserindo código...' });
                
                const position = editor.selection.active;
                await editor.edit(editBuilder => {
                    editBuilder.insert(position, `\n${response.data.completion}\n`);
                });
            });

            NotificationManager.showInfo('Função gerada com sucesso!');
            
        } catch (error: any) {
            NotificationManager.showError(`Erro ao gerar função: ${error.message}`);
        }
    });

    // comando pra gerar testes unitarios
    const gerarTestes = vscode.commands.registerCommand('assistente.gerarTestes', async () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            NotificationManager.showWarning('Nenhum editor ativo encontrado');
            return;
        }

        const selection = editor.selection;
        const selectedText = editor.document.getText(selection);
        
        if (!selectedText.trim()) {
            NotificationManager.showWarning('Selecione uma função para gerar testes');
            return;
        }

        const functionName = await vscode.window.showInputBox({
            prompt: 'Nome da função (opcional)',
            placeHolder: 'Ex: calcular_fibonacci'
        });

        const language = getLanguageFromDocument(editor.document);
        
        try {
            await NotificationManager.showProgress('Gerando testes unitários...', async (progress) => {
                progress.report({ message: 'Analisando código...' });
                
                const response = await axios.post(`${ConfigManager.getBackendUrl()}/testgen`, {
                    code: selectedText,
                    language: language,
                    function_name: functionName || 'função'
                }, { timeout: 30000 });

                progress.report({ message: 'Preparando testes...' });
                
                if (response.data && response.data.tests) {
                    // mostra testes em novo documento
                    await showTestsInNewDocument(response.data.tests, language);
                }
            });

            NotificationManager.showInfo('Testes gerados com sucesso!');
            
        } catch (error: any) {
            NotificationManager.showError(`Erro ao gerar testes: ${error.message}`);
        }
    });

    // comando pra iniciar servicos
    const iniciarServicos = vscode.commands.registerCommand('assistente.iniciarServicos', async () => {
        try {
            await NotificationManager.showProgress('Verificando serviços...', async (progress) => {
                progress.report({ message: 'Testando conexão com backend...' });
                
                const healthResponse = await axios.get(`${ConfigManager.getBackendUrl()}/health`, { timeout: 5000 });
                
                progress.report({ message: 'Verificando status dos serviços...' });
                
                if (healthResponse.data.status === 'healthy') {
                    const ollamaStatus = healthResponse.data.services?.ollama?.status === 'online' ? '✅' : '❌';
                    const mistralStatus = healthResponse.data.services?.ollama?.mistral_available ? '✅' : '❌';
                    
                    NotificationManager.showInfo(
                        `Serviços: ✅ Backend | ${ollamaStatus} Ollama | ${mistralStatus} Mistral`
                    );
                } else {
                    NotificationManager.showWarning('Alguns serviços estão com problemas');
                }
            });
            
            // força verificação do status bar
            if (statusBarManager) {
                await statusBarManager.forceCheck();
            }
            
        } catch (error: any) {
            NotificationManager.showError(
                'Erro ao conectar com os serviços. Verifique se o backend e Ollama estão rodando.'
            );
        }
    });

    // comando pra toggle do status
    const toggleStatus = vscode.commands.registerCommand('assistente.toggleStatus', async () => {
        if (statusBarManager) {
            await statusBarManager.forceCheck();
            const status = statusBarManager.getStatus();
            
            const actions = status.isOnline ? 
                ['Ver Cache', 'Limpar Cache'] : 
                ['Iniciar Serviços', 'Ajuda'];
                
            const choice = await vscode.window.showQuickPick(actions, {
                placeHolder: 'Escolha uma ação'
            });
            
            switch (choice) {
                case 'Ver Cache':
                    vscode.commands.executeCommand('assistente.verCache');
                    break;
                case 'Limpar Cache':
                    vscode.commands.executeCommand('assistente.limparCache');
                    break;
                case 'Iniciar Serviços':
                    vscode.commands.executeCommand('assistente.iniciarServicos');
                    break;
                case 'Ajuda':
                    vscode.env.openExternal(vscode.Uri.parse('https://github.com/seu-repo/assistente-ia-offline'));
                    break;
            }
        }
    });

    // comando pra ver estatisticas do cache
    const verCache = vscode.commands.registerCommand('assistente.verCache', async () => {
        try {
            const response = await axios.get(`${ConfigManager.getBackendUrl()}/cache/stats`);
            const stats = response.data;
            
            const message = `📊 Estatísticas do Cache:
• Entradas: ${stats.total_entries}
• Tamanho: ${(stats.memory_size_bytes / 1024).toFixed(1)} KB
• Arquivos no disco: ${stats.disk_files}
• TTL padrão: ${stats.default_ttl}s`;

            NotificationManager.showInfo(message);
            
        } catch (error: any) {
            NotificationManager.showError(`Erro ao obter estatísticas: ${error.message}`);
        }
    });

    // comando pra limpar cache
    const limparCache = vscode.commands.registerCommand('assistente.limparCache', async () => {
        const confirm = await vscode.window.showWarningMessage(
            'Tem certeza que deseja limpar todo o cache?',
            'Sim', 'Cancelar'
        );
        
        if (confirm === 'Sim') {
            try {
                await axios.delete(`${ConfigManager.getBackendUrl()}/cache`);
                NotificationManager.showInfo('Cache limpo com sucesso!');
            } catch (error: any) {
                NotificationManager.showError(`Erro ao limpar cache: ${error.message}`);
            }
        }
    });

    // registra todos os comandos
    context.subscriptions.push(
        explicarCodigo, 
        gerarFuncao, 
        gerarTestes, 
        iniciarServicos,
        toggleStatus,
        verCache,
        limparCache
    );
}

function getLanguageFromDocument(document: vscode.TextDocument): string {
    // mapeia linguagens do vscode pra formato do backend
    const languageMap: { [key: string]: string } = {
        'python': 'python',
        'javascript': 'javascript',
        'typescript': 'javascript',
        'java': 'java',
        'cpp': 'cpp',
        'c': 'cpp'
    };
    
    return languageMap[document.languageId] || 'text';
}

function showExplanationPanel(explanation: string, code: string, language: string) {
    // cria painel webview pra mostrar explicacao
    const panel = vscode.window.createWebviewPanel(
        'assistente-explanation',
        'Explicação do Código',
        vscode.ViewColumn.Beside,
        {
            enableScripts: true
        }
    );

    panel.webview.html = getExplanationHtml(explanation, code, language);
}

function showTestsInNewDocument(tests: string, language: string) {
    // cria novo documento com os testes gerados
    vscode.workspace.openTextDocument({
        content: tests,
        language: language
    }).then(document => {
        vscode.window.showTextDocument(document);
    });
}

function getExplanationHtml(explanation: string, code: string, language: string): string {
    return `
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Explicação do Código</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                margin: 20px;
                background-color: var(--vscode-editor-background);
                color: var(--vscode-editor-foreground);
            }
            .code-block {
                background-color: var(--vscode-textBlockQuote-background);
                border: 1px solid var(--vscode-textBlockQuote-border);
                border-radius: 4px;
                padding: 15px;
                margin: 10px 0;
                font-family: 'Courier New', monospace;
                overflow-x: auto;
            }
            .explanation {
                background-color: var(--vscode-textPreformat-background);
                border-left: 4px solid var(--vscode-textLink-foreground);
                padding: 15px;
                margin: 10px 0;
                border-radius: 0 4px 4px 0;
            }
            h2 {
                color: var(--vscode-textLink-foreground);
                border-bottom: 2px solid var(--vscode-textLink-foreground);
                padding-bottom: 5px;
            }
        </style>
    </head>
    <body>
        <h2>Código Analisado (${language})</h2>
        <div class="code-block">${escapeHtml(code)}</div>
        
        <h2>Explicação</h2>
        <div class="explanation">${escapeHtml(explanation)}</div>
    </body>
    </html>
    `;
}

function escapeHtml(text: string): string {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

export function deactivate(): Thenable<void> | undefined {
    console.log('Desativando extensao Assistente de IA Offline');
    
    if (statusBarManager) {
        statusBarManager.dispose();
    }
    
    if (!client) {
        return undefined;
    }
    return client.stop();
}