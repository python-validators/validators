"""BSC Address."""

# standard
import re

# local
from validators.crypto_addresses.eth_address import (
    _keccak_flag,
    _validate_eth_checksum_address,
)
from validators.utils import validator


@validator
def bsc_address(value: str, /):
    """Return whether or not given value is a valid binance smart chain address.

    Full validation is implemented for BSC addresses.

    Examples:
        >>> bsc_address('0x4e5acf9684652BEa56F2f01b7101a225Ee33d23f')
        True
        >>> bsc_address('0x4g5acf9684652BEa56F2f01b7101a225Eh33d23z')
        ValidationError(func=bsc_address, args={'value': '0x4g5acf9684652BEa56F2f01b7101a225Eh33d23z'})

    Args:
        value:
            BSC address string to validate.

    Returns:
        (Literal[True]): If `value` is a valid bsc address.
        (ValidationError): If `value` is an invalid bsc address.
    """  # noqa: E501
    if not value:
        return False

    if not re.fullmatch(r"0x[a-fA-F0-9]{40}", value):
        return False

    # All-lower/all-upper addresses carry no checksum. Mixed-case
    # addresses must carry a valid EIP-55 checksum, as in eth_address.
    if value[2:] == value[2:].lower() or value[2:] == value[2:].upper():
        return True

    if not _keccak_flag:
        raise ImportError(
            "Do `pip install validators[crypto-eth-addresses]` to perform "
            "`bsc_address` checksum validation."
        )

    return _validate_eth_checksum_address(value)
