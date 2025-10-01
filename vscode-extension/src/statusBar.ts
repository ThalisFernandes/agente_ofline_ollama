/**
 * Gerenciador da barra de status do VSCode
 * Mostra informacoes sobre o assistente e permite acoes rapidas
 */

import * as vscode from 'vscode';
import axios from 'axios';
import { ConfigManager } from './configManager';

export interface StatusInfo {
    isOnline: boolean;
    message: string;
    tooltip: string;
}

export class StatusBarManager {
    private statusBarItem: vscode.StatusBarItem;
    private checkInterval: NodeJS.Timeout | undefined;
    private lastStatus: StatusInfo = { isOnline: false, message: '', tooltip: '' };

    constructor() {
        this.statusBarItem = vscode.window.createStatusBarItem(
            vscode.StatusBarAlignment.Right, 
            100
        );
        
        // comando pra quando clica no status bar
        this.statusBarItem.command = 'assistente.toggleStatus';
        this.statusBarItem.show();
        
        // inicia verificação periodica
        this.startPeriodicCheck();
        
        // primeira verificação
        this.checkStatus();
    }

    private startPeriodicCheck() {
        // verifica a cada 30 segundos
        this.checkInterval = setInterval(() => {
            this.checkStatus();
        }, 30000);
    }

    private async checkStatus() {
        try {
            const backendUrl = ConfigManager.getBackendUrl();
            const response = await axios.get(`${backendUrl}/health`, { 
                timeout: 5000 
            });

            if (response.data.status === 'healthy') {
                const services = response.data.services;
                const ollamaOnline = services?.ollama?.status === 'online';
                const mistralAvailable = services?.ollama?.mistral_available;

                if (ollamaOnline && mistralAvailable) {
                    this.updateStatus({
                        isOnline: true,
                        message: '$(check) IA Assistant',
                        tooltip: 'Assistente IA Online - Ollama e Mistral funcionando'
                    });
                } else if (ollamaOnline) {
                    this.updateStatus({
                        isOnline: false,
                        message: '$(warning) IA Assistant',
                        tooltip: 'Ollama online mas Mistral não disponível'
                    });
                } else {
                    this.updateStatus({
                        isOnline: false,
                        message: '$(x) IA Assistant',
                        tooltip: 'Ollama offline'
                    });
                }
            } else {
                this.updateStatus({
                    isOnline: false,
                    message: '$(warning) IA Assistant',
                    tooltip: 'Backend com problemas'
                });
            }

        } catch (error: any) {
            this.updateStatus({
                isOnline: false,
                message: '$(x) IA Assistant',
                tooltip: `Erro: ${error.message}`
            });
        }
    }

    private updateStatus(status: StatusInfo) {
        this.lastStatus = status;
        this.statusBarItem.text = status.message;
        this.statusBarItem.tooltip = status.tooltip;
        
        // muda cor baseado no status
        this.statusBarItem.color = status.isOnline ? 
            new vscode.ThemeColor('statusBarItem.foreground') : 
            new vscode.ThemeColor('statusBarItem.errorForeground');
    }

    public async forceCheck(): Promise<void> {
        // mostra status de verificação
        this.statusBarItem.text = '$(sync~spin) Verificando...';
        this.statusBarItem.tooltip = 'Verificando status dos serviços...';
        
        await this.checkStatus();
    }

    public getStatus(): StatusInfo {
        return this.lastStatus;
    }

    public dispose() {
        if (this.checkInterval) {
            clearInterval(this.checkInterval);
        }
        this.statusBarItem.dispose();
    }
}

// funcoes auxiliares pra mostrar notificacoes
export class NotificationManager {
    private static lastNotification: number = 0;
    private static readonly NOTIFICATION_COOLDOWN = 5000; // 5 segundos

    public static showInfo(message: string, ...actions: string[]): Thenable<string | undefined> {
        return vscode.window.showInformationMessage(`🤖 ${message}`, ...actions);
    }

    public static showWarning(message: string, ...actions: string[]): Thenable<string | undefined> {
        return vscode.window.showWarningMessage(`⚠️ ${message}`, ...actions);
    }

    public static showError(message: string, ...actions: string[]): Thenable<string | undefined> {
        return vscode.window.showErrorMessage(`❌ ${message}`, ...actions);
    }

    public static showProgress<T>(
        title: string,
        task: (progress: vscode.Progress<{ message?: string; increment?: number }>) => Thenable<T>
    ): Thenable<T> {
        return vscode.window.withProgress(
            {
                location: vscode.ProgressLocation.Notification,
                title: `🤖 ${title}`,
                cancellable: false
            },
            task
        );
    }

    // evita spam de notificacoes
    public static throttledInfo(message: string): void {
        const now = Date.now();
        if (now - this.lastNotification > this.NOTIFICATION_COOLDOWN) {
            this.showInfo(message);
            this.lastNotification = now;
        }
    }
}

// utilitarios pra configuracao
export class ConfigManager {
    public static getBackendUrl(): string {
        const config = vscode.workspace.getConfiguration('assistente');
        return config.get<string>('backendUrl', 'http://localhost:8000');
    }

    public static getModelTemperature(): number {
        const config = vscode.workspace.getConfiguration('assistente');
        return config.get<number>('modelTemperature', 0.7);
    }

    public static getMaxTokens(): number {
        const config = vscode.workspace.getConfiguration('assistente');
        return config.get<number>('maxTokens', 2048);
    }

    public static getAutoStart(): boolean {
        const config = vscode.workspace.getConfiguration('assistente');
        return config.get<boolean>('autoStart', true);
    }

    public static async updateConfig(key: string, value: any): Promise<void> {
        const config = vscode.workspace.getConfiguration('assistente');
        await config.update(key, value, vscode.ConfigurationTarget.Global);
    }
}