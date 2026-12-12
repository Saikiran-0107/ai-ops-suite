# 🚀 AI Operations & Workflow Automation Suite

A modular, 3-agent web application built with **Python, Streamlit, Pydantic, and Google Gemini API** to automate high-volume remote workflows across **Customer Support**, **Document Compliance Auditing**, and **B2B Lead Management**.

---

## 🌐 Live Demos

| Agent | Focus Area | Live App Link |
| :--- | :--- | :--- |
| **🎧 Support & Escalation Co-Pilot** | Policy-grounded ticket triage, SLA tracking & QA scoring | [Launch Support Co-Pilot ↗](https://your-support-app.streamlit.app) |
| **📄 Document & Claim Triage Agent** | Multi-PDF auditing, risk scoring & follow-up drafting | [Launch Document Triage ↗](https://your-document-app.streamlit.app) |
| **🎯 AI Lead Management Agent** | Single & bulk-CSV BANT scoring, battlecards & CRM tracking | [Launch Lead Manager ↗](https://your-lead-app.streamlit.app) |

*(Replace the links above with your actual Streamlit Community Cloud URLs after deployment.)*

---

## 💼 Business Impact

* **Faster Customer Support Triage & Policy Compliance:** Automates sentiment detection, SLA deadline calculation (4h VIP vs. 24h Standard), and Tier-2 escalation routing against live company rules—cutting manual ticket handling time while maintaining a built-in 1–10 QA compliance check.
* **Automated Document & Claim Auditing:** Eliminates line-by-line manual PDF reviews across insurance claims, mortgage packets, and vendor invoices by extracting structured fields, scoring completeness/risk (1–100), and drafting client follow-up emails for missing items.
* **Scalable Lead Qualification & Pipeline Tracking:** Converts unstructured inbound inquiries or bulk CSV lead exports into BANT-scored CRM records complete with tailored emails, LinkedIn DMs, and objection-handling battlecards.

---

## 📸 Agent Previews & Core Features

### 1. 🎧 Customer Support & Escalation Co-Pilot
* **Live Policy Knowledge Base:** Edit `policies.txt` directly from the UI without touching code.
* **Automated Escalation & Handoff Notes:** Flags refund thresholds, legal/chargeback threats, and generates concise Tier-2 CRM notes.
* **Shift Analytics:** Logs every ticket to CSV and renders live category and escalation charts.

![Support Co-Pilot Demo](assets/support-copilot.png)

---

### 2. 📄 Document & Claim Triage Agent
* **Industry Rule Presets:** One-click compliance profiles for *Insurance Claims*, *Mortgage/Loan Packets*, and *Vendor Invoices*.
* **Batch Multi-PDF Processing:** Audit multiple PDFs simultaneously with side-by-side raw text verification.
* **Structured Exports:** Download audit summaries as CSV or structured JSON for downstream integrations.

![Document Triage Demo](assets/document-triage.png)

---

### 3. 🎯 AI Lead Management Agent
* **Single & Bulk CSV Scoring:** Qualify individual leads or upload a CSV spreadsheet to score dozens of leads at once.
* **Multi-Channel Outreach Kit:** Generates a personalized email, a <300-character LinkedIn DM, discovery call questions, and objection rebuttals.
* **Live CRM Pipeline:** Filter saved leads by tier (*Hot / Warm / Cold*) and export pipeline reports.

![Lead Manager Demo](assets/lead-manager.png)

---

## 🛠️ Tech Stack & Architecture

* **Frontend & Dashboarding:** Streamlit, Pandas
* **AI & Structured Outputs:** Google GenAI SDK (`google-genai`), Pydantic JSON Schemas
* **Document Parsing:** `pypdf`
* **Fault Tolerance (`llm_helper.py`):** Custom retry loop and automatic model fallback (`gemini-2.5-flash` → `gemini-2.5-flash-lite` → `gemini-2.0-flash`) to prevent `503` overload interruptions during batch runs.

```text
ai-ops-suite/
├── assets/                   # Screenshots & GIFs for README
├── 1-support-copilot/
│   ├── app.py                # Support triage, SLA & shift analytics UI
│   └── policies.txt          # Editable company policy rules
├── 2-document-triage/
│   └── app.py                # Multi-PDF compliance auditor & JSON/CSV export
├── 3-lead-manager/
│   └── app.py                # Single/Bulk CSV BANT scorer & CRM pipeline
├── hub.py                    # Portfolio landing page
├── llm_helper.py             # Shared retry & multi-model fallback wrapper
├── requirements.txt          # Python dependencies
└── .gitignore                # Excludes .env, venv, and local CSV logs
