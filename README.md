
# Loan Against Property (LAP) Eligibility Agent

A natural-language loan eligibility assessment service built with Python, LangChain, Ollama, and FastAPI. It extracts applicant details from plain-English descriptions, checks lending policies, calculates EMI, and returns a preliminary eligibility assessment with explanations.

## Architecture

- **FastAPI:** REST API exposing `/health` and `/assess` endpoints.
- **LangChain + Ollama:** Local LLM-powered agent and structured extraction workflow.
- **Python tools:** EMI calculation, maximum eligible loan calculation, and LTV, FOIR, and age policy checks.
- **Pydantic:** Customer data validation and structured schemas.
- **Docker Compose:** Runs the API and Ollama model together.
- **Structured logging:** Captures request IDs, latency, LLM call counts, tools invoked, and request status.

Financial amounts and key numerical details are extracted using deterministic Python patterns. The LLM handles additional contextual information, while the financial assessment is independently calculated using deterministic policy logic. Missing mandatory information triggers a follow-up instead of an assumed value.

## Lending Rules and Assumptions

| Policy | Rule |
|---|---|
| Loan-to-Value (LTV) | Maximum 60% of property value |
| Fixed Obligation to Income Ratio (FOIR) | Total existing and proposed EMI must not exceed 50% of monthly take-home income |
| Age at maturity | Maximum 65 years |

Additional assumptions:

- Interest rate defaults to an illustrative 10.5% annually because the assignment does not specify one.
- EMI uses the standard reducing-balance formula.
- All monetary calculations are in INR.
- The assessment is preliminary and does not constitute loan approval.

## Run with Docker

**Prerequisites:** Docker Desktop with Docker Compose.

Start the application:

```bash
docker compose up --build -d
```

Docker Compose starts Ollama, downloads the `qwen2.5:1.5b` model, and starts the API.

API documentation: http://localhost:8000/docs

Health check: http://localhost:8000/health

Stop containers:

```bash
docker compose down
```

## Run Locally

**Prerequisites:** Python 3.12+, uv, and Ollama.

Install dependencies and download the model:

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

Run the unit tests:

```bash
uv run pytest -q
```

**Current result:** 35 tests passed.

Run the evaluation script:

```bash
uv run python evaluation/run_evaluation.py
```

**Current evaluation results:**
- 10/10 deterministic policy scenarios passed.
- 2/2 missing-information validation checks passed.
- Overall: 12/12 checks passed.

The scenarios cover eligible, ineligible, boundary, edge, and incomplete-information cases. These results validate the deterministic policy engine and missing-information handling; they do not represent LLM extraction accuracy or a comprehensive measure of agent performance.

GitHub Actions automatically runs the unit tests and evaluation script on pushes and pull requests to `main` and `master`.

## Current Status and Remaining Validation

The core implementation is complete for the current assignment scope, including the API, agent workflow, calculation and policy tools, Docker setup, unit tests, evaluation script, and structured request logging.

The following final validation activities remain:

- Run a few additional end-to-end requests using different natural-language descriptions and combinations of missing information.
- Verify consistent API behaviour after restarting the Docker containers.
- Review the extracted values and responses for any unexpected behaviour in less common input formats.

These checks will help improve confidence in the current implementation. Broader testing against a larger labelled dataset and performance benchmarking are potential future improvements.

## Limitations and Future Improvements

- Interest rates and policy thresholds can be made configurable for different lenders.
- Natural-language extraction should be evaluated against a larger, independently labelled dataset.
- Production deployment should include authentication, rate limiting, and secure audit storage.
- Human review and lender-specific verification are required before any actual lending decision.
