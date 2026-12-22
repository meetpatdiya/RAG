from google import genai
from dotenv import load_dotenv
from src.loader import extract_pdf_text , load_pdfs
from src.embedding import embed_texts
from src.chunker import create_chhunks
from src.vector_store import store_vectors , search_vectors
from src.generator import generate_answer
import os

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
gemini_model = os.getenv("GEMINI_MODEL")



# vectors = embed_texts(chunk_texts, task_type="RETRIEVAL_DOCUMENT")
# print(f"Chunks: {len(chunks)}, Vectors: {len(vectors)}, Vector size: {len(vectors[0])}")

# total = store_vectors(chunks,vectors)
# print(f"Stored {total} vectors in ChromaDB")

question = "How can RAG be employed?"
query_vector = embed_texts([question], task_type="RETRIEVAL_QUERY")[0]
results = search_vectors(query_vector, top_k=3)

for r in results:
    print(r["source"], f"p.{r['page']}", f"dist={r['distance']:.3f}")
    print(r["text"])
    print("---")

answer = generate_answer(question,results)
print("Answer:",answer)