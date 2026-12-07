import pymupdf as fitz
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
folder_path = os.path.join(BASE_DIR,"data")
print(BASE_DIR)
print(folder_path)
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

def load_pdfs(folderName):
    """Load .pdf and .txt files from a folder relative to BASE_DIR."""
    target_folder = os.path.join(BASE_DIR, folderName)
    if not os.path.isdir(target_folder):
        raise FileNotFoundError(f"Folder not found: {target_folder}")

    extracted_data = []

    for filename in os.listdir(target_folder):
        file_path = os.path.join(target_folder, filename)
        if not os.path.isfile(file_path):
            continue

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
            print(f"Skipping .doc and .docx file or now please use pdfs instead: {filename}")

    return extracted_data
    