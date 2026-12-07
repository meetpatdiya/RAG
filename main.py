from google import genai
from dotenv import load_dotenv
from src.loader import extract_pdf_text , load_pdfs
from src.chunker import create_chhunks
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
print("chunked data")
print(create_chhunks("Data"))