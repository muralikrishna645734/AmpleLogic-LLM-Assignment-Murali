from typing import Dict
from sentence_transformers import SentenceTransformer
from backend.rag_pipeline import retrieve_sop_context
from backend.llm_engine import generate_response


def analyze_deviation(llm, embedder: SentenceTransformer, deviation_text: str) -> Dict:
    retrieved = retrieve_sop_context(embedder, deviation_text, top_k=5)
    sop_context = "\n\n".join(
        [f"[{r['sop_id']} - {r['source']}]\n{r['text']}" for r in retrieved]
    )

    system_prompt = (
        "You are a Pharmaceutical Quality Assurance Specialist. Review the incident report against the SOP rules "
        "and explain the findings in simple, plain English so any team member can understand what went wrong and why. "
        "Format your ENTIRE response as a clean Markdown table with these exact 3 columns and 5 rows:\n"
        "| Assessment Area | Findings (Plain English) | Applicable SOP |\n"
        "| :--- | :--- | :--- |\n"
        "| **Severity Level** | (State Minor, Major, or Critical and explain simply why) | (SOP ID) |\n"
        "| **What Rule Was Broken** | (Explain the exact temperature/time/process threshold exceeded) | (SOP ID) |\n"
        "| **Primary Root Cause** | (Direct equipment or process failure that caused the issue) | (SOP ID) |\n"
        "| **Contributing Factors** | (Secondary issues like missed maintenance or alert delays) | (SOP ID) |\n"
        "| **Immediate Product Action** | (Quarantine, batch hold, and QA notification timeline) | (SOP ID) |\n"
        "Do not write any text outside the table."
    )

    user_prompt = (
        f"SOP POLICIES:\n{sop_context}\n\n"
        f"INCIDENT REPORT:\n{deviation_text}\n\n"
        "MARKDOWN TABLE:"
    )

    analysis = generate_response(llm, system_prompt, user_prompt, max_tokens=600)
    return {"analysis": analysis, "referenced_sops": retrieved}