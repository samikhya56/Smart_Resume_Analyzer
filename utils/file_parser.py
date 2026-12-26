import io
from pypdf import PdfReader


def extract_text_from_pdf(file_bytes):
    text_parts = []
    reader = PdfReader(io.BytesIO(file_bytes))
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text_parts.append(extracted)
    return "\n".join(text_parts)


def extract_text_from_docx(file_bytes):
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text_from_image(file_bytes):
    return "Image text extraction not supported."


def extract_text(uploaded_file):
    file_bytes = uploaded_file.read()
    uploaded_file.seek(0)
    name = uploaded_file.name.lower()

    if name.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif name.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    elif any(name.endswith(ext) for ext in (".jpeg", ".jpg", ".png")):
        return extract_text_from_image(file_bytes)
    else:
        raise ValueError(f"Unsupported file format: {name}")
