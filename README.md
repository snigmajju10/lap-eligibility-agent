# Loan Against Property (LAP) Eligibility Agent

A natural-language loan eligibility assessment service built with Python, LangChain, Ollama and FastAPI. It extracts applicant information, invokes assessment tools, calculates EMI and evaluates lending policies.

## Architecture

- **FastAPI:** `/assess` and `/health` REST endpoints.
- **LangChain + Ollama:** Local LLM agent with a custom loan assessment tool and structured extraction.
- **Python tools:** EMI calculation, maximum eligible loan and policy checks.
- **Pydantic:** Validated customer information and API schemas.
- **Docker Compose:** Runs the API and Ollama together.
- **Structured logging:** Request IDs, latency, LLM calls, tools invoked and request status.

Financial extraction and eligibility calculations use deterministic Python logic. The LLM supports contextual extraction and tool orchestration; it does not determine financial eligibility independently. Missing mandatory information triggers a follow-up rather than an assumed value.

## Lending Policies and Assumptions

| Policy | Limit |
|---|---|
| Loan-to-Value (LTV) | 60% of property value |
| FOIR | Existing + proposed EMI ≤ 50% of take-home income |
| Age at maturity | 65 years maximum |

The assumed annual interest rate is 10.5% because the assignment does not specify one. EMI uses the reducing-balance formula. All amounts are in INR. Results are preliminary assessments, not loan approvals.

## Run the Application

**Prerequisite:** Docker Desktop with Docker Compose.

```bash
docker compose up --build -d
```

Docker starts Ollama, downloads `qwen2.5:1.5b`, and starts the API.

- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Stop with `docker compose down`.

For local development, install Python 3.12+, uv and Ollama, then run:

```bash
uv sync
ollama pull qwen2.5:1.5b
uv run uvicorn lap_eligibility_agent.api:app --host 127.0.0.1 --port 8000
```

Configure environment variables using `.env.example`. Do not commit `.env` or secrets.

## Testing and Evaluation

```bash
uv run pytest -q
uv run python evaluation/run_evaluation.py
```

- **Unit tests:** 42 passing, covering EMI calculations, policy boundaries, validation and extraction.
- **Deterministic evaluation:** 10 policy scenarios and 2 missing-information checks.
- **Natural-language API checks:** 10 eligibility scenarios verified, plus 2 missing-information cases (verified incrementally through the API).

GitHub Actions runs tests and deterministic evaluation on pushes and pull requests.

## Design Choices, Limitations and Improvements

- Deterministic Python calculations are authoritative to prevent LLM-generated financial figures from changing policy decisions.
- Regex-based financial extraction supports common natural-language formats but may fail on unusual wording, ambiguous amounts or unsupported currencies.
- The local small language model can produce inconsistent optional contextual extraction and explanations.
- The illustrative interest rate and policy thresholds should become lender-configurable.
- Future improvements include a larger labelled extraction benchmark, broader input validation, authentication, rate limiting, secure audit storage and production monitoring.

Human review and lender-specific verification remain necessary before any actual lending decision.