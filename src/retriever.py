from src.embedding import embed_texts
from src.vector_store import search_vectors

def retrieve(question,k=4):
    query_vector = embed_texts([question], task_type="RETRIEVAL_QUERY")[0]
    return search_vectors(query_vector, top_k=k)