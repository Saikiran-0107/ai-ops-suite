# AI Operations & Workflow Automation Suite

A modular, three-agent AI application built with **Python, Streamlit,
Pydantic, and Google Gemini** to streamline customer support, document
auditing, and B2B lead management.

## Live demos

  -----------------------------------------------------------------------------------------------
  Agent                   What it does            Demo
  ----------------------- ----------------------- -----------------------------------------------
  **Support & Escalation  Ticket triage, policy   [Launch
  Co-Pilot**              checks, SLA tracking,   app](https://your-support-app.streamlit.app)
                          and QA scoring          

  **Document & Claim      Multi-PDF review,       [Launch
  Triage Agent**          completeness checks,    app](https://your-document-app.streamlit.app)
                          risk scoring, and       
                          follow-up drafts        

  **AI Lead Management    BANT qualification,     [Launch
  Agent**                 bulk CSV scoring,       app](https://your-lead-app.streamlit.app)
                          outreach drafts, and    
                          pipeline tracking       
  -----------------------------------------------------------------------------------------------

> Replace the demo URLs with your deployed Streamlit Community Cloud
> URLs.

## Business impact

-   **Improve support operations:** Classifies tickets, detects
    escalation signals, calculates VIP and standard SLA targets, and
    checks responses against editable policies.
-   **Reduce document review effort:** Extracts information from
    multiple PDFs, identifies missing items, assigns risk scores, and
    drafts follow-up messages.
-   **Scale lead qualification:** Scores individual or bulk-imported
    leads using BANT criteria and creates personalized outreach and
    objection-handling content.

## Agent previews

### 1. Support & Escalation Co-Pilot

Policy-grounded ticket triage with sentiment detection, escalation
flags, SLA tracking, Tier-2 handoff notes, and shift analytics. Update
`policies.txt` from the app to change the policy guidance.

![Support & Escalation Co-Pilot](assets/support-copilot.png)

### 2. Document & Claim Triage Agent

Audits multiple PDFs using presets for insurance claims, mortgage or
loan packets, and vendor invoices. Displays extracted text alongside
structured findings and supports CSV and JSON exports.

![Document & Claim Triage Agent](assets/document-triage.png)

### 3. AI Lead Management Agent

Qualifies single leads or bulk CSV uploads with BANT scoring. Generates
tailored emails, LinkedIn messages, discovery questions, and objection
responses, with a filterable CRM-style pipeline.

![AI Lead Management Agent](assets/lead-manager.png)

## Tech stack

-   **Application UI:** Streamlit
-   **Data handling and charts:** Pandas
-   **LLM integration:** Google GenAI SDK (`google-genai`)
-   **Structured output validation:** Pydantic
-   **PDF extraction:** pypdf
-   **Resilience:** Shared retry and model-fallback helper

## Project structure

``` text
ai-ops-suite/
├── assets/
│   ├── support-copilot.png
│   ├── document-triage.png
│   └── lead-manager.png
├── 1-support-copilot/
│   ├── app.py
│   └── policies.txt
├── 2-document-triage/
│   └── app.py
├── 3-lead-manager/
│   └── app.py
├── hub.py
├── llm_helper.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Run locally

### 1. Clone the repository

``` bash
git clone https://github.com/YOUR-USERNAME/ai-ops-suite.git
cd ai-ops-suite
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure your Gemini API key

Create a `.env` file in the project root:

``` env
GEMINI_API_KEY=your_gemini_api_key
```

Keep `.env` private. Do not commit API keys or credentials.

### 5. Launch the application

Start the portfolio hub:

``` bash
streamlit run hub.py
```

You can also launch an individual agent:

``` bash
streamlit run 1-support-copilot/app.py
streamlit run 2-document-triage/app.py
streamlit run 3-lead-manager/app.py
```

## Reliability

`llm_helper.py` centralizes Gemini requests, retry handling, and
fallback model selection to help reduce interruptions during batch
processing. Configure model names and retry behavior there to match the
models available to your API project.

## Security and data handling

-   Store API keys in environment variables or Streamlit secrets.
-   Never commit `.env`, credentials, private customer documents, or
    sensitive exports.
-   Use synthetic or appropriately anonymized data in demos and
    screenshots.

## Future improvements

-   Connect ticket, document, and lead workflows to external systems
    through approved APIs.
-   Add role-based access and persistent storage.
-   Track operational metrics across all three agents.

------------------------------------------------------------------------

**Built with Python, Streamlit, and Google Gemini.**
