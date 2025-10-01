import * as vscode from 'vscode';
import * as path from 'path';
import { LanguageClient, LanguageClientOptions, ServerOptions } from 'vscode-languageclient/node';
import axios from 'axios';

let client: LanguageClient;

// funcao pra ativar a extensao
export function activate(context: vscode.ExtensionContext) {
    console.log('Assistente de Código Offline ativado!');

    // configuracoes da extensao
    const config = vscode.workspace.getConfiguration('assistente');
    const backendUrl = config.get<string>('backendUrl', 'http://localhost:8000');

    // inicia servidor LSP
    startLanguageServer(context);

    // registra comandos
    registerCommands(context, backendUrl);

    // auto-start se configurado
    if (config.get<boolean>('autoStart', false)) {
        vscode.commands.executeCommand('assistente.iniciarServicos');
    }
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

function registerCommands(context: vscode.ExtensionContext, backendUrl: string) {
    // comando pra explicar codigo selecionado
    const explicarCodigo = vscode.commands.registerCommand('assistente.explicarCodigo', async () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            vscode.window.showErrorMessage('Nenhum editor ativo');
            return;
        }

        const selection = editor.selection;
        const selectedText = editor.document.getText(selection);
        
        if (!selectedText.trim()) {
            vscode.window.showErrorMessage('Nenhum código selecionado');
            return;
        }

        const language = getLanguageFromDocument(editor.document);
        
        try {
            vscode.window.showInformationMessage('Explicando código...');
            
            const response = await axios.post(`${backendUrl}/explain`, {
                code: selectedText,
                language: language,
                context: 'Código selecionado no VSCode'
            });

            if (response.data && response.data.explanation) {
                // mostra explicacao em painel
                showExplanationPanel(response.data.explanation, selectedText, language);
            }
        } catch (error) {
            vscode.window.showErrorMessage(`Erro ao explicar código: ${error}`);
        }
    });

    // comando pra gerar funcao a partir de prompt
    const gerarFuncao = vscode.commands.registerCommand('assistente.gerarFuncao', async () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            vscode.window.showErrorMessage('Nenhum editor ativo');
            return;
        }

        const prompt = await vscode.window.showInputBox({
            prompt: 'Descreva a função que deseja gerar',
            placeHolder: 'Ex: função que calcula fibonacci recursivamente'
        });

        if (!prompt) {
            return;
        }

        const language = getLanguageFromDocument(editor.document);
        
        try {
            vscode.window.showInformationMessage('Gerando função...');
            
            const response = await axios.post(`${backendUrl}/complete`, {
                code: `# ${prompt}`,
                language: language
            });

            if (response.data && response.data.suggestion) {
                // insere codigo na posicao do cursor
                const position = editor.selection.active;
                editor.edit(editBuilder => {
                    editBuilder.insert(position, response.data.suggestion);
                });
            }
        } catch (error) {
            vscode.window.showErrorMessage(`Erro ao gerar função: ${error}`);
        }
    });

    // comando pra gerar testes unitarios
    const gerarTestes = vscode.commands.registerCommand('assistente.gerarTestes', async () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            vscode.window.showErrorMessage('Nenhum editor ativo');
            return;
        }

        const selection = editor.selection;
        const selectedText = editor.document.getText(selection);
        
        if (!selectedText.trim()) {
            vscode.window.showErrorMessage('Selecione uma função para gerar testes');
            return;
        }

        const functionName = await vscode.window.showInputBox({
            prompt: 'Nome da função (opcional)',
            placeHolder: 'Ex: calcular_fibonacci'
        });

        const language = getLanguageFromDocument(editor.document);
        
        try {
            vscode.window.showInformationMessage('Gerando testes...');
            
            const response = await axios.post(`${backendUrl}/testgen`, {
                function_code: selectedText,
                language: language,
                function_name: functionName || 'função'
            });

            if (response.data && response.data.tests) {
                // mostra testes em novo documento
                showTestsInNewDocument(response.data.tests, language);
            }
        } catch (error) {
            vscode.window.showErrorMessage(`Erro ao gerar testes: ${error}`);
        }
    });

    // comando pra iniciar servicos
    const iniciarServicos = vscode.commands.registerCommand('assistente.iniciarServicos', async () => {
        try {
            // verifica se backend ta rodando
            const healthResponse = await axios.get(`${backendUrl}/health`, { timeout: 5000 });
            
            if (healthResponse.data.status === 'ok') {
                const ollamaStatus = healthResponse.data.ollama_connection === 'ok' ? '✅' : '❌';
                vscode.window.showInformationMessage(
                    `Serviços do assistente: ✅ Backend | ${ollamaStatus} Ollama`
                );
            }
        } catch (error) {
            vscode.window.showErrorMessage(
                'Erro ao conectar com os serviços. Verifique se o backend e Ollama estão rodando.'
            );
        }
    });

    // registra todos os comandos
    context.subscriptions.push(explicarCodigo, gerarFuncao, gerarTestes, iniciarServicos);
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

// funcao pra desativar a extensao
export function deactivate(): Thenable<void> | undefined {
    if (!client) {
        return undefined;
    }
    return client.stop();
}