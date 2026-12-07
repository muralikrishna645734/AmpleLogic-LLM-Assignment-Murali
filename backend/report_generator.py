from datetime import datetime
from fpdf import FPDF
from backend.llm_engine import generate_response


def generate_capa_plan(llm, deviation_text: str, deviation_analysis: str) -> str:
    system_prompt = (
        "You are a Pharmaceutical Quality & CAPA Coordinator. Create a simple, practical Corrective and Preventive "
        "Action (CAPA) plan in plain English aligned with SOP-QA-003 (30-day completion, 60-90 day verification). "
        "Format your ENTIRE response as a clean Markdown table with these exact 4 columns:\n"
        "| Action Category | Specific Step to Take (Plain English) | Responsible Team | Target Timeline |\n"
        "| :--- | :--- | :--- | :--- |\n"
        "Include 2 Corrective Actions (fix the immediate issue) and 2 Preventive Actions (stop it from happening again), "
        "plus 1 Effectiveness Verification row. Do not write any text outside the table."
    )
    user_prompt = (
        f"INCIDENT REPORT:\n{deviation_text}\n\n"
        f"QA ASSESSMENT:\n{deviation_analysis}\n\n"
        "CAPA TABLE:"
    )
    return generate_response(llm, system_prompt, user_prompt, max_tokens=550)


def _sanitize_latin1(text: str) -> str:
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "*",
        "\u2264": "<=",
        "\u2265": ">=",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def export_capa_pdf(deviation_text: str, analysis: str, capa_plan: str) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 9, "AMPLELOGIC eQMS - DEVIATION & CAPA REPORT", border=1, new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, f"Report Date: {timestamp} | Compliance Standard: FDA 21 CFR Part 11 / cGMP", border=1, new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)

    sections = [
        ("1. INCIDENT DETAILS", deviation_text),
        ("2. QUALITY ASSURANCE ASSESSMENT", analysis),
        ("3. CORRECTIVE & PREVENTIVE ACTION (CAPA) PLAN", capa_plan),
    ]
    for title, content in sections:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        clean_body = _sanitize_latin1(content.replace("**", ""))
        pdf.multi_cell(0, 5, clean_body)
        pdf.ln(4)

    return bytes(pdf.output())