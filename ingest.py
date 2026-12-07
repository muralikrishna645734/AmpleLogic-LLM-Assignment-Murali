import os
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from backend.document_processor import process_directory

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

EMBED_MODEL_PATH = os.path.join("models", "embeddings", "all-MiniLM-L6-v2")
DB_PATH = "database"
COLLECTION_NAME = "pharma_sops"


def run_ingestion(docs_dir: str = "sample_docs") -> int:
    embedder = SentenceTransformer(EMBED_MODEL_PATH, local_files_only=True)
    records = process_directory(docs_dir)
    if not records:
        return 0

    texts = [r["text"] for r in records]
    ids = [r["id"] for r in records]
    metadatas = [r["metadata"] for r in records]
    embeddings = embedder.encode(texts, show_progress_bar=False).tolist()

    client = chromadb.PersistentClient(
        path=DB_PATH,
        settings=Settings(anonymized_telemetry=False),
    )
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return len(records)


if __name__ == "__main__":
    total = run_ingestion()
    print(f"Indexed {total} SOP sections successfully.")