
"""
EMI Calculator for Loan Against Property.

Uses the standard monthly reducing-balance method.
"""


def calculate_emi(
    principal: float,
    annual_interest_rate: float,
    tenure_years: int,
) -> float:
    """
    Calculate monthly EMI.

    Args:
        principal: Loan amount in rupees.
        annual_interest_rate: Annual interest rate in percentage.
        tenure_years: Loan tenure in years.

    Returns:
        Monthly EMI in rupees.
    """

    if principal <= 0:
        raise ValueError("Principal must be greater than zero.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if tenure_years <= 0:
        raise ValueError("Tenure must be greater than zero.")

    monthly_rate = annual_interest_rate / (12 * 100)
    number_of_months = tenure_years * 12

    # Handle zero-interest loans separately
    if monthly_rate == 0:
        return principal / number_of_months

    factor = (1 + monthly_rate) ** number_of_months

    emi = principal * monthly_rate * factor / (factor - 1)

    return emi


def max_principal_for_emi(
    affordable_emi: float,
    annual_interest_rate: float,
    tenure_years: int,
) -> float:
    """
    Calculate maximum loan principal supported by an affordable EMI.
    """

    if affordable_emi < 0:
        raise ValueError("Affordable EMI cannot be negative.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if tenure_years <= 0:
        raise ValueError("Tenure must be greater than zero.")

    monthly_rate = annual_interest_rate / (12 * 100)
    number_of_months = tenure_years * 12

    if affordable_emi == 0:
        return 0.0

    if monthly_rate == 0:
        return affordable_emi * number_of_months

    factor = (1 + monthly_rate) ** number_of_months

    principal = (
        affordable_emi * (factor - 1)
        / (monthly_rate * factor)
    )

    return principal
