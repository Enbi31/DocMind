
import pymupdf


def extract_pages(pdf_path):
    """
    Extract text from a PDF while preserving page numbers.
    """
    document = pymupdf.open(pdf_path)

    pages = []

    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text").strip()

        if text:
            pages.append({
                "page": page_number,
                "text": text
            })

    document.close()
    return pages


def create_chunks(pages, chunk_size=800, overlap=120):
    """
    Split extracted page text into smaller passages.
    Preserve the original page number for citations.
    """
    chunks = []

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "page": page["page"],
                    "text": chunk_text
                })

            if end == len(text):
                break

            start = end - overlap

    return chunks
