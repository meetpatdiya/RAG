import os

os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

try:
    model = SentenceTransformer(MODEL_NAME, local_files_only=True)
except OSError:
    model = SentenceTransformer(MODEL_NAME)


def embed_texts(texts, task_type="RETRIEVAL_DOCUMENT", batch_size=32):
    """Embed a list of strings locally using BAAI/bge-small-en-v1.5 and return a list of vectors."""
    if not texts:
        return []

    if task_type not in ("RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"):
        raise ValueError("task_type must be 'RETRIEVAL_DOCUMENT' or 'RETRIEVAL_QUERY'")

    if task_type == "RETRIEVAL_QUERY":
        inputs = [QUERY_PREFIX + text for text in texts]
    else:
        inputs = texts

    embeddings = model.encode(
        inputs,
        batch_size=batch_size,
        normalize_embeddings=True,
    )

    return embeddings.tolist()
