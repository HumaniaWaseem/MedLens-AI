
from io import BytesIO
from pypdf import PdfReader


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def extract_text_from_pdf(file_bytes):

    if not file_bytes:
        raise ValueError("PDF file is empty.")

    reader = PdfReader(BytesIO(file_bytes))

    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text()

        if page_text and page_text.strip():
            extracted_pages.append(
                f"\n--- Page {page_number} ---\n{page_text.strip()}"
            )

    extracted_text = "\n".join(extracted_pages).strip()

    if not extracted_text:
        raise ValueError(
            "No readable text found. This PDF may be scanned or image-based."
        )

    return extracted_text


def extract_text_from_txt(file_bytes):

    if not file_bytes:
        raise ValueError("Text file is empty.")

    try:
        return file_bytes.decode("utf-8-sig").strip()

    except UnicodeDecodeError:
        return file_bytes.decode("latin-1").strip()


def extract_report_text(uploaded_file):

    """
    Extract text from an uploaded PDF or TXT file.

    Accepts a Streamlit UploadedFile or a file-like object.
    """

    if uploaded_file is None:
        raise ValueError("Please upload a report file.")

    file_name = uploaded_file.name.lower()

    file_bytes = uploaded_file.getvalue()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 10 MB limit.")

    if file_name.endswith(".pdf"):
        text = extract_text_from_pdf(file_bytes)

    elif file_name.endswith(".txt"):
        text = extract_text_from_txt(file_bytes)

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    if not text:
        raise ValueError("No readable report text was found.")

    return {
        "file_name": uploaded_file.name,
        "text": text,
        "character_count": len(text)
    }
