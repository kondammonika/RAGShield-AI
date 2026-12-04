
from pathlib import Path
import fitz


def extract_text(file_path: Path, file_extension: str = None) -> str:

    # Use the supplied original extension.
    # If none is supplied, try to identify it from the file path.
    if file_extension is None:
        file_extension = file_path.suffix.lower()

    file_extension = file_extension.lower()

    # Extract text from TXT files
    if file_extension == ".txt":
        return file_path.read_text(encoding="utf-8")

    # Extract text from PDF files
    elif file_extension == ".pdf":

        extracted_text = ""

        with fitz.open(file_path) as pdf_document:

            for page in pdf_document:
                extracted_text += page.get_text()

        return extracted_text

    else:
        raise ValueError("Unsupported document format")
