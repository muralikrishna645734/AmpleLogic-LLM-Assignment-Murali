import os
import pandas as pd
import streamlit as st
from backend.llm_engine import load_local_llm
from backend.rag_pipeline import load_embedder, answer_sop_question
from backend.deviation_analyzer import analyze_deviation
from backend.report_generator import generate_capa_plan, export_capa_pdf
from ingest import run_ingestion

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

st.set_page_config(
    page_title="AmpleLogic eQMS | Quality & Compliance Assistant",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    .header-box {
        background: linear-gradient(120deg, #0b3954 0%, #087e8b 100%);
        padding: 1.5rem 2rem;
        border-radius: 10px;
        color: #ffffff;
        margin-bottom: 1.25rem;
    }
    .header-box h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
        color: #ffffff;
    }
    .header-box p {
        margin: 0.35rem 0 0 0;
        font-size: 1rem;
        color: #e0fbfc;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 0.5rem;
        margin-bottom: 1rem;
        font-size: 0.95rem;
    }
    th {
        background-color: #0b3954 !important;
        color: #ffffff !important;
        text-align: left !important;
        padding: 10px 12px !important;
    }
    td {
        padding: 10px 12px !important;
        border-bottom: 1px solid #e2e8f0 !important;
        vertical-align: top !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner="Preparing Quality & Compliance Assistant...")
def init_system():
    llm = load_local_llm()
    embedder = load_embedder()
    return llm, embedder


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🧬 AmpleLogic eQMS")
    st.caption("Enterprise Quality Management Suite")
    st.divider()

    st.success("✅ **System Status:** Active & Ready")

    st.markdown("### 📋 Available Modules")
    st.markdown(
        "1. **SOP Compliance Q&A**\n"
        "   Instant answers from approved company SOPs.\n"
        "2. **Deviation & CAPA Manager**\n"
        "   Automated incident review and action planning.\n"
        "3. **Controlled SOP Library**\n"
        "   Manage active Quality Assurance documents."
    )

    st.divider()
    st.markdown("### 🛡️ Regulatory Standards")
    st.markdown(
        "- **FDA 21 CFR Part 11**\n"
        "- **EU GMP Annex 11**\n"
        "- **ICH Q10 Quality System**\n"
        "- **ALCOA+ Data Integrity**"
    )

# ---------------- MAIN HEADER ----------------
st.markdown(
    """
    <div class="header-box">
        <h1>AmpleLogic Quality & Compliance Assistant</h1>
        <p>Clear, reliable guidance on Standard Operating Procedures (SOPs), Deviation Investigations, and CAPA Planning.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    llm, embedder = init_system()
except Exception as e:
    st.error(f"Startup Error: {e}")
    st.stop()

tab1, tab2, tab3 = st.tabs(
    [
        "📋 1. SOP Compliance Q&A",
        "⚠️ 2. Deviation & CAPA Manager",
        "📂 3. Controlled SOP Library",
    ]
)

# ---------------- TAB 1: SOP COMPLIANCE Q&A ----------------
with tab1:
    st.subheader("Ask a Question About Company SOPs")
    st.write("Select a common quality question below or type your own question to view the exact rules in a simple table.")

    col1, col2, col3 = st.columns(3)
    if col1.button("🧪 Bioreactor Cleaning Limits", use_container_width=True):
        st.session_state["sop_q"] = (
            "What is the maximum allowable final rinse conductivity and TOC limit after Bioreactor cleaning?"
        )
    if col2.button("❄️ Cold Room Temperature Rules", use_container_width=True):
        st.session_state["sop_q"] = (
            "What actions are required when a Cold Room (2-8 C) goes above the allowed temperature?"
        )
    if col3.button("📅 CAPA & Investigation Timelines", use_container_width=True):
        st.session_state["sop_q"] = (
            "How many days are allowed for Root Cause Analysis, CAPA completion, and QA effectiveness checks?"
        )

    user_q = st.text_input(
        "Your Question:",
        value=st.session_state.get("sop_q", ""),
        placeholder="Type any question about cleaning, cold storage, or deviation rules...",
    )

    if st.button("Get SOP Guidance", type="primary"):
        if not user_q.strip():
            st.warning("Please enter or select a question first.")
        else:
            with st.spinner("Reviewing approved SOP documents..."):
                st.session_state["qa_out"] = answer_sop_question(llm, embedder, user_q)

    if "qa_out" in st.session_state:
        out = st.session_state["qa_out"]
        st.divider()
        st.markdown("### ✅ Compliance Summary")
        st.markdown(out["answer"])

        if out["sources"]:
            st.markdown("### 📑 Referenced SOP Documents")
            src_rows = [
                {
                    "SOP Number": s["sop_id"],
                    "Document Name": s["source"],
                    "Page": s["page"],
                    "Match Confidence": s["relevance"],
                    "Relevant Excerpt": s["text"][:220] + "...",
                }
                for s in out["sources"]
            ]
            st.table(pd.DataFrame(src_rows))

# ---------------- TAB 2: DEVIATION & CAPA MANAGER ----------------
with tab2:
    st.subheader("Manufacturing Deviation Review & CAPA Plan")
    st.write("Enter an incident or batch deviation report below to generate a clear Quality Assessment and CAPA Action Table.")

    sample_dev_file = os.path.join("sample_docs", "sample_deviation_log.txt")
    default_incident = ""
    if os.path.exists(sample_dev_file):
        with open(sample_dev_file, "r", encoding="utf-8") as f:
            default_incident = f.read()

    incident_text = st.text_area(
        "Incident / Deviation Description:",
        value=default_incident,
        height=180,
    )

    if st.button("Analyze Incident & Create CAPA Plan", type="primary"):
        if not incident_text.strip():
            st.warning("Please enter an incident description.")
        else:
            with st.spinner("Step 1 of 2: Assessing incident severity and root causes..."):
                dev_result = analyze_deviation(llm, embedder, incident_text)
            with st.spinner("Step 2 of 2: Building Corrective & Preventive Action (CAPA) table..."):
                capa_table = generate_capa_plan(llm, incident_text, dev_result["analysis"])

            st.session_state["saved_incident"] = incident_text
            st.session_state["saved_assessment"] = dev_result["analysis"]
            st.session_state["saved_capa"] = capa_table

    if "saved_assessment" in st.session_state:
        st.divider()
        st.markdown("### 🔍 1. Quality Assurance Assessment")
        st.markdown(st.session_state["saved_assessment"])

        st.markdown("### 🛠️ 2. Corrective & Preventive Action (CAPA) Plan")
        st.markdown(st.session_state["saved_capa"])

        pdf_data = export_capa_pdf(
            st.session_state["saved_incident"],
            st.session_state["saved_assessment"],
            st.session_state["saved_capa"],
        )
        st.download_button(
            label="📥 Download Official CAPA Report (PDF)",
            data=pdf_data,
            file_name="AmpleLogic_CAPA_Report.pdf",
            mime="application/pdf",
            type="primary",
        )

# ---------------- TAB 3: CONTROLLED SOP LIBRARY ----------------
with tab3:
    st.subheader("Approved Standard Operating Procedures")
    st.write("All documents listed below are active in the Quality Knowledge Base.")

    doc_rows = []
    for fname in sorted(os.listdir("sample_docs")):
        if fname.lower().endswith(".pdf"):
            fpath = os.path.join("sample_docs", fname)
            doc_rows.append(
                {
                    "Document File": fname,
                    "Category": "Controlled cGMP SOP",
                    "File Size": f"{round(os.path.getsize(fpath) / 1024, 1)} KB",
                    "Status": "Active & Indexed",
                }
            )
    if doc_rows:
        st.table(pd.DataFrame(doc_rows))

    st.divider()
    st.markdown("#### ➕ Add a New SOP Document")
    new_pdf = st.file_uploader("Upload SOP File (PDF):", type=["pdf"])
    if new_pdf is not None:
        dest = os.path.join("sample_docs", new_pdf.name)
        with open(dest, "wb") as f:
            f.write(new_pdf.getbuffer())
        st.success(f"Uploaded `{new_pdf.name}` successfully.")

    if st.button("🔄 Refresh SOP Library"):
        with st.spinner("Updating document library..."):
            total_chunks = run_ingestion("sample_docs")
        st.success(f"SOP Library updated successfully ({total_chunks} sections indexed).")