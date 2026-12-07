
import pytest

from lap_eligibility_agent.services.assessment import assess_loan


def test_eligible_customer():
    """Customer who passes all three policies."""

    result = assess_loan(
        monthly_income=120_000,
        existing_emi=18_000,
        property_value=9_000_000,
        requested_loan=3_000_000,
        tenure_years=15,
        current_age=40,
    )

    assert result["eligible"] is True
    assert result["maximum_eligible_loan"] > 3_000_000


def test_customer_fails_foir():
    """Customer whose requested EMI exceeds income capacity."""

    result = assess_loan(
        monthly_income=120_000,
        existing_emi=18_000,
        property_value=9_000_000,
        requested_loan=5_000_000,
        tenure_years=15,
        current_age=40,
    )

    assert result["eligible"] is False
    assert result["policy_checks"]["foir"]["passed"] is False


def test_customer_fails_ltv():
    """Customer requesting more than 60% of property value."""

    result = assess_loan(
        monthly_income=500_000,
        existing_emi=0,
        property_value=9_000_000,
        requested_loan=6_000_000,
        tenure_years=10,
        current_age=35,
    )

    assert result["eligible"] is False
    assert result["policy_checks"]["ltv"]["passed"] is False


def test_customer_fails_age():
    """Customer whose age at maturity exceeds 65."""

    result = assess_loan(
        monthly_income=500_000,
        existing_emi=0,
        property_value=20_000_000,
        requested_loan=3_000_000,
        tenure_years=20,
        current_age=50,
    )

    assert result["eligible"] is False
    assert result["maximum_eligible_loan"] == 0
    assert result["policy_checks"]["age"]["passed"] is False


def test_exact_age_boundary():
    """Age at maturity exactly 65 should pass."""

    result = assess_loan(
        monthly_income=500_000,
        existing_emi=0,
        property_value=20_000_000,
        requested_loan=3_000_000,
        tenure_years=15,
        current_age=50,
    )

    assert result["eligible"] is True


def test_invalid_customer_income():
    """Missing or invalid income must not be accepted."""

    with pytest.raises(ValueError):
        assess_loan(
            monthly_income=0,
            existing_emi=0,
            property_value=9_000_000,
            requested_loan=3_000_000,
            tenure_years=15,
            current_age=40,
        )
