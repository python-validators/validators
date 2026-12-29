"""Encoding."""

# standard
import re

# local
from .utils import validator


@validator
def base16(value: str, /):
    """Return whether or not given value is a valid base16 encoding.

    Each encoded byte requires two hexadecimal characters.

    Examples:
        >>> base16('a3f4b2')
        True
        >>> base16('a3f4Z1')
        ValidationError(func=base16, args={'value': 'a3f4Z1'})

    Args:
        value:
            base16 string to validate.

    Returns:
        (Literal[True]): If `value` is a valid base16 encoding.
        (ValidationError): If `value` is an invalid base16 encoding.
    """
    return re.fullmatch(r"(?:[0-9A-Fa-f]{2})+", value) if value else False


@validator
def base32(value: str, /):
    """Return whether or not given value is a valid base32 encoding.

    The pad bits in the final symbol must be zero, as required by
    RFC 4648 section 3.5, so non-canonical encodings such as
    ``MZ======`` are rejected even though some decoders accept them.

    Examples:
        >>> base32('MFZWIZLTOQ======')
        True
        >>> base32('MZ======')
        ValidationError(func=base32, args={'value': 'MZ======'})
        >>> base32('MfZW3zLT9Q======')
        ValidationError(func=base32, args={'value': 'MfZW3zLT9Q======'})

    Args:
        value:
            base32 string to validate.

    Returns:
        (Literal[True]): If `value` is a valid base32 encoding.
        (ValidationError): If `value` is an invalid base32 encoding.
    """
    if not value or not re.fullmatch(
        r"(?:[A-Z2-7]{8})*(?:[A-Z2-7]{2}(?:={6})?|[A-Z2-7]{4}(?:={4})?|"
        r"[A-Z2-7]{5}(?:={3})?|[A-Z2-7]{7}=?)?",
        value,
    ):
        return False
    # RFC 4648 section 3.5: the pad bits in the final symbol must be
    # zero, otherwise the same bytes have several encodings ("MZ======"
    # and "MY======" would both decode to b"f").
    data = value.rstrip("=")
    pad_bits = {2: 2, 4: 4, 5: 1, 7: 3}.get(len(data) % 8, 0)
    if pad_bits:
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
        if alphabet.index(data[-1]) & ((1 << pad_bits) - 1):
            return False
    return True


@validator
def base58(value: str, /):
    """Return whether or not given value is a valid base58 encoding.

    Examples:
        >>> base58('14pq6y9H2DLGahPsM4s7ugsNSD2uxpHsJx')
        True
        >>> base58('cUSECm5YzcXJwP')
        True

    Args:
        value:
            base58 string to validate.

    Returns:
        (Literal[True]): If `value` is a valid base58 encoding.
        (ValidationError): If `value` is an invalid base58 encoding.
    """
    return re.fullmatch(r"^[1-9A-HJ-NP-Za-km-z]+$", value) if value else False


@validator
def base64(value: str, /):
    """Return whether or not given value is a valid base64 encoding.

    The pad bits in the final symbol must be zero, as required by
    RFC 4648 section 3.5, so non-canonical encodings such as ``YR==``
    are rejected even though some decoders accept them.

    Examples:
        >>> base64('Y2hhcmFjdGVyIHNldA==')
        True
        >>> base64('YR==')
        ValidationError(func=base64, args={'value': 'YR=='})
        >>> base64('cUSECm5YzcXJwP')
        ValidationError(func=base64, args={'value': 'cUSECm5YzcXJwP'})

    Args:
        value:
            base64 string to validate.

    Returns:
        (Literal[True]): If `value` is a valid base64 encoding.
        (ValidationError): If `value` is an invalid base64 encoding.
    """
    if not value or not re.fullmatch(
        r"^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$", value
    ):
        return False
    # RFC 4648 section 3.5: the pad bits in the final symbol must be
    # zero, otherwise the same bytes have several encodings ("YR=="
    # and "YQ==" would both decode to b"a").
    pad_bits = 4 if value.endswith("==") else 2 if value.endswith("=") else 0
    if pad_bits:
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
        if alphabet.index(value.rstrip("=")[-1]) & ((1 << pad_bits) - 1):
            return False
    return True
