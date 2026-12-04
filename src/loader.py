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