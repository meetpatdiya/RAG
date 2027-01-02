import os
from dotenv import load_dotenv
from google import genai
import time
from google.genai import types,errors

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL")


def generate_answer(question, chunks,max_retries=3,delay=2):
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

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.1),
            )
            return response.text
        except errors.APIError as e:
            if e.code in (429, 500, 503):
                if attempt < max_retries - 1:
                    wait = delay * (2 ** attempt)
                    print(f"Gemini API busy ({e.code}). Retrying in {wait}s...")
                    time.sleep(wait)
                    continue
                if e.code == 429:
                    return "Gemini API rate limit reached. Please wait a moment and try again."
                return f"Gemini service is temporarily unavailable (error {e.code}). Please try again."
            return f"Gemini API error ({e.code}): {e.message}"
        except Exception as e:
            return f"Unexpected error while generating answer: {e}"


