import json
import os
import sys
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pypdf import PdfReader
from google import genai

sys.path.append("..")
from llm_helper import generate_structured

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

RULE_PRESETS = {
    "Insurance Claim Audit": "- Must contain Policy Number and Incident Date\n- Claim amount must be clearly itemized\n- Flag missing claimant signature or medical/repair proof",
    "Mortgage / Loan Packet": "- Verify applicant full legal name and property address\n- Check for income/employment verification dates within 60 days\n- Flag unsigned disclosure pages or blank fields",
    "Vendor Invoice Check": "- Must include Invoice #, Issue Date, and Due Date\n- Verify tax/subtotal math adds up to Total Amount\n- Flag missing payment terms or PO reference",
}

class DocumentAudit(BaseModel):
    file_name: str
    document_type: str
    primary_person_or_entity: str
    reference_or_policy_number: str
    key_dates: list[str]
    total_amount_mentioned: str
    risk_score: int = Field(description="1 to 100 risk/completeness concern score (higher = more issues)")
    status_decision: str = Field(description="APPROVED, HOLD - MISSING INFO, or REJECTED")
    missing_or_flagged_items: list[str]
    client_followup_email: str
    executive_summary: str

st.set_page_config(page_title="Document & Claim Triage Agent", page_icon="📄", layout="wide")

with st.sidebar:
    st.header("📋 Audit Profile")
    selected_preset = st.selectbox("Load Industry Rule Set:", list(RULE_PRESETS.keys()))
    custom_rules = st.text_area("Active Compliance Rules:", value=RULE_PRESETS[selected_preset], height=180)

st.title("📄 Document & Claim Triage Agent")
st.caption("Multi-PDF batch auditing, risk scoring, raw-text verification, and automated client follow-ups.")

uploaded_pdfs = st.file_uploader("Upload One or More PDFs", type=["pdf"], accept_multiple_files=True)

if uploaded_pdfs and st.button("Audit All Documents", type="primary"):
    results = []
    raw_texts = {}

    for pdf in uploaded_pdfs:
        with st.spinner(f"Auditing {pdf.name}..."):
            reader = PdfReader(pdf)
            extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)
            raw_texts[pdf.name] = extracted_text

            prompt = (
                f"File Name: {pdf.name}\nAudit Domain: {selected_preset}\n"
                f"Compliance Rules:\n{custom_rules}\n\nDocument Text:\n{extracted_text[:25000]}"
            )
            raw_json = generate_structured(
                client=client,
                contents=prompt,
                system_instruction="You are a senior underwriting and compliance auditor. Evaluate every rule strictly and calculate a realistic risk score.",
                response_schema=DocumentAudit,
            )
            audit = DocumentAudit.model_validate_json(raw_json)
            results.append(audit)

    summary_df = pd.DataFrame([
        {
            "File": r.file_name,
            "Type": r.document_type,
            "Entity": r.primary_person_or_entity,
            "Ref #": r.reference_or_policy_number,
            "Amount": r.total_amount_mentioned,
            "Risk Score": f"{r.risk_score}/100",
            "Decision": r.status_decision,
        }
        for r in results
    ])

    st.subheader("📊 Batch Audit Overview")
    st.dataframe(summary_df, use_container_width=True)

    col_exp1, col_exp2 = st.columns(2)
    col_exp1.download_button("📥 Export Table (CSV)", summary_df.to_csv(index=False), "audit_summary.csv", "text/csv")
    col_exp2.download_button(
        "📥 Export Structured Data (JSON)",
        json.dumps([r.model_dump() for r in results], indent=2),
        "audit_data.json",
        "application/json",
    )

    for r in results:
        with st.expander(f"🔍 {r.file_name} — [{r.status_decision}] | Risk: {r.risk_score}/100", expanded=len(results) == 1):
            c_left, c_right = st.columns([3, 2])
            with c_left:
                st.write(f"**Summary:** {r.executive_summary}")
                st.write(f"**Key Dates:** {', '.join(r.key_dates) if r.key_dates else 'None found'}")
                if r.missing_or_flagged_items:
                    for flag in r.missing_or_flagged_items:
                        st.error(f"🚩 {flag}")
                else:
                    st.success("✅ Passed all compliance checks.")
                st.subheader("Client Follow-Up Draft")
                st.code(r.client_followup_email, language=None)
            with c_right:
                st.text_area("Extracted PDF Text (Verification):", value=raw_texts[r.file_name][:4000], height=320)