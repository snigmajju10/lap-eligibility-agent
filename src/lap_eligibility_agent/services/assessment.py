
"""
Loan eligibility assessment service.

Combines EMI calculations and all three LAP policy checks.
"""

from lap_eligibility_agent.tools.emi_calculator import (
    calculate_emi,
    max_principal_for_emi,
)

from lap_eligibility_agent.tools.policy_checks import (
    check_ltv,
    check_foir,
    check_maturity_age,
)


# Illustrative default interest rate.
# The assignment does not specify an interest rate.
DEFAULT_INTEREST_RATE = 10.5


def assess_loan(
    monthly_income: float,
    existing_emi: float,
    property_value: float,
    requested_loan: float,
    tenure_years: int,
    current_age: int,
    annual_interest_rate: float = DEFAULT_INTEREST_RATE,
) -> dict:
    """
    Assess a customer's Loan Against Property application.

    Returns a dictionary containing:
    - Eligibility decision
    - Maximum eligible loan
    - Requested loan EMI
    - Individual policy results
    - Explanation of the decision
    """

    # Validate basic customer inputs.
    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero.")

    if existing_emi < 0:
        raise ValueError("Existing EMI cannot be negative.")

    if property_value <= 0:
        raise ValueError("Property value must be greater than zero.")

    if requested_loan <= 0:
        raise ValueError("Requested loan must be greater than zero.")

    if tenure_years <= 0:
        raise ValueError("Tenure must be greater than zero.")

    if current_age <= 0:
        raise ValueError("Current age must be greater than zero.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    # 1. Calculate the maximum loan based on property value.
    ltv_limit = property_value * 0.60

    # 2. Calculate the customer's available monthly EMI capacity.
    maximum_total_emi = monthly_income * 0.50
    available_emi = max(
        0.0,
        maximum_total_emi - existing_emi
    )

    # 3. Calculate the maximum loan supported by income.
    income_based_limit = max_principal_for_emi(
        available_emi,
        annual_interest_rate,
        tenure_years,
    )

    # 4. Check the age at loan maturity.
    age_result = check_maturity_age(
        current_age,
        tenure_years,
    )

    # 5. Calculate the maximum possible loan.
    maximum_eligible_loan = min(
        ltv_limit,
        income_based_limit,
    )

    # If age policy fails, no loan is eligible.
    if not age_result["passed"]:
        maximum_eligible_loan = 0.0

    # 6. Calculate EMI for the requested loan.
    requested_emi = calculate_emi(
        requested_loan,
        annual_interest_rate,
        tenure_years,
    )

    # 7. Run all three policy checks against the requested loan.
    ltv_result = check_ltv(
        property_value,
        requested_loan,
    )

    foir_result = check_foir(
        monthly_income,
        existing_emi,
        requested_emi,
    )

    # 8. Determine overall eligibility.
    eligible = (
        ltv_result["passed"]
        and foir_result["passed"]
        and age_result["passed"]
    )

    # 9. Build the explanation.
    reasons = [
        ltv_result["reason"],
        foir_result["reason"],
        age_result["reason"],
    ]

    if eligible:
        decision_reason = (
            "The requested loan satisfies all three lending policies."
        )
    else:
        failed_policies = []

        if not ltv_result["passed"]:
            failed_policies.append("LTV")

        if not foir_result["passed"]:
            failed_policies.append("Income/FOIR")

        if not age_result["passed"]:
            failed_policies.append("Age at maturity")

        decision_reason = (
            "The requested loan is ineligible because these policies "
            "were not satisfied: " + ", ".join(failed_policies) + "."
        )

    return {
        "eligible": eligible,
        "requested_loan": requested_loan,
        "maximum_eligible_loan": maximum_eligible_loan,
        "requested_loan_emi": requested_emi,
        "annual_interest_rate": annual_interest_rate,
        "tenure_years": tenure_years,
        "available_emi_capacity": available_emi,
        "ltv_limit": ltv_limit,
        "income_based_limit": income_based_limit,
        "policy_checks": {
            "ltv": ltv_result,
            "foir": foir_result,
            "age": age_result,
        },
        "reasons": reasons,
        "decision_reason": decision_reason,
    }
