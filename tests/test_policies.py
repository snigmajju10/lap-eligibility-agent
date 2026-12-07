
import pytest

from lap_eligibility_agent.tools.policy_checks import (
    check_ltv,
    check_foir,
    check_maturity_age,
)


# -------------------------
# LTV POLICY TESTS
# -------------------------

def test_ltv_pass():
    result = check_ltv(9_000_000, 5_000_000)

    assert result["passed"] is True
    assert result["maximum_loan"] == 5_400_000


def test_ltv_fail():
    result = check_ltv(9_000_000, 6_000_000)

    assert result["passed"] is False


def test_ltv_exact_boundary():
    result = check_ltv(9_000_000, 5_400_000)

    assert result["passed"] is True


def test_ltv_invalid_property_value():
    with pytest.raises(ValueError):
        check_ltv(0, 1_000_000)


def test_ltv_invalid_loan():
    with pytest.raises(ValueError):
        check_ltv(9_000_000, 0)


# -------------------------
# FOIR POLICY TESTS
# -------------------------

def test_foir_pass():
    result = check_foir(120_000, 18_000, 42_000)

    assert result["passed"] is True
    assert result["foir_percentage"] == pytest.approx(50)


def test_foir_fail():
    result = check_foir(120_000, 18_000, 42_001)

    assert result["passed"] is False


def test_foir_exact_boundary():
    result = check_foir(100_000, 20_000, 30_000)

    assert result["passed"] is True


def test_foir_existing_emi_exceeds_limit():
    result = check_foir(100_000, 60_000, 0)

    assert result["passed"] is False


def test_foir_invalid_income():
    with pytest.raises(ValueError):
        check_foir(0, 10_000, 10_000)


def test_foir_negative_emi():
    with pytest.raises(ValueError):
        check_foir(100_000, -1, 10_000)


# -------------------------
# AGE POLICY TESTS
# -------------------------

def test_maturity_age_pass():
    result = check_maturity_age(40, 15)

    assert result["passed"] is True
    assert result["maturity_age"] == 55


def test_maturity_age_exact_boundary():
    result = check_maturity_age(50, 15)

    assert result["passed"] is True
    assert result["maturity_age"] == 65


def test_maturity_age_fail():
    result = check_maturity_age(51, 15)

    assert result["passed"] is False
    assert result["maturity_age"] == 66


def test_invalid_current_age():
    with pytest.raises(ValueError):
        check_maturity_age(0, 15)


def test_invalid_tenure():
    with pytest.raises(ValueError):
        check_maturity_age(40, 0)
