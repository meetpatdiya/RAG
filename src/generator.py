import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL")


def generate_answer(question, chunks):
    """Generate a grounded answer from Gemini using only the retrieved chunks."""
    if not chunks:
        return "I don't have enough context to answer that question."

    context = "\n\n".join(
        f"[Source: {c['source']}, Page: {c['page']}]\n{c['text']}"
        for c in chunks
    )

    prompt = (
        "You are a helpful RAG assistant. Answer the user's question using ONLY "
        "the context below. If the answer is not in the context, say "
        "\"I don't know based on the provided documents.\" "
        "Cite the source filename and page number when relevant.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )
    return response.text
