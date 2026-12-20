"""Test XNO address."""

# external
import pytest

# local
from validators import ValidationError, xno_address


@pytest.mark.parametrize(
    "value",
    [
        # genesis account, current prefix
        "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr3",
        # genesis account, legacy prefix
        "xrb_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr3",
    ],
)
def test_returns_true_on_valid_xno_address(value: str):
    """Test returns true on valid xno address."""
    assert xno_address(value)


@pytest.mark.parametrize(
    "value",
    [
        # last character changed, checksum mismatch
        "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr4",
        "xrb_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr4",
        # first character after the prefix must be 1 or 3
        "nano_4t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr3",
        # another coin's prefix
        "ban_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr3",
        # character outside the alphabet
        "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohrl",
        # too short and too long
        "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr",
        "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr33",
        # trailing newline
        "nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr3\n",
    ],
)
def test_returns_failed_validation_on_invalid_xno_address(value: str):
    """Test returns failed validation on invalid xno address."""
    assert isinstance(xno_address(value), ValidationError)
