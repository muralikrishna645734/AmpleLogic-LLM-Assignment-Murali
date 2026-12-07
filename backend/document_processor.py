import os
import re
from typing import List, Dict
from pypdf import PdfReader


def extract_sop_id(text: str, fallback_name: str) -> str:
    match = re.search(r"(SOP-[A-Z]{2,4}-\d{3})", text)
    return match.group(1) if match else fallback_name


def chunk_text(text: str, chunk_size: int = 550, overlap: int = 100) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    chunks = []
    start = 0
    while start < len(cleaned):
        end = start + chunk_size
        chunks.append(cleaned[start:end].strip())
        start += chunk_size - overlap
    return chunks


def process_pdf_file(pdf_path: str) -> List[Dict]:
    reader = PdfReader(pdf_path)
    filename = os.path.basename(pdf_path)
    records = []
    for page_idx, page in enumerate(reader.pages, start=1):
        raw_text = page.extract_text() or ""
        sop_id = extract_sop_id(raw_text, filename)
        chunks = chunk_text(raw_text)
        for chunk_idx, chunk in enumerate(chunks):
            records.append(
                {
                    "id": f"{filename}_p{page_idx}_c{chunk_idx}",
                    "text": chunk,
                    "metadata": {
                        "source": filename,
                        "sop_id": sop_id,
                        "page": page_idx,
                        "chunk_index": chunk_idx,
                    },
                }
            )
    return records


def process_directory(docs_dir: str = "sample_docs") -> List[Dict]:
    all_records = []
    for fname in sorted(os.listdir(docs_dir)):
        if fname.lower().endswith(".pdf"):
            full_path = os.path.join(docs_dir, fname)
            all_records.extend(process_pdf_file(full_path))
    return all_records