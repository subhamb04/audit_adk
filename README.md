# Audit ADK

AI-powered vendor audit system built with the **Google Agent Development Kit (ADK)**. It evaluates vendor documents (e.g. SOC 2 reports) against a compliance framework and produces a structured compliance report and risk score.

## Features

- **Multi-agent workflow**: Document extraction → SOC 2 compliance evaluation → risk scoring, orchestrated by a manager agent
- **PDF processing**: Extracts text from uploaded vendor PDFs for analysis
- **SOC 2 framework**: Evaluates documents against configurable SOC 2 controls (see `framework/soc2.json`)
- **Structured output**: Compliance report with per-control status (COMPLIANT / PARTIAL / NON_COMPLIANT), evidence, and reasons
- **Risk scoring**: Computes an overall risk score and level (LOW / MEDIUM / HIGH) from compliance results
- **A2A API**: FastAPI endpoint for Agent-to-Agent invocation with file upload and session support
- **Interactive chat**: Optional local chat mode for testing and general compliance Q&A

## Project structure

```
audit_adk/
├── a2a_server.py          # FastAPI server & /a2a/invoke endpoint
├── agent.py               # Audit AI agent (workflow + chat)
├── tools.py               # PDF extraction, SOC read, risk calculation
├── models/
│   ├── compliance_model.py # ComplianceReport, ControlEvaluation, ControlStatus
│   └── vo.py              # VendorAuditRequest, VendorAuditResponse
├── framework/
│   └── soc2.json          # SOC 2 control definitions
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- Dependencies: see `requirements.txt` (includes FastAPI, Google ADK, LiteLLM, pydantic, etc.)

Additional packages used in code but not always in `requirements.txt`:

- **pymupdf** – PDF text extraction in `tools.py`
- **google-adk** – Agent framework used in `agent.py`

Install everything with:

```bash
pip install -r requirements.txt
pip install pymupdf google-adk   # if not already present
```

## Environment

Create a `.env` file in the project root (and do not commit it). The agent uses **LiteLLM** with the Groq model `groq/llama-3.3-70b-versatile`, so you typically need:

- `GROQ_API_KEY` – for Groq API access via LiteLLM

Adjust if you change the model in `agent.py`.

## Running the A2A server

Start the FastAPI server:

```bash
uvicorn a2a_server:app --reload --host 0.0.0.0 --port 8000
```

- **Docs**: http://localhost:8000/docs  
- **Invoke endpoint**: `POST /a2a/invoke`

### Invoke request

- **Form fields**: `user_id`, `session_id`, `message` (optional; defaults to auditing the uploaded file)
- **File**: PDF upload (multipart)

Example with `curl`:

```bash
curl -X POST "http://localhost:8000/a2a/invoke" \
  -F "user_id=user_001" \
  -F "session_id=session_1" \
  -F "message=Audit this vendor report" \
  -F "file=@/path/to/report.pdf"
```

Response includes `status`, `file_processed`, `session_id`, and `result` (compliance report and risk output).

## Running the agent locally (chat)

For an interactive chat in the terminal (no server):

```bash
python agent.py
```

Uses a fixed session so the agent keeps context. Type `exit`, `quit`, or `bye` to stop.

## Compliance model

- **ControlStatus**: `COMPLIANT` | `PARTIAL` | `NON_COMPLIANT`
- **ControlEvaluation**: `control_id`, `status`, `evidence_excerpt`, `reason`
- **ComplianceReport**: list of `ControlEvaluation`s

Risk is derived from the number of NON_COMPLIANT and PARTIAL controls (see `tools.calculate_risk`).

## License

Use and modify as needed for your organization. Ensure vendor documents and API keys are handled according to your security and privacy policies.
