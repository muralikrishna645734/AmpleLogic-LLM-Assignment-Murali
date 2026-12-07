# AmpleLogic eQMS – Offline Pharmaceutical SOP & CAPA Compliance Assistant

An air-gapped, 100% on-premise Quality Management System (eQMS) assistant built for regulated Life Sciences and Pharmaceutical operations. The system operates entirely offline—without internet connectivity or external cloud API dependencies—to safeguard proprietary Standard Operating Procedures (SOPs), batch records, and manufacturing deviation logs in alignment with **FDA 21 CFR Part 11**, **EU GMP Annex 11**, **ICH Q10**, and **ALCOA+** data integrity principles.

---

## 1. Key Capabilities

1. **SOP Compliance Q&A (Citation-Backed Local RAG):**
   - Retrieves exact clauses from controlled cGMP SOPs (`SOP-EQ-001`, `SOP-TM-002`, `SOP-QA-003`) using local semantic search.
   - Translates complex regulatory thresholds and hold-time rules into plain-English summary tables with exact SOP ID and page references.
2. **Manufacturing Deviation Investigation:**
   - Evaluates raw manufacturing incident logs against active GMP policies to determine **Severity Classification** (Minor, Major, Critical), **Violated SOP Clauses**, **Primary & Contributing Root Causes**, and **Immediate Batch Containment Actions**.
3. **Automated CAPA Plan & PDF Report Generation:**
   - Generates structured Corrective and Preventive Action (CAPA) tables with assigned role ownership, 30-day implementation deadlines, and 60–90 day QA effectiveness verification criteria, exportable as an audit-ready PDF.
4. **Controlled SOP Repository Management:**
   - Allows Quality Assurance teams to upload new SOP PDFs and re-index the local ChromaDB vector store completely offline.

---

## 2. System Architecture

+-------------------------------------------------------------------------+
|                   100% AIR-GAPPED / OFFLINE ENVIRONMENT                 |
|                                                                         |
|  [Controlled SOP PDFs] ---> [Document Processor (pypdf + Chunker)]      |
|                                        |                                |
|                                        v                                |
|                     [Local Embeddings: all-MiniLM-L6-v2]                |
|                                        |                                |
|                                        v                                |
|                     [Local Vector Store: ChromaDB (./database)]         |
|                                        |                                |
|  [User Query / Deviation Log] ---------+---> [Top-K Semantic Retrieval] |
|                                                        |                |
|                                                        v                |
|                             [Local Quantized LLM: Qwen2.5-1.5B GGUF]    |
|                                      (llama-cpp-python, CPU)            |
|                                                        |                |
|                                                        v                |
|                        [Streamlit eQMS UI + Audit-Ready PDF Export]     |
+-------------------------------------------------------------------------+

---

## 3. Technology Stack

| Layer | Technology / Model | Purpose |
| :--- | :--- | :--- |
| **Frontend UI** | `Streamlit 1.40.2` | Clean tabular eQMS dashboard for SOP Q&A, Deviation/CAPA review, and SOP indexing |
| **Local LLM Engine** | `llama-cpp-python 0.3.38` | CPU-optimized local GGUF inference (`temperature=0.1` for deterministic compliance answers) |
| **Quantized LLM** | `Qwen2.5-1.5B-Instruct (Q4_K_M GGUF)` | Local reasoning, plain-English summarization, deviation triage, and CAPA drafting |
| **Local Embeddings** | `sentence-transformers` (`all-MiniLM-L6-v2`) | 384-dimensional dense embeddings loaded strictly via `local_files_only=True` |
| **Vector Database** | `ChromaDB 0.5.23` (`PersistentClient`) | Disk-persisted cosine similarity index (`./database`) with telemetry disabled |
| **PDF Processing** | `pypdf 5.1.0` & `fpdf2 2.8.1` | SOP text extraction and downloadable CAPA PDF report generation |

---

## 4. Directory Structure

AmpleLogic-LLM-Assignment-Murali/
├── README.md                          # Architecture, tech stack, and offline setup instructions
├── Project_Report.pdf                 # Business problem, solution, limitations, and future roadmap
├── Previous_Work_DocuMind.pdf         # Overview of DocuMind and proposed architectural upgrade
├── app.py                             # Main Streamlit eQMS web application
├── ingest.py                          # Offline PDF ingestion and ChromaDB indexing script
├── requirements.txt                   # Pinned Python dependencies
├── .gitignore                         # Excludes virtual environments and large binary weights for Git
├── LICENSE                            # MIT License
├── backend/
│   ├── document_processor.py          # PDF extraction, SOP ID regex parser, and text chunking
│   ├── llm_engine.py                  # Local GGUF model loader and deterministic inference wrapper
│   ├── rag_pipeline.py                # Offline ChromaDB retrieval and grounded table Q&A
│   ├── deviation_analyzer.py          # SOP-grounded manufacturing deviation assessment
│   └── report_generator.py            # CAPA table synthesis and PDF report exporter
├── models/
│   ├── llm/                           # Local GGUF model file (qwen2.5-1.5b-instruct-q4_k_m.gguf)
│   └── embeddings/                    # Local SentenceTransformer directory (all-MiniLM-L6-v2)
├── sample_docs/
│   ├── equipment_cleaning_sop.pdf     # SOP-EQ-001: Bioreactor CIP & Sanitization
│   ├── temperature_monitoring_sop.pdf # SOP-TM-002: Cold Chain & Excursion Handling
│   ├── deviation_management_sop.pdf   # SOP-QA-003: Deviation & CAPA Management
│   └── sample_deviation_log.txt       # Sample Cold Room temperature excursion incident log
├── database/                          # Persisted local ChromaDB vector store
└── screenshots/                       # Verification screenshots of the running application

---

## 5. Offline Execution Instructions

### Prerequisites
- Python **3.10 or 3.11**
- Pre-packaged `models/llm/qwen2.5-1.5b-instruct-q4_k_m.gguf` and `models/embeddings/all-MiniLM-L6-v2` (included in the offline submission archive)

### Step 1: Activate Virtual Environment & Verify Dependencies
```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt