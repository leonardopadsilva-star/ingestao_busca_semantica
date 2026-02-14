# Sistema de Ingestão e Busca de PDFs com LangChain e PostgreSQL

Sistema completo para ingestão de documentos PDF e busca semântica usando LangChain, PostgreSQL com pgVector e OpenAI.

## 📋 Requisitos

- Python 3.8+
- Docker e Docker Compose
- Conta OpenAI com API Key

## 🚀 Instalação

### 1. Clone o repositório ou navegue até o diretório do projeto

```bash
cd langchain
```

### 2. Instale as dependências Python

**No Windows (PowerShell/CMD):**
```bash
python -m pip install -r requirements.txt
```

**No Linux/Mac:**
```bash
pip install -r requirements.txt
```

**Nota:** Se `pip` não for reconhecido, use sempre `python -m pip` ou `py -m pip` no Windows.

### 3. Configure as variáveis de ambiente

Copie o arquivo de exemplo e configure suas credenciais:

```bash
# No Windows (PowerShell)
Copy-Item env.example .env

# No Linux/Mac
cp env.example .env
```

Edite o arquivo `.env` e adicione sua API Key da OpenAI:

```
OPENAI_API_KEY=sua_api_key_aqui
```

### 4. Inicie o Docker Desktop (Windows/Mac)

**⚠️ IMPORTANTE:** Antes de usar o Docker Compose, você precisa iniciar o Docker Desktop:

1. Abra o **Docker Desktop** no Windows (procure por "Docker Desktop" no menu Iniciar)
2. Aguarde o Docker Desktop iniciar completamente (ícone na bandeja do sistema ficará estável)
3. Verifique se o Docker está rodando:
   ```bash
   docker ps
   ```

Se você não tiver o Docker Desktop instalado, baixe em: https://www.docker.com/products/docker-desktop

### 5. Inicie o banco de dados PostgreSQL com Docker

```bash
docker-compose up -d
```

Aguarde alguns segundos para o banco estar totalmente inicializado. Você pode verificar o status com:

```bash
docker-compose ps
```

## 📚 Uso

### Ingestão de PDFs

Para ingerir um arquivo PDF no banco de dados:

```bash
python src/ingest.py ./pdf_test.pdf ( USADO PARA)
```

Exemplo:
```bash
python src/ingest.py documentos/meu_documento.pdf
```

O script irá:
- Carregar o PDF
- Dividir em chunks de texto
- Gerar embeddings usando OpenAI (text-embedding-3-small)
- Salvar no PostgreSQL com pgVector

### Busca via CLI

#### Modo Interativo

Execute sem argumentos para entrar no modo interativo:

#### Modo de Linha de Comando

Faça uma pergunta diretamente:

```bash
python src/chat.py "Qual é o tema principal do documento?"
```

## 🔧 Configuração

### Variáveis de Ambiente

As seguintes variáveis podem ser configuradas no arquivo `.env`:

- `OPENAI_API_KEY`: Sua API Key da OpenAI (obrigatória)
- `POSTGRES_HOST`: Host do PostgreSQL (padrão: localhost)
- `POSTGRES_PORT`: Porta do PostgreSQL (padrão: 5432)
- `POSTGRES_USER`: Usuário do PostgreSQL (padrão: postgres)
- `POSTGRES_PASSWORD`: Senha do PostgreSQL (padrão: postgres)
- `POSTGRES_DB`: Nome do banco de dados (padrão: langchain_db)
- `COLLECTION_NAME`: Nome da coleção no vector store (padrão: pdf_documents)

### Modelos

- **Embeddings**: `text-embedding-3-small` (OpenAI)
- **LLM**: `gpt-4o-mini` (Nota: O modelo `gpt-5-nano` mencionado não existe ainda. Quando disponível, altere no arquivo `query.py`)


## 🛠️ Solução de Problemas

### Erro: "unable to get image" ou "dockerDesktopLinuxEngine: O sistema não pode encontrar o arquivo especificado"

**Solução:** O Docker Desktop não está rodando. 

1. Abra o **Docker Desktop** no Windows
2. Aguarde até que o ícone na bandeja do sistema mostre que está rodando
3. Verifique com: `docker ps`
4. Tente novamente: `docker-compose up -d`

### Erro de conexão com o banco de dados

Certifique-se de que o Docker Compose está rodando:

```bash
docker-compose up -d
docker-compose ps
```

Verifique também se o Docker Desktop está iniciado.

### Erro de API Key

Verifique se o arquivo `.env` existe e contém a `OPENAI_API_KEY` válida.

### Erro ao carregar PDF

Certifique-se de que o caminho do arquivo está correto e o arquivo é um PDF válido.

## 📝 Notas

- O sistema usa `similarity_search_with_score` para encontrar os documentos mais relevantes
- Por padrão, são retornados os 10 documentos mais similares (k=10)
- Os chunks têm tamanho de 1000 caracteres com overlap de 200 caracteres

## 🛑 Parar o Banco de Dados

Para parar o banco de dados:

```bash
docker-compose down
```

Para parar e remover os volumes (apaga os dados):

```bash
docker-compose down -v
```

