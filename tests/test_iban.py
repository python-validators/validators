"""Test IBAN."""

# external
import pytest

# local
from validators import ValidationError, iban


@pytest.mark.parametrize("value", ["GB82WEST12345698765432", "NO9386011117947"])
def test_returns_true_on_valid_iban(value: str):
    """Test returns true on valid iban."""
    assert iban(value)


@pytest.mark.parametrize("value", ["gb82west12345698765432", "No9386011117947"])
def test_returns_true_on_valid_lowercase_iban(value: str):
    """Lowercase/mixed-case IBANs are accepted (the format regex is case-insensitive)."""
    assert iban(value)


@pytest.mark.parametrize("value", ["GB81WEST12345698765432", "NO9186011117947"])
def test_returns_failed_validation_on_invalid_iban(value: str):
    """Test returns failed validation on invalid iban."""
    assert isinstance(iban(value), ValidationError)


@pytest.mark.parametrize(
    "value", ["\u0131T60X0542811101000000123456", "GB82WE\u017fT12345698765432"]
)
def test_rejects_non_ascii_case_equivalents(value: str):
    """Unicode case equivalents must not pass the ASCII IBAN format check."""
    assert isinstance(iban(value), ValidationError)


@pytest.mark.parametrize(
    ("suffix", "valid", "invalid"),
    [("17", "02", "99"), ("35", "98", "01"), ("53", "97", "00")],
)
def test_iban_check_digit_range(suffix: str, valid: str, invalid: str):
    """Check digits differing by 97 give the same remainder, but only 02-98 are valid."""
    bban = f"WEST123456987654{suffix}"
    assert iban(f"GB{valid}{bban}")
    assert isinstance(iban(f"GB{invalid}{bban}"), ValidationError)
