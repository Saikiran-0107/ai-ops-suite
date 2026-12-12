import os
import sys
from datetime import datetime
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_helper import generate_structured

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
PIPELINE_FILE = "leads_pipeline.csv"

class LeadQualification(BaseModel):
    lead_name: str
    company_name: str
    lead_score: int = Field(description="Overall score from 1 to 100")
    tier: str = Field(description="Hot, Warm, or Cold")
    bant_breakdown: str
    identified_pain_points: list[str]
    likely_objections_and_rebuttals: list[str] = Field(description="2 likely sales objections and how to counter them")
    discovery_questions: list[str]
    followup_email: str
    linkedin_dm: str

st.set_page_config(page_title="AI Lead Management Agent", page_icon="🎯", layout="wide")

with st.sidebar:
    st.header("💼 Offer & ICP Settings")
    offer_context = st.text_area(
        "Your Product / Service Offer:",
        value="Remote customer support & back-office operations solutions",
        height=100,
    )
    ideal_customer = st.text_area(
        "Ideal Customer Profile (ICP):",
        value="Growing e-commerce, SaaS, logistics, or financial service companies with 10–200 employees needing operational scaling.",
        height=100,
    )

st.title("🎯 AI Lead Management Agent")
st.caption("Single & bulk CSV lead scoring, BANT analysis, objection battlecards, and CRM pipeline tracking.")

tab_single, tab_bulk, tab_crm = st.tabs(["⚡ Single Lead Qualifier", "📂 Bulk CSV Lead Uploader", "📈 CRM Pipeline"])

with tab_single:
    lead_notes = st.text_area(
        "Paste Inbound Lead Inquiry, LinkedIn Bio, or Meeting Notes:",
        height=140,
        placeholder="e.g., Hi, I'm Sarah (VP Ops) at Acme Logistics. We're drowning in 400+ support tickets a week and need help before next quarter...",
    )

    if st.button("Qualify & Save Lead", type="primary") and lead_notes:
        with st.spinner("Running BANT analysis and generating battlecards..."):
            prompt = f"Our Offer: {offer_context}\nIdeal Customer Profile: {ideal_customer}\n\nLead Details:\n{lead_notes}"
            raw_json = generate_structured(
                client=client,
                contents=prompt,
                system_instruction="You are a B2B revenue operations specialist. Score leads objectively against the ICP and generate actionable outreach and objection rebuttals.",
                response_schema=LeadQualification,
            )
            lead = LeadQualification.model_validate_json(raw_json)

            new_lead = pd.DataFrame([{
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Name": lead.lead_name,
                "Company": lead.company_name,
                "Score": lead.lead_score,
                "Tier": lead.tier,
                "Pain Points": "; ".join(lead.identified_pain_points),
            }])
            new_lead.to_csv(PIPELINE_FILE, mode="a", header=not os.path.exists(PIPELINE_FILE), index=False)

            c1, c2, c3 = st.columns([1, 1, 2])
            c1.metric("Lead Score", f"{lead.lead_score}/100")
            c2.metric("Tier", lead.tier)
            c3.info(f"**BANT Signals:** {lead.bant_breakdown}")

            t1, t2, t3, t4 = st.tabs(["✉️ Follow-Up Email", "💬 LinkedIn DM", "🛡️ Objection Battlecard", "❓ Discovery Questions"])
            with t1:
                st.code(lead.followup_email, language=None)
            with t2:
                st.code(lead.linkedin_dm, language=None)
            with t3:
                for item in lead.likely_objections_and_rebuttals:
                    st.warning(item)
            with t4:
                for i, q in enumerate(lead.discovery_questions, 1):
                    st.write(f"**{i}.** {q}")

with tab_bulk:
    st.write("Upload a CSV containing a `notes` (or `inquiry`) column to score multiple leads at once.")
    csv_file = st.file_uploader("Upload Leads CSV", type=["csv"])
    if csv_file and st.button("Score All CSV Leads", type="primary"):
        df_in = pd.read_csv(csv_file)
        scored_rows = []
        progress = st.progress(0)
        for idx, row in df_in.iterrows():
            row_text = " | ".join(f"{k}: {v}" for k, v in row.items() if pd.notna(v))
            raw_json = generate_structured(
                client=client,
                contents=f"Offer: {offer_context}\nICP: {ideal_customer}\nLead Row:\n{row_text}",
                system_instruction="Qualify this lead row accurately.",
                response_schema=LeadQualification,
            )
            q_lead = LeadQualification.model_validate_json(raw_json)
            scored_rows.append({
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Name": q_lead.lead_name,
                "Company": q_lead.company_name,
                "Score": q_lead.lead_score,
                "Tier": q_lead.tier,
                "Pain Points": "; ".join(q_lead.identified_pain_points),
                "Draft Email": q_lead.followup_email,
            })
            progress.progress((idx + 1) / len(df_in))

        df_scored = pd.DataFrame(scored_rows)
        df_scored.drop(columns=["Draft Email"]).to_csv(
            PIPELINE_FILE, mode="a", header=not os.path.exists(PIPELINE_FILE), index=False
        )
        st.dataframe(df_scored, use_container_width=True)
        st.download_button("📥 Download Scored Leads + Emails (CSV)", df_scored.to_csv(index=False), "scored_leads.csv", "text/csv")

with tab_crm:
    if os.path.exists(PIPELINE_FILE):
        df_leads = pd.read_csv(PIPELINE_FILE)
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Leads", len(df_leads))
        m2.metric("Hot Leads 🔥", len(df_leads[df_leads["Tier"] == "Hot"]))
        m3.metric("Avg Lead Score", f"{df_leads['Score'].mean():.1f}/100")

        st.bar_chart(df_leads["Tier"].value_counts())
        tier_filter = st.multiselect("Filter by Tier:", ["Hot", "Warm", "Cold"], default=["Hot", "Warm", "Cold"])
        filtered_df = df_leads[df_leads["Tier"].isin(tier_filter)]
        st.dataframe(filtered_df, use_container_width=True)
        st.download_button("📥 Export CRM Pipeline (CSV)", filtered_df.to_csv(index=False), "leads_pipeline.csv", "text/csv")
    else:
        st.info("No leads saved yet. Qualify a single lead or upload a CSV to build your pipeline.")