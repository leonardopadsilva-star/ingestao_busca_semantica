
import os
import sys
import time
import hashlib
from typing import List
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from langchain_core.documents import Document

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "langchain_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "pdf_documents")


CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "250"))
MIN_CHUNK_SIZE = 100 
BATCH_SIZE = 100  


CONNECTION_STRING = (
    f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)


def calculate_file_hash(file_path: str) -> str:
    """Calcula hash do arquivo para evitar reingestão."""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def clean_text(text: str) -> str:
    """Remove espaços excessivos e caracteres problemáticos."""
    if not text:
        return ""

    text = " ".join(text.split())

    text = " ".join(text.splitlines())
    return text.strip()


def enrich_metadata(documents: List[Document], pdf_path: str, file_hash: str) -> List[Document]:
    """Adiciona metadados enriquecidos aos documentos."""
    file_name = os.path.basename(pdf_path)
    enriched_docs = []
    
    for i, doc in enumerate(documents):
        cleaned_text = clean_text(doc.page_content)
        
        if len(cleaned_text) < MIN_CHUNK_SIZE:
            continue
        
        metadata = doc.metadata.copy()
        metadata.update({
            "source_file": file_name,
            "file_path": pdf_path,
            "file_hash": file_hash,
            "chunk_index": i,
            "text_length": len(cleaned_text),
        })
        
       
        new_doc = Document(page_content=cleaned_text, metadata=metadata)
        enriched_docs.append(new_doc)
    
    return enriched_docs


def ingest_pdf(pdf_path: str):
    """Ingere um PDF no banco de dados com otimizações de velocidade e precisão."""
    start_time = time.time()
    
    if not os.path.exists(pdf_path):
        print(f"Erro: Arquivo {pdf_path} não encontrado.")
        sys.exit(1)
    
    if not pdf_path.lower().endswith('.pdf'):
        print(f"Erro: O arquivo deve ser um PDF.")
        sys.exit(1)
    
    if not OPENAI_API_KEY:
        print("Erro: OPENAI_API_KEY não configurada no arquivo .env")
        sys.exit(1)
    
    
    print(f"📄 Calculando hash do arquivo...")
    file_hash = calculate_file_hash(pdf_path)
    print(f"   Hash: {file_hash[:16]}...")
    
    
    print(f"\n📖 Carregando PDF: {os.path.basename(pdf_path)}")
    try:
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()
    except Exception as e:
        print(f"Erro ao carregar PDF: {str(e)}")
        sys.exit(1)
    
    if not documents:
        print("Nenhum conteúdo extraído do PDF.")
        sys.exit(1)
    
    print(f"Total de páginas carregadas: {len(documents)}")
    
    print(f"  Dividindo documento em chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=[
            "\n\n", 
            "\n",    
            ". ",   
            " ",    
            "",     
        ],
    )
    
    splits = text_splitter.split_documents(documents)
    print(f"   Chunks criados: {len(splits)}")
    
    print(f"\n🔧 Processando e enriquecendo metadados...")
    enriched_splits = enrich_metadata(splits, pdf_path, file_hash)
    print(f"Chunks válidos após filtro: {len(enriched_splits)}")
    
    if not enriched_splits:
        print("Error: Nenhum chunk válido após processamento.")
        sys.exit(1)
    
    # Configurar embeddings com batch processing
    print(f"\n🤖 Configurando embeddings...")
    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=OPENAI_API_KEY,
        chunk_size=BATCH_SIZE,  # Processar em lotes
    )
    
    # Inserir no banco de dados
    print(f"\n💾 Conectando ao banco de dados e salvando vetores...")
    try:
        vectorstore = PGVector.from_documents(
            documents=enriched_splits,
            embedding=embeddings,
            collection_name=COLLECTION_NAME,
            connection=CONNECTION_STRING,
            use_jsonb=True,
            pre_delete_collection=False,  # Não deletar dados existentes
        )
        print(f"✅ {len(enriched_splits)} chunks salvos com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao salvar no banco: {str(e)}")
        sys.exit(1)
    
    # Estatísticas finais
    elapsed_time = time.time() - start_time
    avg_time_per_chunk = elapsed_time / len(enriched_splits) if enriched_splits else 0
    
    print(f"\n📊 Estatísticas:")
    print(f"   Tempo total: {elapsed_time:.2f}s")
    print(f"   Tempo médio por chunk: {avg_time_per_chunk:.3f}s")
    print(f"   Chunks por segundo: {len(enriched_splits) / elapsed_time:.2f}")
    print(f"\n✅ Ingestão concluída com sucesso!")


if __name__ == "__main__":
    pdf_path = sys.argv[1]
    ingest_pdf(pdf_path)

