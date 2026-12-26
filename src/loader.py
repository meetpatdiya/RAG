import pymupdf as fitz
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
folder_path = os.path.join(BASE_DIR,"data")

def extract_pdf_text():

    extracted_data = []

    for filename in os.listdir(folder_path):

        if filename.endswith(".pdf"):

            file_path = os.path.join(folder_path, filename)
            pdf = fitz.open(file_path)  

            for page_number, page in enumerate(pdf):

                text = page.get_text()
                extracted_data.append({
                    "filename": filename,
                    "page_number": page_number + 1,
                    "text": text
                })

            pdf.close()
    return extracted_data

def load_pdfs(path):
    """Load .pdf and .txt files from a folder or single file relative to BASE_DIR."""
    target_path = os.path.join(BASE_DIR, path)
    if os.path.isfile(target_path):
        file_paths = [target_path]
    elif os.path.isdir(target_path):
        file_paths = [
            os.path.join(target_path, name)
            for name in os.listdir(target_path)
            if os.path.isfile(os.path.join(target_path, name))
        ]
    else:
        raise FileNotFoundError(f"File or folder not found: {target_path}")

    extracted_data = []

    for file_path in file_paths:
        filename = os.path.basename(file_path)
        ext = os.path.splitext(filename)[1].lower()

        if ext == ".pdf":
            with fitz.open(file_path) as pdf:
                for page_number, page in enumerate(pdf):
                    extracted_data.append({
                        "filename": filename,
                        "page_number": page_number + 1,
                        "text": page.get_text(),
                    })
        elif ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                extracted_data.append({
                    "filename": filename,
                    "page_number": 1,
                    "text": f.read(),
                })
       
        elif ext == ".doc" or ext == ".docx":
            print(f"Skipping .doc and .docx file for now please use pdfs instead: {filename}")

    return extracted_data
    