
"""FastAPI application for LAP eligibility assessment."""

import logging
import time
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from lap_eligibility_agent.services.logging_config import configure_logging
from lap_eligibility_agent.services.loan_service import (
    process_customer_message,
)


configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Loan Against Property Eligibility API",
    description="Local LangChain-powered LAP eligibility assessment.",
    version="1.0.0",
)


class AssessmentRequest(BaseModel):
    """Customer's natural-language loan application."""

    message: str = Field(
        min_length=5,
        description="Describe the customer's LAP application.",
        examples=[
            (
                "I am a 27-year-old salaried applicant. My monthly "
                "take-home income is 1.2 lakh rupees. My existing EMI "
                "is 18 thousand rupees. My property is worth 90 lakh "
                "rupees in Pune. I need 50 lakh for 15 years."
            )
        ],
    )


class AssessmentResponse(BaseModel):
    """Assessment API response."""

    status: str
    customer_details: dict
    missing_fields: list[str]
    message: str
    assessment: dict | None = None


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "LAP Eligibility Agent",
    }


@app.post("/assess", response_model=AssessmentResponse)
def assess_application(request: AssessmentRequest):
    """Assess a customer's LAP application."""

    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()

    logger.info(
        "Assessment request started",
        extra={
            "request_id": request_id,
            "llm_calls": 0,
            "tools_called": [],
            "status": "started",
        },
    )

    try:
        result = process_customer_message(request.message)

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        logger.info(
            "Assessment request completed",
            extra={
                "request_id": request_id,
                "latency_ms": latency_ms,
                "llm_calls": 1 if result["status"] == "assessment_complete" else 1,
                "tools_called": (
                    ["assess_loan_tool"]
                    if result["status"] == "assessment_complete"
                    else []
                ),
                "status": result["status"],
            },
        )

        return result

    except ValueError as error:
        logger.warning(
            "Invalid assessment input",
            extra={"request_id": request_id},
        )
        raise HTTPException(status_code=400, detail=str(error)) from error

    except Exception:
        logger.exception(
            "Assessment failed",
            extra={"request_id": request_id},
        )
        raise HTTPException(
            status_code=500,
            detail="Assessment failed. Check application logs.",
        )
