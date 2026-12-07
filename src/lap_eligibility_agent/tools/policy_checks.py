
"""
Loan Against Property policy checks.

Policies specified in the assignment:
1. Maximum LTV: 60%
2. Maximum EMI obligations / income: 50%
3. Maximum age at loan maturity: 65 years
"""

MAX_LTV = 0.60
MAX_FOIR = 0.50
MAX_MATURITY_AGE = 65


def check_ltv(
    property_value: float,
    requested_loan: float,
) -> dict:

    if property_value <= 0:
        raise ValueError("Property value must be greater than zero.")

    if requested_loan <= 0:
        raise ValueError("Requested loan must be greater than zero.")

    maximum_loan = property_value * MAX_LTV

    return {
        "passed": requested_loan <= maximum_loan,
        "maximum_loan": maximum_loan,
        "requested_loan": requested_loan,
        "ltv_percentage": (requested_loan / property_value) * 100,
        "reason": (
            "LTV policy satisfied."
            if requested_loan <= maximum_loan
            else "Requested loan exceeds the maximum 60% LTV limit."
        ),
    }


def check_foir(
    monthly_income: float,
    existing_emi: float,
    proposed_emi: float,
) -> dict:

    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero.")

    if existing_emi < 0 or proposed_emi < 0:
        raise ValueError("EMI amounts cannot be negative.")

    maximum_total_emi = monthly_income * MAX_FOIR
    total_emi = existing_emi + proposed_emi

    available_emi = max(
        0.0,
        maximum_total_emi - existing_emi
    )

    return {
        "passed": total_emi <= maximum_total_emi,
        "maximum_total_emi": maximum_total_emi,
        "existing_emi": existing_emi,
        "proposed_emi": proposed_emi,
        "total_emi": total_emi,
        "available_emi": available_emi,
        "foir_percentage": (total_emi / monthly_income) * 100,
        "reason": (
            "Income obligation policy satisfied."
            if total_emi <= maximum_total_emi
            else "Total EMI obligations exceed the 50% income limit."
        ),
    }


def check_maturity_age(
    current_age: int,
    tenure_years: int,
) -> dict:

    if current_age <= 0:
        raise ValueError("Current age must be greater than zero.")

    if tenure_years <= 0:
        raise ValueError("Tenure must be greater than zero.")

    maturity_age = current_age + tenure_years

    return {
        "passed": maturity_age <= MAX_MATURITY_AGE,
        "current_age": current_age,
        "tenure_years": tenure_years,
        "maturity_age": maturity_age,
        "maximum_maturity_age": MAX_MATURITY_AGE,
        "reason": (
            "Age at maturity policy satisfied."
            if maturity_age <= MAX_MATURITY_AGE
            else "Age at loan maturity exceeds 65 years."
        ),
    }
