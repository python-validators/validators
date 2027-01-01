"""BTC Address."""

# standard
from hashlib import sha256

# local
from validators.utils import validator


def _decode_base58(addr: str):
    """Decode base58."""
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    return sum((58**enm) * alphabet.index(idx) for enm, idx in enumerate(addr[::-1]))


def _validate_old_btc_address(addr: str):
    """Validate P2PKH and P2SH type address."""
    if len(addr) not in range(25, 35):
        return False
    decoded_bytes = _decode_base58(addr).to_bytes(25, "big")
    header, checksum = decoded_bytes[:-4], decoded_bytes[-4:]
    return checksum == sha256(sha256(header).digest()).digest()[:4]


_BECH32_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _bech32_polymod(values):
    generator = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)
    chk = 1
    for value in values:
        top = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ value
        for i in range(5):
            if (top >> i) & 1:
                chk ^= generator[i]
    return chk


def _validate_segwit_address(addr: str):
    """Validate a bech32/bech32m segwit address (BIP-173/BIP-350)."""
    if addr.lower() != addr and addr.upper() != addr:
        return False
    addr = addr.lower()
    hrp, sep, data = addr[:2], addr[2:3], addr[3:]
    if hrp not in ("bc", "tb") or sep != "1" or len(data) < 6:
        return False
    if any(c not in _BECH32_CHARSET for c in data):
        return False
    values = [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]
    values += [_BECH32_CHARSET.index(c) for c in data]
    witness_version = _BECH32_CHARSET.index(data[0])
    if witness_version > 16:
        return False
    expected = 1 if witness_version == 0 else 0x2BC830A3
    if _bech32_polymod(values) != expected:
        return False
    # Convert the 5-bit witness program (without version/checksum) to bytes.
    program_bits = data[1:-6]
    acc = bits = 0
    program = []
    for c in program_bits:
        acc = (acc << 5) | _BECH32_CHARSET.index(c)
        bits += 5
        while bits >= 8:
            bits -= 8
            program.append((acc >> bits) & 0xFF)
    if bits >= 5 or ((acc << (8 - bits)) & 0xFF):
        return False
    if not 2 <= len(program) <= 40:
        return False
    if witness_version == 0 and len(program) not in (20, 32):
        return False
    return True


@validator
def btc_address(value: str, /):
    """Return whether or not given value is a valid bitcoin address.

    Full validation is implemented for P2PKH, P2SH and segwit
    (bech32/bech32m) addresses.

    Examples:
        >>> btc_address('3Cwgr2g7vsi1bXDUkpEnVoRLA9w4FZfC69')
        True
        >>> btc_address('1BvBMsEYstWetqTFn5Au4m4GFg7xJaNVN2')
        ValidationError(func=btc_address, args={'value': '1BvBMsEYstWetqTFn5Au4m4GFg7xJaNVN2'})

    Args:
        value:
            Bitcoin address string to validate.

    Returns:
        (Literal[True]): If `value` is a valid bitcoin address.
        (ValidationError): If `value` is an invalid bitcoin address.
    """
    if not value:
        return False

    if value[:2].lower() in ("bc", "tb"):
        return _validate_segwit_address(value)
    return _validate_old_btc_address(value)
