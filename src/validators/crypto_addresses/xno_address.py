"""XNO Address."""

# standard
import hashlib
import re

# local
from validators.utils import validator

_ALPHABET = "13456789abcdefghijkmnopqrstuwxyz"
_DECODE = {char: index for index, char in enumerate(_ALPHABET)}


def _decode_nano_base32(addr: str) -> int:
    """Decode a Nano base32 encoded address."""
    num = 0
    for char in addr:
        num = (num << 5) | _DECODE[char]
    return num


def _validate_xno_checksum_address(addr: str) -> bool:
    """Validate XNO type checksum address."""
    if len(addr) != 60:
        return False

    try:
        decoded = _decode_nano_base32(addr)
    except KeyError:
        return False

    public_key = (decoded >> 40) & ((1 << 256) - 1)
    check_sum = decoded & ((1 << 40) - 1)
    expected = hashlib.blake2b(public_key.to_bytes(32, "big"), digest_size=5).digest()
    return check_sum.to_bytes(5, "big") == expected[::-1]


@validator
def xno_address(value: str, /):
    """Return whether or not given value is a valid Nano address.

    Full validation is implemented for `nano_` and legacy `xrb_`
    addresses, including the BLAKE2b checksum.

    Examples:
        >>> xno_address('nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr3')
        True
        >>> xno_address('nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr4')
        ValidationError(func=xno_address, args={'value': 'nano_3t6k35gi95xu6tergt6p69ck76ogmitsa8mnijtpxm9fkcm736xtoncuohr4'})

    Args:
        value:
            Nano address string to validate.

    Returns:
        (Literal[True]): If `value` is a valid Nano address.
        (ValidationError): If `value` is an invalid Nano address.
    """  # noqa: E501
    if not value:
        return False

    return re.compile(r"^(nano_|xrb_)[13][13456789abcdefghijkmnopqrstuwxyz]{59}$").fullmatch(
        value
    ) and _validate_xno_checksum_address(value[5:] if value.startswith("nano_") else value[4:])
