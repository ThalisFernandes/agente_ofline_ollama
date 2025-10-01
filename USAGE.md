# 📖 Guia de Uso - Assistente de IA Offline

Este guia mostra como usar todas as funcionalidades do Assistente de IA Offline de forma eficiente.

## 🎯 Comandos Principais

### 1. Explicar Código (`assistente.explicarCodigo`)

**Como usar:**
1. Selecione o código que deseja explicar
2. Pressione `Ctrl+Shift+P`
3. Digite "Assistente IA: Explicar Código"
4. Aguarde a explicação aparecer em uma nova aba

**Exemplo:**
```python
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)
```

**Resultado esperado:**
- Explicação do algoritmo quicksort
- Como funciona a recursão
- Complexidade temporal e espacial
- Casos de uso recomendados

### 2. Gerar Função (`assistente.gerarFuncao`)

**Como usar:**
1. Escreva um comentário descrevendo a função desejada
2. Posicione o cursor após o comentário
3. Execute "Assistente IA: Gerar Função"
4. A função será inserida automaticamente

**Exemplo:**
```python
# cria uma funcao que valida se um email eh valido usando regex
```

**Resultado esperado:**
```python
import re

def validar_email(email):
    """
    Valida se um email é válido usando regex
    
    Args:
        email (str): Email a ser validado
        
    Returns:
        bool: True se válido, False caso contrário
    """
    padrao = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(padrao, email) is not None
```

### 3. Gerar Testes (`assistente.gerarTestes`)

**Como usar:**
1. Selecione a função para a qual deseja gerar testes
2. Execute "Assistente IA: Gerar Testes"
3. Os testes serão inseridos em uma nova aba

**Exemplo de função:**
```python
def calcular_imc(peso, altura):
    """Calcula o Índice de Massa Corporal"""
    if altura <= 0:
        raise ValueError("Altura deve ser maior que zero")
    return peso / (altura ** 2)
```

**Testes gerados:**
```python
import unittest
from unittest.mock import patch

class TestCalcularIMC(unittest.TestCase):
    
    def test_calculo_normal(self):
        """Testa cálculo com valores normais"""
        resultado = calcular_imc(70, 1.75)
        self.assertAlmostEqual(resultado, 22.86, places=2)
    
    def test_altura_zero(self):
        """Testa erro com altura zero"""
        with self.assertRaises(ValueError):
            calcular_imc(70, 0)
    
    def test_altura_negativa(self):
        """Testa erro com altura negativa"""
        with self.assertRaises(ValueError):
            calcular_imc(70, -1.75)

if __name__ == '__main__':
    unittest.main()
```

## 📊 Gerenciamento de Cache

### Ver Estatísticas do Cache

**Comando:** `assistente.verCache`

**Informações mostradas:**
- Número total de entradas
- Tamanho em memória (KB)
- Arquivos salvos no disco
- TTL padrão configurado

### Limpar Cache

**Comando:** `assistente.limparCache`

**Quando usar:**
- Cache muito grande
- Respostas desatualizadas
- Problemas de performance
- Limpeza de desenvolvimento

## 🔍 Status Bar e Monitoramento

### Indicadores de Status

| Ícone | Status | Significado |
|-------|--------|-------------|
| ✅ | Online | Todos os serviços funcionando |
| ⚠️ | Parcial | Ollama online, mas sem Mistral |
| ❌ | Offline | Serviços não disponíveis |
| 🔄 | Verificando | Testando conexões |

### Ações Rápidas (Clique no Status)

**Quando Online:**
- Ver Cache
- Limpar Cache

**Quando Offline:**
- Iniciar Serviços
- Ajuda

## ⚙️ Configurações Avançadas

### Configurações da Extensão

Acesse via `File > Preferences > Settings` e procure por "Assistente":

```json
{
    "assistente.backendUrl": "http://localhost:8000",
    "assistente.modelTemperature": 0.7,
    "assistente.maxTokens": 2000,
    "assistente.autoStart": true,
    "assistente.cacheEnabled": true,
    "assistente.logLevel": "info"
}
```

#### Parâmetros Explicados

- **backendUrl**: URL do servidor backend
- **modelTemperature**: Criatividade das respostas (0.0-1.0)
- **maxTokens**: Tamanho máximo das respostas
- **autoStart**: Iniciar LSP automaticamente
- **cacheEnabled**: Habilitar sistema de cache
- **logLevel**: Nível de detalhamento dos logs

### Ajustar Temperature

```json
{
    "assistente.modelTemperature": 0.1  // Mais preciso, menos criativo
    "assistente.modelTemperature": 0.5  // Balanceado (padrão)
    "assistente.modelTemperature": 0.9  // Mais criativo, menos preciso
}
```

### Configurar Timeout

Para conexões lentas, aumente o timeout:

```json
{
    "assistente.requestTimeout": 60000  // 60 segundos
}
```

## 🎨 Dicas de Uso Eficiente

### 1. Escreva Comentários Descritivos

**❌ Ruim:**
```python
# funcao
```

**✅ Bom:**
```python
# cria uma funcao que conecta ao banco de dados PostgreSQL 
# usando SQLAlchemy e retorna uma sessao ativa
```

### 2. Selecione Código Relevante

**❌ Ruim:** Selecionar arquivo inteiro

**✅ Bom:** Selecionar apenas a função ou classe específica

### 3. Use Context Clues

**Exemplo:**
```python
class Usuario:
    def __init__(self, nome, email):
        self.nome = nome
        self.email = email
    
    # gera um metodo que valida se o usuario eh admin
    # baseado em uma lista de emails de administradores
```

### 4. Aproveite o Cache

- Perguntas similares são respondidas instantaneamente
- Cache persiste entre sessões do VSCode
- Limpe o cache quando mudar configurações do modelo

## 🔧 Workflows Recomendados

### Workflow 1: Desenvolvimento TDD

1. **Escreva comentário** descrevendo a função
2. **Gere a função** com o assistente
3. **Gere testes** para a função
4. **Execute testes** e refine conforme necessário

### Workflow 2: Code Review

1. **Selecione código** complexo ou suspeito
2. **Peça explicação** detalhada
3. **Analise** a explicação para encontrar problemas
4. **Refatore** se necessário

### Workflow 3: Aprendizado

1. **Encontre código** que não entende
2. **Use explicação** para aprender
3. **Experimente variações** do código
4. **Gere testes** para consolidar o aprendizado

## 📝 Exemplos Práticos

### Exemplo 1: API REST com FastAPI

**Comentário:**
```python
# cria um endpoint POST /usuarios que recebe nome e email
# valida os dados, salva no banco e retorna o usuario criado
# inclui tratamento de erros e validacao de email
```

**Resultado:**
```python
from fastapi import HTTPException
from pydantic import BaseModel, EmailStr
import re

class UsuarioCreate(BaseModel):
    nome: str
    email: EmailStr

@app.post("/usuarios")
async def criar_usuario(usuario: UsuarioCreate):
    """
    Cria um novo usuário no sistema
    """
    try:
        # Validar nome
        if len(usuario.nome.strip()) < 2:
            raise HTTPException(
                status_code=400, 
                detail="Nome deve ter pelo menos 2 caracteres"
            )
        
        # Verificar se email já existe
        if db.query(Usuario).filter(Usuario.email == usuario.email).first():
            raise HTTPException(
                status_code=400, 
                detail="Email já cadastrado"
            )
        
        # Criar usuário
        novo_usuario = Usuario(
            nome=usuario.nome.strip(),
            email=usuario.email
        )
        
        db.add(novo_usuario)
        db.commit()
        db.refresh(novo_usuario)
        
        return novo_usuario
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
```

### Exemplo 2: Algoritmo de Machine Learning

**Código para explicar:**
```python
def kmeans(data, k, max_iters=100):
    centroids = data[np.random.choice(data.shape[0], k, replace=False)]
    
    for _ in range(max_iters):
        distances = np.sqrt(((data - centroids[:, np.newaxis])**2).sum(axis=2))
        labels = np.argmin(distances, axis=0)
        
        new_centroids = np.array([data[labels == i].mean(axis=0) for i in range(k)])
        
        if np.allclose(centroids, new_centroids):
            break
            
        centroids = new_centroids
    
    return centroids, labels
```

**Explicação gerada:**
- Implementação do algoritmo K-Means
- Inicialização aleatória dos centroides
- Processo iterativo de atribuição e atualização
- Critério de convergência
- Complexidade computacional

## 🚨 Limitações e Considerações

### Limitações do Modelo

- **Contexto limitado**: ~4000 tokens por requisição
- **Conhecimento**: Baseado no treinamento (sem acesso à internet)
- **Linguagens**: Melhor performance em Python, JavaScript, Java

### Boas Práticas

1. **Seja específico** nos comentários
2. **Divida problemas complexos** em partes menores
3. **Revise sempre** o código gerado
4. **Teste** as funções geradas
5. **Use o cache** para consultas repetidas

### Quando NÃO usar

- **Código crítico de segurança** (sempre revise)
- **Algoritmos proprietários** sensíveis
- **Código de produção** sem revisão
- **Sistemas financeiros** críticos

## 📞 Suporte e Troubleshooting

### Problemas Comuns

**Resposta muito lenta:**
- Verifique se Ollama está rodando
- Reduza `maxTokens` nas configurações
- Limpe o cache se estiver muito grande

**Código gerado incorreto:**
- Ajuste `temperature` para valor menor
- Seja mais específico no comentário
- Divida em problemas menores

**Extensão não responde:**
- Verifique status na barra inferior
- Recarregue janela do VSCode (`Ctrl+Shift+P` > "Reload Window")
- Verifique logs do backend

### Logs e Debug

**Ver logs do backend:**
```bash
tail -f backend/logs/app.log
```

**Debug da extensão:**
1. `Help > Toggle Developer Tools`
2. Aba `Console`
3. Procure por erros relacionados ao assistente

---

**Agora você está pronto para usar o Assistente de IA Offline de forma eficiente! 🚀**