import os
import chromadb

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "chroma_db")
COLLECTION_NAME = "rag_chunks"

client = chromadb.PersistentClient(path=DB_PATH)
collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"},
)


def store_vectors(chunks, vectors):
    """Store chunk texts, metadata, and their embedding vectors in ChromaDB."""
    if not chunks:
        return collection.count()
    if len(chunks) != len(vectors):
        raise ValueError("chunks and vectors must have the same length")

    ids = [f"{c['source']}_p{c['page']}_c{c['chunk_id']}" for c in chunks]
    documents = [c["text"] for c in chunks]
    metadatas = [
        {
            "source": c["source"],
            "page": c["page"],
            "chunk_id": c["chunk_id"],
        }
        for c in chunks
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=vectors,
        metadatas=metadatas,
    )
    return collection.count()


def get_indexed_sources():
    """Return the set of source filenames already stored in ChromaDB."""
    existing = collection.get(include=["metadatas"])
    return {meta["source"] for meta in existing["metadatas"] if meta and "source" in meta}


def search_vectors(query_vector, top_k=3):
    """Find the top_k most similar chunks for a given query embedding vector."""
    results = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k,
    )

    matches = []
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]

    for doc, meta, distance in zip(docs, metas, distances):
        matches.append({
            "text": doc,
            "source": meta["source"],
            "page": meta["page"],
            "chunk_id": meta["chunk_id"],
            "distance": distance,
        })

    return matches
