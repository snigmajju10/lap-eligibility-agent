
"""
Main application workflow for LAP eligibility assessment.

The LangChain agent invokes the assessment tool.
The deterministic Python assessment is authoritative and
generates the final customer-facing financial explanation.
"""

from lap_eligibility_agent.services.agent import build_agent
from lap_eligibility_agent.services.extraction import extract_customer_details
from lap_eligibility_agent.services.schemas import (
    get_missing_fields,
    get_missing_field_labels,
)
from lap_eligibility_agent.services.assessment import assess_loan


def format_assessment(result: dict) -> str:
    """Generate a financially reliable explanation from Python results."""

    checks = result["policy_checks"]
    ltv = checks["ltv"]
    foir = checks["foir"]
    age = checks["age"]

    decision = "ELIGIBLE" if result["eligible"] else "INELIGIBLE"

    failed = [
        name
        for name, check in [
            ("LTV", ltv),
            ("FOIR", foir),
            ("Age at maturity", age),
        ]
        if not check["passed"]
    ]

    lines = [
        f"Preliminary eligibility result: {decision}",
        "",
        f"Requested loan: ₹{result['requested_loan']:,.2f}",
        f"Maximum eligible loan: ₹{result['maximum_eligible_loan']:,.2f}",
        f"Proposed monthly EMI: ₹{result['requested_loan_emi']:,.2f}",
        f"Illustrative annual interest rate: {result['annual_interest_rate']}%",
        "",
        "Policy checks:",
        (
            f"1. LTV: {'PASS' if ltv['passed'] else 'FAIL'} "
            f"— Requested LTV is {ltv['ltv_percentage']:.2f}%. "
            f"Maximum permitted is 60%."
        ),
        (
            f"2. FOIR: {'PASS' if foir['passed'] else 'FAIL'} "
            f"— Total monthly EMI is ₹{foir['total_emi']:,.2f}, "
            f"against a maximum of ₹{foir['maximum_total_emi']:,.2f}."
        ),
        (
            "   Available EMI capacity after existing obligations: "
            f"₹{foir['available_emi']:,.2f}."
        ),
        (
            f"3. Age at maturity: {'PASS' if age['passed'] else 'FAIL'} "
            f"— Maturity age is {age['maturity_age']} years; "
            f"maximum permitted is 65."
        ),
    ]

    if failed:
        lines.extend(["", "Failed policies: " + ", ".join(failed)])
    else:
        lines.extend(["", "All three lending policies are satisfied."])

    lines.extend([
        "",
        "This is a preliminary eligibility assessment, not a loan approval.",
    ])

    return "\n".join(lines)


def process_customer_message(message: str, callbacks=None) -> dict:
    """Extract details, request missing information, and assess eligibility."""

    details = extract_customer_details(message, callbacks=callbacks)
    missing_fields = get_missing_fields(details)

    if missing_fields:
        labels = get_missing_field_labels(details)

        return {
            "status": "needs_more_information",
            "customer_details": details.model_dump(),
            "missing_fields": missing_fields,
            "message": (
                "I need a few more details before assessing "
                "your eligibility: " + ", ".join(labels) + "."
            ),
            "assessment": None,
        }

    interest_rate = (
        details.annual_interest_rate
        if details.annual_interest_rate is not None
        else 10.5
    )

    customer_data = {
        "monthly_income": details.monthly_income,
        "existing_emi": details.existing_emi,
        "property_value": details.property_value,
        "requested_loan": details.requested_loan,
        "tenure_years": details.tenure_years,
        "current_age": details.current_age,
        "annual_interest_rate": interest_rate,
    }

    # Calculate the authoritative result using deterministic Python.
    result = assess_loan(**customer_data)

    # Invoke the LangChain agent. It must call the custom assessment tool.
    # The free-form response is deliberately not used for financial figures.
    agent = build_agent()

    agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Assess this complete LAP application. "
                        "Call assess_loan_tool with these exact values: "
                        f"{customer_data}. Explain the result from the tool."
                    ),
                }
            ]
        },
        config={"callbacks": callbacks} if callbacks else None,
    )

    return {
        "status": "assessment_complete",
        "customer_details": details.model_dump(),
        "missing_fields": [],
        "message": format_assessment(result),
        "assessment": result,
    }
