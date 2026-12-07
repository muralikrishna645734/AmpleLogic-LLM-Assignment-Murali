import os
from typing import Dict, List
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from backend.llm_engine import generate_response

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

EMBED_MODEL_PATH = os.path.join("models", "embeddings", "all-MiniLM-L6-v2")
DB_PATH = "database"
COLLECTION_NAME = "pharma_sops"


def load_embedder() -> SentenceTransformer:
    return SentenceTransformer(EMBED_MODEL_PATH, local_files_only=True)


def retrieve_sop_context(embedder: SentenceTransformer, query: str, top_k: int = 4) -> List[Dict]:
    query_vec = embedder.encode([query], show_progress_bar=False).tolist()
    client = chromadb.PersistentClient(
        path=DB_PATH,
        settings=Settings(anonymized_telemetry=False),
    )
    collection = client.get_collection(name=COLLECTION_NAME)
    results = collection.query(query_embeddings=query_vec, n_results=top_k)

    chunks = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]

    for doc, meta, dist in zip(docs, metas, dists):
        chunks.append(
            {
                "text": doc,
                "source": meta.get("source", "Unknown"),
                "sop_id": meta.get("sop_id", "Unknown"),
                "page": meta.get("page", 1),
                "relevance": f"{max(0, round((1 - dist) * 100))}%",
            }
        )
    return chunks


def answer_sop_question(llm, embedder: SentenceTransformer, question: str) -> Dict:
    retrieved = retrieve_sop_context(embedder, question, top_k=4)
    if not retrieved:
        return {
            "answer": "| Parameter | Requirement / Finding | SOP Reference |\n| :--- | :--- | :--- |\n| Status | No SOP documents indexed yet. Please update the SOP Library. | N/A |",
            "sources": [],
        }

    context_blocks = [
        f"[{item['sop_id']} | {item['source']} | Page {item['page']}]\n{item['text']}"
        for item in retrieved
    ]
    joined_context = "\n\n".join(context_blocks)

    system_prompt = (
        "You are a helpful Pharmaceutical Quality Assurance Assistant. Explain rules in simple, clear language that "
        "any non-technical operator or manager can easily understand. "
        "Format your ENTIRE response as a clean Markdown table with exactly 3 columns:\n"
        "| Rule / Topic | Clear Requirement & Action Needed | SOP Reference |\n"
        "| :--- | :--- | :--- |\n"
        "Use only facts from the provided SOP excerpts. Keep each cell concise, practical, and easy to read. "
        "Do not write any paragraphs before or after the table."
    )
    user_prompt = f"SOP DOCUMENTS:\n{joined_context}\n\nQUESTION: {question}\n\nMARKDOWN TABLE:"

    answer = generate_response(llm, system_prompt, user_prompt, max_tokens=500)
    return {"answer": answer, "sources": retrieved}