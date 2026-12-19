from google import genai
from dotenv import load_dotenv
from src.loader import extract_pdf_text , load_pdfs
from src.embedding import embed_texts
from src.chunker import create_chhunks
from src.vector_store import store_vectors , search_vectors
import os

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
gemini_model = os.getenv("GEMINI_MODEL")

# for page in extract_pdf_text():
#     print(page)
#     print("*********")

# r = client.models.generate_content(model=gemini_model, contents="say hi")
# print(r.text)

# PdfData = load_pdfs("Data")
# print(PdfData)
pages = load_pdfs("Data")
chunks = create_chhunks(pages)
chunk_texts = [chunk["text"] for chunk in chunks]

vectors = embed_texts(chunk_texts, task_type="RETRIEVAL_DOCUMENT")
print(f"Chunks: {len(chunks)}, Vectors: {len(vectors)}, Vector size: {len(vectors[0])}")

# total = store_vectors(chunks,vectors)
# print(f"Stored {total} vectors in ChromaDB")

query_vector = embed_texts(["How can RAG be employed ?"], task_type="RETRIEVAL_QUERY")[0]
results = search_vectors(query_vector, top_k=3)
for r in results:
    print(r["source"], f"p.{r['page']}", f"dist={r['distance']:.3f}")
    print(r["text"])
    print("---")