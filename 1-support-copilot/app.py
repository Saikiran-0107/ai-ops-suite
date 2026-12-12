import os
import sys
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_helper import generate_structured

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
LOG_FILE = "ticket_log.csv"

SAMPLE_TICKETS = {
    "Custom (Type/Paste Below)": "",
    "🚨 Angry VIP Refund ($250)": "I am furious! I paid $250 for the annual enterprise plan 45 days ago and your dashboard has been lagging all week. Refund my money immediately or I am filing a chargeback with my bank today!",
    "🙂 Routine Billing Question": "Hi team, I bought a starter license yesterday for $49 and accidentally used my personal card instead of my company card. Can I get a refund so I can repurchase with the right card?",
    "🔧 Technical Login Issue": "Hello, I tried resetting my password three times this morning and the reset link never arrives in my inbox. Can someone check my account?",
}

class SupportAnalysis(BaseModel):
    category: str = Field(description="Billing, Technical, Account, Refund, or General")
    sentiment: str = Field(description="Positive, Neutral, Frustrated, or Angry")
    priority: str = Field(description="Low, Medium, High, or URGENT")
    escalate_to_supervisor: bool
    escalation_reason: str
    policy_clauses_applied: list[str] = Field(description="Exact rules from policies.txt used to make this decision")
    internal_handoff_note: str
    qa_compliance_score: int = Field(description="Self-audit score from 1 to 10 verifying tone and policy adherence")
    draft_reply: str

st.set_page_config(page_title="Support & Escalation Co-Pilot", page_icon="🎧", layout="wide")

with st.sidebar:
    st.header("⚙️ Policy Knowledge Base")
    if not os.path.exists("policies.txt"):
        with open("policies.txt", "w", encoding="utf-8") as f:
            f.write("- Standard refunds under $100 within 30 days can be approved immediately.\n- Refunds over $100 or past 30 days MUST escalate to Tier-2.\n- Chargeback or legal threats = URGENT escalation.\n- Standard SLA: 24h | VIP SLA: 4h.")

    with open("policies.txt", "r", encoding="utf-8") as f:
        current_policies = f.read()

    updated_policies = st.text_area("Edit policies.txt live:", value=current_policies, height=200)
    if st.button("Save Policies"):
        with open("policies.txt", "w", encoding="utf-8") as f:
            f.write(updated_policies)
        st.success("Policies saved!")

st.title("🎧 Customer Support & Escalation Co-Pilot")
st.caption("Policy-grounded triage, SLA deadline calculator, QA self-scoring, and shift analytics.")

tab_triage, tab_analytics = st.tabs(["⚡ Ticket Triage & Reply", "📊 Shift Analytics & History"])

with tab_triage:
    preset_choice = st.selectbox("Quick Demo Presets (or paste your own ticket):", list(SAMPLE_TICKETS.keys()))
    col_in1, col_in2 = st.columns([3, 1])
    with col_in1:
        ticket_text = st.text_area("Customer Email or Chat Thread:", value=SAMPLE_TICKETS[preset_choice], height=150)
    with col_in2:
        tone = st.selectbox("Reply Style:", ["Empathetic & Warm", "Formal & Policy-Strict", "Short Live-Chat"])
        customer_tier = st.selectbox("Customer Tier:", ["Standard", "VIP / Enterprise"])

    if st.button("Analyze & Draft Reply", type="primary") and ticket_text:
        with st.spinner("Checking policies, calculating SLA, and running QA check..."):
            prompt = (
                f"Company Policies:\n{updated_policies}\n\n"
                f"Customer Tier: {customer_tier}\nDesired Tone: {tone}\n\n"
                f"Customer Message:\n{ticket_text}"
            )
            raw_json = generate_structured(
                client=client,
                contents=prompt,
                system_instruction="You are a senior support operations specialist. Enforce policies strictly, cite which rules applied, and score your own drafted reply.",
                response_schema=SupportAnalysis,
            )
            result = SupportAnalysis.model_validate_json(raw_json)

            sla_hours = 4 if customer_tier == "VIP / Enterprise" else 24
            sla_deadline = (datetime.now() + timedelta(hours=sla_hours)).strftime("%I:%M %p (%b %d)")

            new_row = pd.DataFrame([{
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Tier": customer_tier,
                "Category": result.category,
                "Sentiment": result.sentiment,
                "Priority": result.priority,
                "Escalated": result.escalate_to_supervisor,
                "QA_Score": result.qa_compliance_score,
            }])
            new_row.to_csv(LOG_FILE, mode="a", header=not os.path.exists(LOG_FILE), index=False)

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Category", result.category)
            c2.metric("Priority", result.priority)
            c3.metric("Escalate?", "YES 🚨" if result.escalate_to_supervisor else "NO ✅")
            c4.metric("SLA Due By", sla_deadline)
            c5.metric("QA Score", f"{result.qa_compliance_score}/10")

            if result.escalate_to_supervisor:
                st.error(f"**Escalation Trigger:** {result.escalation_reason}")
                st.info(f"**Tier-2 Handoff Note:** {result.internal_handoff_note}")

            with st.expander("📜 Policy Rules Applied"):
                for rule in result.policy_clauses_applied:
                    st.write(f"- {rule}")

            st.subheader("Suggested Customer Reply")
            st.code(result.draft_reply, language=None)

with tab_analytics:
    if os.path.exists(LOG_FILE):
        df = pd.read_csv(LOG_FILE)
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Tickets Handled", len(df))
        m2.metric("Escalation Rate", f"{(df['Escalated'].mean() * 100):.0f}%")
        m3.metric("Avg QA Compliance Score", f"{df['QA_Score'].mean():.1f}/10")

        st.subheader("Tickets by Category")
        st.bar_chart(df["Category"].value_counts())
        st.dataframe(df, use_container_width=True)
        st.download_button("📥 Export Shift Report (CSV)", df.to_csv(index=False), "support_shift_report.csv", "text/csv")
    else:
        st.info("No tickets processed yet. Analyze a ticket in the first tab to populate shift analytics.")