
import pytest

from lap_eligibility_agent.tools.emi_calculator import (
    calculate_emi,
    max_principal_for_emi,
)


def test_calculate_emi():
    """Test EMI calculation for a standard loan."""

    emi = calculate_emi(5_000_000, 10.5, 15)

    assert emi == pytest.approx(55_269.95, abs=0.01)


def test_zero_interest_emi():
    """Test EMI calculation when interest rate is zero."""

    emi = calculate_emi(120_000, 0, 1)

    assert emi == pytest.approx(10_000)


def test_max_principal_for_emi():
    """Test reverse calculation of maximum loan principal."""

    principal = max_principal_for_emi(42_000, 10.5, 15)

    assert principal == pytest.approx(3_799_533.28, abs=0.01)


def test_zero_interest_max_principal():
    """Test maximum principal calculation at zero interest."""

    principal = max_principal_for_emi(10_000, 0, 1)

    assert principal == pytest.approx(120_000)


def test_emi_and_reverse_calculation():
    """Check that EMI and reverse calculation are consistent."""

    principal = 2_500_000

    emi = calculate_emi(principal, 10.5, 15)

    calculated_principal = max_principal_for_emi(
        emi, 10.5, 15
    )

    assert calculated_principal == pytest.approx(
        principal, rel=1e-9
    )


@pytest.mark.parametrize(
    "principal, rate, tenure",
    [
        (0, 10.5, 15),
        (-1000, 10.5, 15),
        (100000, -1, 15),
        (100000, 10.5, 0),
        (100000, 10.5, -5),
    ],
)
def test_invalid_emi_inputs(principal, rate, tenure):
    """Invalid EMI inputs should raise ValueError."""

    with pytest.raises(ValueError):
        calculate_emi(principal, rate, tenure)


@pytest.mark.parametrize(
    "emi, rate, tenure",
    [
        (-1000, 10.5, 15),
        (10000, -1, 15),
        (10000, 10.5, 0),
    ],
)
def test_invalid_max_principal_inputs(emi, rate, tenure):
    """Invalid reverse calculation inputs should raise ValueError."""

    with pytest.raises(ValueError):
        max_principal_for_emi(emi, rate, tenure)
