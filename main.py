from Scripts.ingest import ingest
from src.embedding import embed_texts
from src.vector_store import search_vectors
from src.generator import generate_answer


def main():
    ingest("Data")

    print("\nRAG assistant ready. Type 'exit' or 'quit' to leave.")
    while True:
        try:
            question = input("\nAsk a question: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("exit", "quit", "q"):
            print("Goodbye!")
            break

        query_vector = embed_texts([question], task_type="RETRIEVAL_QUERY")[0]
        results = search_vectors(query_vector, top_k=5)
        answer = generate_answer(question, results)
        print(f"\nAnswer:\n{answer}")


if __name__ == "__main__":
    main()
