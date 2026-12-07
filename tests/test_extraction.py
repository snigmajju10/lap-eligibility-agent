
import pytest

from lap_eligibility_agent.services.extraction import extract_financial_details


def test_existing_emi_is_extracted_from_amount_before_description():
    message = (
        "I am a 35-year-old salaried applicant. "
        "My monthly take-home income is 2 lakh rupees. "
        "I currently pay 20 thousand rupees in existing monthly EMIs. "
        "My property is valued at 1 crore rupees. "
        "I want a loan of 40 lakh rupees for 15 years."
    )

    result = extract_financial_details(message)

    assert result["monthly_income"] == 200000.0
    assert result["existing_emi"] == 20000.0
    assert result["property_value"] == 10000000.0
    assert result["requested_loan"] == 4000000.0
    assert result["tenure_years"] == 15
    assert result["current_age"] == 35


@pytest.mark.parametrize(
    "phrase",
    [
        "I have no existing monthly EMIs.",
        "I have no existing EMIs.",
        "I have no current monthly EMI.",
        "I have no EMIs.",
        "I do not have any existing monthly EMIs.",
    ],
)
def test_explicit_no_existing_emi_is_zero(phrase):
    result = extract_financial_details(phrase)
    assert result["existing_emi"] == 0.0


def test_missing_existing_emi_remains_none():
    result = extract_financial_details(
        "My monthly income is 2 lakh rupees."
    )
    assert result["existing_emi"] is None
