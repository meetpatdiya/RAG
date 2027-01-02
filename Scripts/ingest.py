import os
import sys

# Ensure project root is on sys.path when running `python Scripts/ingest.py` directly
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.loader import load_pdfs
from src.chunker import create_chhunks
from src.embedding import embed_texts
from src.vector_store import get_indexed_sources, store_vectors


def ingest(folder_name):
    """Run load -> chunk -> embed -> store for new files in a folder relative to project root."""
    pages = load_pdfs(folder_name)
    if not pages:
        print(f"No supported documents found in '{folder_name}'.")
        return

    indexed_sources = get_indexed_sources()
    new_pages = []
    skipped_files = set()

    for page in pages:
        filename = page["filename"]
        if filename in indexed_sources:
            skipped_files.add(filename)
        else:
            new_pages.append(page)

    for filename in sorted(skipped_files):
        print(f"Already embedded (skipping): {filename}")

    if not new_pages:
        print("No new documents to embed.")
        return

    chunks = create_chhunks(new_pages)
    chunk_texts = [c["text"] for c in chunks]

    vectors = embed_texts(chunk_texts, task_type="RETRIEVAL_DOCUMENT")
    print(f"Chunks: {len(chunks)}, Vectors: {len(vectors)}, Vector size: {len(vectors[0])}")

    total = store_vectors(chunks, vectors)
    print(f"Stored {total} total vectors in ChromaDB.")


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else input("Folder name (relative to root, default 'data'): ").strip() or "data"
    ingest(folder)
