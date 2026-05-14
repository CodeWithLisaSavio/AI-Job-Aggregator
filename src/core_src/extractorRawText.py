#import pypdf
import json
import pdfplumber

'''

def extract_raw_test_from_pdf(pdf_path: str):
    """
    Function to be called by your main program.
    Returns: (Raw Text Extracted from PDF File)
    """
    # 1. Extract raw text from PDF
    raw_text = ""
    with open(pdf_path, "rb") as f:
        reader = pypdf.PdfReader(f)
        for page in reader.pages:
            raw_text += page.extract_text() or ""

       
    return raw_text

'''
def smart_clean(text):
    # Remove lines that are purely whitespace
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Join them back with a single newline
    return "\n".join(lines)


def extract_raw_test_from_pdf(pdf_path):
    raw_text = ""
    # 'with' ensures the file is closed properly to avoid memory leaks
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # .extract_text() in pdfplumber is much more layout-aware
            page_content = page.extract_text(layout=True)
            if page_content:
                raw_text += page_content + "\n"
    clean_text = smart_clean(raw_text) # Calling function to remove lines that are purely whitespace
    return clean_text


