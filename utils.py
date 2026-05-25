import os
import fitz
from docx import Document


def extract_text(filepath):

    text = ""

    # Get file extension
    file_extension = os.path.splitext(filepath)[1].lower()

    try:

        # =========================
        # PDF FILE READING
        # =========================
        if file_extension == ".pdf":

            pdf_document = fitz.open(filepath)

            for page in pdf_document:
                text += page.get_text()

            pdf_document.close()

        # =========================
        # DOCX FILE READING
        # =========================
        elif file_extension == ".docx":

            doc = Document(filepath)

            for para in doc.paragraphs:
                text += para.text + "\n"

        # =========================
        # UNSUPPORTED FILE
        # =========================
        else:
            return "Unsupported file format"

        return text

    except Exception as e:
        return f"Error reading file: {str(e)}"