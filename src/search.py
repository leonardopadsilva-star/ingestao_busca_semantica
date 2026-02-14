"""
Módulo para buscar informações no banco de dados usando perguntas em linguagem natural.
"""
import os
import sys
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_postgres import PGVector
from langchain_core.prompts import PromptTemplate


load_dotenv()

# Configurações
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "langchain_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "pdf_documents")

# String de conexão (força driver psycopg v3)
CONNECTION_STRING = (
    f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)


def setup_vectorstore():
    if not OPENAI_API_KEY:
        print("Erro: api key openai não configurada no arquivo .env")
        sys.exit(1)
    
    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=OPENAI_API_KEY
    )
    
    vectorstore = PGVector(
        embeddings=embeddings,
        collection_name=COLLECTION_NAME,
        connection=CONNECTION_STRING,
        use_jsonb=True,
    )
    
    return vectorstore


def query_database(query: str, k: int = 10):
    vectorstore = setup_vectorstore()
    
    docs_with_scores = vectorstore.similarity_search_with_score(query, k=k)
    
    if not docs_with_scores:
        return "Nenhum documento encontrado no banco de dados. Por favor, execute o script de ingestão primeiro."

    context = "\n\n".join([doc.page_content for doc, score in docs_with_scores])
    
    template = """Você é um assistente que responde perguntas baseado apenas no contexto fornecido abaixo.
     Use APENAS as informações do contexto para responder. Se a resposta não estiver no contexto, diga Não tenho informações necessárias para responder sua pergunta..

Contexto:
{context}

Pergunta: {question}

Resposta:"""
    
    prompt = PromptTemplate(
        template=template,
        input_variables=["context", "question"]
    )


    llm = ChatOpenAI(
        model="gpt-5-nano",
        temperature=0,
        openai_api_key=OPENAI_API_KEY
    )
    
    formatted_prompt = prompt.format(context=context, question=query)
    response = llm.invoke(formatted_prompt)
    
    return response.content

