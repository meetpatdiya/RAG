from src.loader import load_pdfs
import re, unicodedata

def clean_text(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"-\n(\w)", r"\1", text)
    text = re.sub(r"\s*\n\s*", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()

def create_chhunks(foldername, chunk_size=500, overlap=100):
    """Load documents from foldername (relative to project root) and split into overlapping chunks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and < chunk_size")

    pages = load_pdfs(foldername)
    chunked_data = []
    chunk_id = 1

    for page in pages:
        text = clean_text(page["text"])
        if not text:
            continue

        start = 0
        text_len = len(text)

        while start < text_len:
            end = min(start + chunk_size, text_len)

            # Avoid cutting a word in half when not at the end of the page
            if end < text_len:
                split_at = text.rfind(" ", start + chunk_size // 2, end)
                if split_at != -1:
                    end = split_at

            chunk = text[start:end].strip()
            if chunk:
                chunked_data.append({
                    "text": chunk,
                    "source": page["filename"],
                    "page": page["page_number"],
                    "chunk_id": chunk_id,
                })
                chunk_id += 1

            if end >= text_len:
                break

            next_start = end - overlap
            if next_start > start and text[next_start - 1] != " ":
                space_idx = text.find(" ", next_start, end)
                if space_idx != -1:
                    next_start = space_idx + 1
            start = next_start if next_start > start else end

    return chunked_data
