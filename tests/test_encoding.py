"""Test Encodings."""

# standard
from typing import Callable

# external
import pytest

# local
from validators import ValidationError, base16, base32, base58, base64

# ==> base16 <== #


@pytest.mark.parametrize(
    "value",
    [
        "a3f4b2",
        "01ef",
        "abcdef0123456789",
        "1234567890abcdef",
        "1a2b3c",
        "abcdef",
        "000102030405060708090A0B0C0D0E0F",
    ],
)
def test_returns_true_on_valid_base16(value: str):
    """Test returns true on valid base16."""
    assert base16(value)


@pytest.mark.parametrize(
    "value",
    ["12345g", "hello world", "1234567890abcdeg", "GHIJKL", "12345G", "!@#$%^", "1a2h3c", "a3f4Z1"],
)
def test_returns_failed_validation_on_invalid_base16(value: str):
    """Test returns failed validation on invalid base16."""
    assert isinstance(base16(value), ValidationError)


@pytest.mark.parametrize("value", ["0", "a", "ABC", "012345678", "abcdef01234567890"])
def test_base16_rejects_incomplete_bytes(value: str):
    """Reject a dangling half-byte even when every character is hexadecimal."""
    assert isinstance(base16(value), ValidationError)


# ==> base32 <== #


@pytest.mark.parametrize(
    "value",
    [
        "JBSWY3DPEHPK3PXP",
        "MFRGGZDFMZTWQ2LK",
        "MZXW6YTBOI======",
        "MFZWIZLTOQ======",
        "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ",
        "MFRGGZDFMZTWQ2LKNNWG23Q=",
    ],
)
def test_returns_true_on_valid_base32(value: str):
    """Test returns true on valid base32."""
    assert base32(value)


@pytest.mark.parametrize(
    "value",
    [
        "ThisIsNotBase32!",
        "12345!",
        "Any==invalid=base32=",
        "MzXW6yTBOI======",
        "JBSWY8DPEHPK9PXP",
        "MfZW3zLT9Q======",
    ],
)
def test_returns_failed_validation_on_invalid_base32(value: str):
    """Test returns failed validation on invalid base32."""
    assert isinstance(base32(value), ValidationError)


# ==> base58 <== #


@pytest.mark.parametrize(
    "value",
    [
        "cUSECaVvAiV3srWbFRvVPzm5YzcXJwPSwZfE7veYPHoXmR9h6YMQ",
        "18KToMF5ckjXBYt2HAj77qsG3GPeej3PZn",
        "n4FFXRNNEW1aA2WPscSuzHTCjzjs4TVE2Z",
        "38XzQ9dPGb1uqbZsjPtUajp7omy8aefjqj",
    ],
)
def test_returns_true_on_valid_base58(value: str):
    """Test returns true on valid base58."""
    assert base58(value)


@pytest.mark.parametrize(
    "value",
    ["ThisIsAReallyLongStringThatIsDefinitelyNotBase58Encoded", "abcABC!@#", "InvalidBase58!"],
)
def test_returns_failed_validation_on_invalid_base58(value: str):
    """Test returns failed validation on invalid base58."""
    assert isinstance(base58(value), ValidationError)


# ==> base64 <== #


@pytest.mark.parametrize(
    "value",
    ["SGVsbG8gV29ybGQ=", "U29tZSBkYXRhIHN0cmluZw==", "YW55IGNhcm5hbCBwbGVhcw=="],
)
def test_returns_true_on_valid_base64(value: str):
    """Test returns true on valid base64."""
    assert base64(value)


@pytest.mark.parametrize(
    "value",
    ["SGVsbG8gV29ybGQ", "U29tZSBkYXRhIHN0cmluZw", "YW55IGNhcm5hbCBwbGVhc"],
)
def test_returns_failed_validation_on_invalid_base64(value: str):
    """Test returns failed validation on invalid base64."""
    assert isinstance(base64(value), ValidationError)


@pytest.mark.parametrize(
    "validate, value",
    [(base16, "a3f4b2"), (base32, "MFZWIZLTOQ======"), (base58, "18KToMF5"), (base64, "SGVsbG8=")],
)
@pytest.mark.parametrize("suffix", ["\n", "\r\n", " ", "\nextra"])
def test_encoding_rejects_trailing_characters(
    validate: Callable[[str], object], value: str, suffix: str
):
    """Reject characters outside the encoded value."""
    assert isinstance(validate(value + suffix), ValidationError)


@pytest.mark.parametrize("value", ["A", "AAA", "AAAAAA", "AB=", "AB===", "AB=======", "ABCDEFGH="])
def test_base32_rejects_invalid_length_and_padding(value: str):
    """Reject symbol counts and padding that cannot encode whole bytes."""
    assert isinstance(base32(value), ValidationError)


@pytest.mark.parametrize("value", ["MY======", "MZXQ====", "MZXW6===", "MZXW6YQ=", "MZXW6YTB"])
def test_base32_accepts_valid_final_quanta(value: str):
    """Accept each legal final quantum with or without padding."""
    assert base32(value) is True
    assert base32(value.rstrip("=")) is True


@pytest.mark.parametrize(
    "validate, value",
    [
        (base32, "MZ======"),
        (base32, "MZ"),
        (base32, "MZXR===="),
        (base32, "MZXW6YR="),
        (base64, "YR=="),
        (base64, "YWJ="),
    ],
)
def test_encoding_rejects_nonzero_pad_bits(validate: Callable[[str], object], value: str):
    """Reject encodings whose final symbol has nonzero pad bits.

    Each value decodes to the same bytes as its canonical encoding
    (``MY======``/``MZXQ====``/``MZXW6YQ=``/``YQ==``/``YWI=``), which
    RFC 4648 section 3.5 does not allow.
    """
    assert isinstance(validate(value), ValidationError)
