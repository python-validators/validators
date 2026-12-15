"""India."""

# standard
import re

# local
from validators.utils import validator


@validator
def ind_aadhar(value: str):
    """Validate an indian aadhar card number.

    Examples:
        >>> ind_aadhar('3675 9834 6015')
        True
        >>> ind_aadhar('3675 ABVC 2133')
        ValidationError(func=ind_aadhar, args={'value': '3675 ABVC 2133'})

    Args:
        value: Aadhar card number string to validate.

    Returns:
        (Literal[True]): If `value` is a valid aadhar card number.
        (ValidationError): If `value` is an invalid aadhar card number.
    """
    return re.fullmatch(r"^[2-9]{1}\d{3}\s\d{4}\s\d{4}$", value, re.ASCII)


@validator
def ind_pan(value: str):
    """Validate a pan card number.

    The fourth character is the holder type: P (individual), C (company),
    H (Hindu undivided family), F (firm), A (association of persons),
    T (trust), B (body of individuals), L (local authority),
    J (artificial juridical person), G (government) or K (krish).

    Examples:
        >>> ind_pan('ABCPE9999K')
        True
        >>> ind_pan('ABC5d7896B')
        ValidationError(func=ind_pan, args={'value': 'ABC5d7896B'})
        >>> ind_pan('ABCDE9999K')  # D is not a holder type
        ValidationError(func=ind_pan, args={'value': 'ABCDE9999K'})

    Args:
        value: PAN card number string to validate.

    Returns:
        (Literal[True]): If `value` is a valid PAN card number.
        (ValidationError): If `value` is an invalid PAN card number.
    """
    return re.fullmatch(r"[A-Z]{3}[ABCFGHJKLPT][A-Z]\d{4}[A-Z]", value, re.ASCII)
