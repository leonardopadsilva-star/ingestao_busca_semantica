"""
Script CLI para chat interativo com busca de informações no banco de dados.
"""
import sys
from search import query_database


def interactive_mode():
    print("\n" + "="*60)
    print("Sistema de busca de pdfs")
    print("="*60)
    print("Digite suas perguntas. Digite 'sair' ou 'exit' para encerrar.")
    print("="*60 + "\n")
    
    while True:
        try:
            query = input("Pergunta: ").strip()
            
            if not query:
                continue
            
            if query.lower() in ['sair', 'exit', 'quit']:
                print("Encerrando...")
                break
            
            print("\nBuscando resposta...")
            answer = query_database(query)
            print(f"\nResposta: {answer}\n")
            print("-"*60 + "\n")
        
        except KeyboardInterrupt:
            print("\n\nEncerrando...")
            break
        except Exception as e:
            print(f"\nErro: {str(e)}\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        print(f"Pergunta: {query}\n")
        print("Buscando resposta...")
        answer = query_database(query)
        print(f"\nResposta: {answer}")
    else:
        interactive_mode()

