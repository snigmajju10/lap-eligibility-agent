
"""
Main application workflow for LAP eligibility assessment.

The deterministic Python assessment is always authoritative.
The LangChain agent invokes the assessment tool, but its
free-form explanation is not used for financial decisions.
"""

from lap_eligibility_agent.services.agent import build_agent
from lap_eligibility_agent.services.extraction import (
    extract_customer_details,
)
from lap_eligibility_agent.services.schemas import (
    get_missing_fields,
    get_missing_field_labels,
)
from lap_eligibility_agent.services.assessment import assess_loan


def format_assessment(result: dict) -> str:
    """Create a reliable explanation from deterministic results."""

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
            f"   Available EMI capacity after existing obligations: "
            f"₹{foir['available_emi']:,.2f}."
        ),
        (
            f"3. Age at maturity: {'PASS' if age['passed'] else 'FAIL'} "
            f"— Maturity age is {age['maturity_age']} years; "
            f"maximum permitted is 65."
        ),
    ]

    if failed:
        lines.extend([
            "",
            "Failed policies: " + ", ".join(failed),
        ])
    else:
        lines.extend([
            "",
            "All three lending policies are satisfied.",
        ])

    lines.extend([
        "",
        "This is a preliminary eligibility assessment, not a loan approval.",
    ])

    return "\n".join(lines)


def process_customer_message(
    message: str,
    callbacks=None,
) -> dict:
    """
    Extract customer information, request missing details,
    and run the LangChain assessment agent.

    Optional callbacks track actual LLM and tool invocations
    for structured request-level logging.
    """

    # Extract applicant details and track the extraction LLM call.
    details = extract_customer_details(
        message,
        callbacks=callbacks,
    )

    missing_fields = get_missing_fields(details)

    # Never assess an application with missing mandatory information.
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

    # Invoke the LangChain agent and track its actual model/tool calls.
    # The agent is instructed to call our custom assessment tool.
    # Its free-form response is not trusted for financial decisions.
    agent = build_agent()

    agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Assess this complete LAP application. "
                        "Call the assessment tool with these exact values: "
                        + str(customer_data)
                    ),
                }
            ]
        },
        config={"callbacks": callbacks} if callbacks else None,
    )

    # Independently produce the authoritative deterministic result.
    result = assess_loan(**customer_data)

    return {
        "status": "assessment_complete",
        "customer_details": details.model_dump(),
        "missing_fields": [],
        "message": format_assessment(result),
        "assessment": result,
    }
