
"""
Pydantic schemas for extracting LAP applicant information.

The LLM must extract only information explicitly provided by the customer.
Missing information must remain None.
"""

from pydantic import BaseModel, Field


class CustomerDetails(BaseModel):
    """Structured information extracted from a customer's message."""

    monthly_income: float | None = Field(
        default=None,
        description=(
            "Monthly take-home income in INR. Convert lakh and thousand "
            "amounts to rupees. Return None if not explicitly provided."
        ),
    )

    existing_emi: float | None = Field(
        default=None,
        description=(
            "Total existing monthly EMI obligations in INR. "
            "Use zero only when the customer explicitly states there are "
            "no existing EMIs. Otherwise return None if missing."
        ),
    )

    property_value: float | None = Field(
        default=None,
        description=(
            "Value of the property offered as collateral, in INR. "
            "Return None if missing."
        ),
    )

    requested_loan: float | None = Field(
        default=None,
        description=(
            "Loan amount requested by the customer, in INR. "
            "Return None if missing."
        ),
    )

    tenure_years: int | None = Field(
        default=None,
        description=(
            "Requested loan tenure in complete years. "
            "Return None if missing."
        ),
    )

    current_age: int | None = Field(
        default=None,
        description=(
            "Applicant's current age in years. Do not calculate or assume "
            "the age. Return None if not explicitly provided."
        ),
    )

    annual_interest_rate: float | None = Field(
        default=None,
        description=(
            "Annual interest rate in percentage, if explicitly provided. "
            "Return None if missing."
        ),
    )

    employment_type: str | None = Field(
        default=None,
        description="Employment type, such as salaried or self-employed.",
    )

    property_location: str | None = Field(
        default=None,
        description="City or location of the property, if provided.",
    )


REQUIRED_FIELDS = [
    "monthly_income",
    "existing_emi",
    "property_value",
    "requested_loan",
    "tenure_years",
    "current_age",
]


FIELD_LABELS = {
    "monthly_income": "monthly take-home income",
    "existing_emi": "existing monthly EMI obligations",
    "property_value": "property value",
    "requested_loan": "requested loan amount",
    "tenure_years": "loan tenure",
    "current_age": "applicant's current age",
}


def get_missing_fields(details: CustomerDetails) -> list[str]:
    """Return required fields that have not been provided."""

    return [
        field
        for field in REQUIRED_FIELDS
        if getattr(details, field) is None
    ]


def get_missing_field_labels(details: CustomerDetails) -> list[str]:
    """Return readable labels for missing required fields."""

    return [
        FIELD_LABELS[field]
        for field in get_missing_fields(details)
    ]
