
# Loan Against Property (LAP) Eligibility Agent

A natural-language loan eligibility assessment service built with Python, LangChain, Ollama, and FastAPI. It extracts applicant details, checks lending policies, calculates EMI, and returns a preliminary eligibility decision with explanations.

## Architecture

- **FastAPI:** REST API with `/health` and `/assess` endpoints.
- **LangChain + Ollama:** Local LLM-based agent and structured extraction.
- **Python tools:** EMI calculation and LTV, FOIR, and age policy checks.
- **Pydantic:** Input validation and structured customer data.
- **Docker Compose:** Runs the API and Ollama model together.

Financial amounts are extracted using deterministic Python patterns, while the LLM handles additional contextual information. Missing mandatory information triggers a follow-up instead of an assumed value.

## Lending Rules and Assumptions

| Policy | Rule |
|---|---|
| Loan-to-Value (LTV) | Maximum 60% of property value |
| Fixed Obligation to Income Ratio (FOIR) | Total existing and proposed EMI must not exceed 50% of monthly take-home income |
| Age at maturity | Maximum 65 years |

- Interest rate defaults to an illustrative 10.5% annually because the assignment does not specify one.
- EMI uses the standard reducing-balance formula.
- All monetary calculations are in INR.
- The assessment is preliminary and does not constitute loan approval.

## Run with Docker

Prerequisites: Docker Desktop with Docker Compose.

```bash
docker compose up --build -d
```

Docker Compose starts Ollama, downloads `qwen2.5:1.5b`, and starts the API.

API documentation: http://localhost:8000/docs

Health check: http://localhost:8000/health

Stop containers:

```bash
docker compose down
```

## Run Locally

Prerequisites: Python 3.12+, uv, and Ollama with `qwen2.5:1.5b` available.

```bash
uv sync
ollama pull qwen2.5:1.5b
```

Configure `.env` using `.env.example`, then start the API:

```bash
uv run uvicorn lap_eligibility_agent.api:app --host 127.0.0.1 --port 8000
```

## Example Request

POST `/assess`

```json
{
  "message": "I am 27 years old, salaried, earn 1.2 lakh per month, have an existing EMI of 18 thousand, own a property worth 90 lakh in Pune, and need a 50 lakh loan for 15 years."
}
```

The response includes extracted customer details, missing fields if any, the eligibility decision, maximum eligible loan, estimated EMI, and policy-wise explanations.

## Testing and Evaluation

Run unit tests:

```bash
uv run pytest -q
```

Run the deterministic policy evaluation:

```bash
uv run python evaluation/run_evaluation.py
```

The evaluation set contains 10 curated scenarios covering eligible, ineligible, boundary, and edge cases. The current policy-engine result is 10/10 (100%). This does not represent LLM extraction accuracy.

GitHub Actions automatically runs both checks on pushes and pull requests to `main` and `master`.

## Limitations and Future Improvements

- The interest rate and policy thresholds should be configurable for different lenders.
- Extraction should be tested against a larger, independently labelled dataset.
- Production deployment should include authentication, rate limiting, and secure audit storage.
- Human review and lender-specific verification are required before any actual lending decision.
