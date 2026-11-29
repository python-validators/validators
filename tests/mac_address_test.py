#TODO


"""Tests for validators.mac_address using ISP, Logic Coverage, and boundary/branch checks."""

import pytest

from validators.mac_address import mac_address
from validators.utils import ValidationError


def _assert_invalid(result) -> None:
    """Confirm invalid validations return a falsy ValidationError."""
    assert isinstance(result, ValidationError)
    assert not result


# ---------------------------------------------------------------------------
# 1. ISP: Argument type (Table 2 - All validators)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        pytest.param(
            "01:23:45:67:ab:CD", 
            True, 
            id="str_valid"
        ),
        pytest.param(
            "", 
            False, 
        id="str_empty"
        ),
        pytest.param(
            None, 
            False, 
            id="none"
        ),
        pytest.param(
            0, 
            False, 
            id="int_zero"
        ),
        pytest.param(
            123, 
            False, 
            id="int_positive"
        ),
        pytest.param(
            b"01:23:45:67:ab:CD", 
            False, 
            id="bytes_mac"
        ),
        pytest.param(
            b"", 
            False, 
            id="bytes_empty"
        ),
    ],
)
def test_mac_address_argument_types(value, is_valid):
    """Cover argument types from Table 2; non-str types raise TypeError caught as ValidationError."""
    result = mac_address(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 2. ISP: Pairwise Coverage (PWC) & Emptiness (Table 2 - mac_address)
# ---------------------------------------------------------------------------
# Because non-empty ACoC across (Separators [4] x Group count [3] x Hex validity [2])
# yields 24 combinations (> 20), these 12 tests form a minimal Pairwise Covering
# Array covering every parameter pair, plus the Emptiness block:
#
#   ID     | Separators  | Group count  | Hex validity
#   -------+-------------+--------------+-------------
#   pwc1   | All colons  | Too few      | All hex
#   pwc2   | All colons  | Exactly six  | Non-hex
#   pwc3   | All colons  | Too many     | All hex
#   pwc4   | All hyphens | Too few      | Non-hex
#   pwc5   | All hyphens | Exactly six  | All hex
#   pwc6   | All hyphens | Too many     | Non-hex
#   pwc7   | Mixed       | Too few      | All hex
#   pwc8   | Mixed       | Exactly six  | Non-hex
#   pwc9   | Mixed       | Too many     | All hex
#   pwc10  | None        | Too few      | Non-hex
#   pwc11  | None        | Exactly six  | All hex
#   pwc12  | None        | Too many     | Non-hex


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        pytest.param(
            "01:23:45:67:ab", 
            False, 
            id="pwc1_colons_few_hex"
        ),
        pytest.param(
            "01:23:45:67:ab:zz", 
            False, 
            id="pwc2_colons_six_nonhex"
        ),
        pytest.param(
            "01:23:45:67:89:ab:cd", 
            False, 
            id="pwc3_colons_many_hex"
        ),
        pytest.param(
            "01-23-45-67-zz", 
            False, 
            id="pwc4_hyphens_few_nonhex"
        ),
        pytest.param(
            "01-23-45-67-ab-CD", 
            True, 
            id="pwc5_hyphens_six_hex"
        ),
        pytest.param(
            "01-23-45-67-89-ab-zz", 
            False, 
            id="pwc6_hyphens_many_nonhex"
        ),
        pytest.param(
            "01:23-45:67-ab", 
            False, 
            id="pwc7_mixed_few_hex"
        ),
        pytest.param(
            "01:23:45:67:ab-zz", 
            False, 
            id="pwc8_mixed_six_nonhex"
        ),
        pytest.param(
            "01:23:45:67:89:ab-cd", 
            False, 
            id="pwc9_mixed_many_hex"
        ),
        pytest.param(
            "01234567gz", 
            False, 
            id="pwc10_none_few_nonhex"
        ),
        pytest.param(
            "01234567abCD", 
            False, 
            id="pwc11_none_six_hex"
        ),
        pytest.param(
            "0123456789abgz", 
            False, 
            id="pwc12_none_many_nonhex"
        ),
        pytest.param(
            "", 
            False, 
            id="empty_string"
        ),
    ],
)
def test_mac_address_isp_pairwise_and_empty(value, is_valid):
    """Verify Pairwise Coverage (PWC) across mac_address characteristics and Emptiness."""
    result = mac_address(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 3. Logic Coverage (PC, CC, CACC) for compound predicates
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        # Predicate P1 (Section 2.4): A and B
        #   A: ":" in value
        #   B: "-" in value
        pytest.param(
            "01:23:45:67:89-ab", 
            False, 
            id="both_colon_and_hyphen"
        ),  # A=T, B=T -> P1=T
        pytest.param(
            "01:23:45:67:ab:CD", 
            True, 
            id="only_colons_valid"
        ),       # A=T, B=F -> P1=F
        pytest.param(
            "01-23-45-67-ab-CD", 
            True, 
            id="only_hyphens_valid"
        ),      # A=F, B=T -> P1=F
        pytest.param(
            "01234567abCD", 
            False, 
            id="no_separators"
        ),      # A=F, B=F -> P1=F
    ],
)
def test_logic_coverage_separator_predicate(value, is_valid):
    """CACC/CC/PC for the mixed-separator predicate (':' in value and '-' in value)."""
    result = mac_address(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        # Conditional return: re.fullmatch(...) if value else False
        pytest.param(
            "", 
            False, 
            id="empty_falsy"
        ),
        pytest.param(
            "01:23:45:67:ab:CD", 
            True, 
            id="nonempty_valid_colons"
        ),
        pytest.param(
            "01-23-45-67-ab-CD", 
            True, 
            id="nonempty_valid_hyphens"
        ),
        pytest.param(
            "01:23:45:67:ab:zz", 
            False, 
            id="nonempty_invalid_format"
        ),
    ],
)
def test_logic_coverage_return_condition(value, is_valid):
    """Exercise both branches of the conditional return and fullmatch result."""
    result = mac_address(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 4. Boundary, Branch, and Mutation-Killing Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        # Hex character-class boundaries (0-9, A-F, a-f and adjacent ASCII chars)
        pytest.param(
            "00:00:00:00:00:00", 
            True, 
            id="all_zeros"
        ),
        pytest.param(
            "99:99:99:99:99:99", 
            True, 
            id="all_nines"
        ),
        pytest.param(
            "AA:BB:CC:DD:EE:FF", 
            True, 
            id="uppercase_hex"
        ),
        pytest.param(
            "aa:bb:cc:dd:ee:ff", 
            True, 
            id="lowercase_hex"
        ),
        pytest.param(
            "01:23:45:67:aB:Cd", 
            True, 
            id="mixed_case_hex"
        ),
        pytest.param(
            "/0:00:00:00:00:00", 
            False, 
            id="before_zero_slash"
        ),
        pytest.param(
            "0::00:00:00:00:00", 
            False, 
            id="colon_instead_of_digit"
        ),
        pytest.param(
            "@0:00:00:00:00:00", 
            False, 
            id="before_upper_a_at"
        ),
        pytest.param(
            "G0:00:00:00:00:00", 
            False, 
            id="after_upper_f_g"
        ),
        pytest.param(
            "`0:00:00:00:00:00", 
            False, 
            id="before_lower_a_backtick"
        ),
        pytest.param(
            "g0:00:00:00:00:00", 
            False, 
            id="after_lower_f_g"
        ),
        pytest.param(
            "0g:23:45:67:89:ab", 
            False, 
            id="bad_hex_second_char"
        ),
        pytest.param(
            "01:23:45:67:89:G0", 
            False, 
            id="bad_hex_last_group_first"
        ),
        pytest.param(
            "01:23:45:67:89:aG", 
            False, 
            id="bad_hex_last_group_second"
        ),
        # Group-size {2} and group-count {5} boundaries
        pytest.param(
            "1:23:45:67:89:ab", 
            False, 
            id="one_digit_first_group"
        ),
        pytest.param(
            "01:2:45:67:89:ab", 
            False, 
            id="one_digit_middle_group"
        ),
        pytest.param(
            "01:23:45:67:89:a", 
            False, 
            id="one_digit_last_group"
        ),
        pytest.param(
            "012:23:45:67:89:ab", 
            False, 
            id="three_digits_first_group"
        ),
        pytest.param(
            "01:23:45:67:89:abc", 
            False, 
            id="three_digits_last_group"
        ),
        pytest.param(
            "01:23:45:67:89", 
            False, 
            id="five_groups"
        ),
        pytest.param(
            "01:23:45:67:89:ab:cd", 
            False, 
            id="seven_groups"
        ),
        pytest.param(
            "01:23:45:67:89:ab:cd:ef", 
            False, 
            id="eui64_eight_groups"
        ),
        # Leading, trailing, and repeated separators
        pytest.param(
            ":01:23:45:67:89:ab", 
            False, 
            id="leading_colon"
        ),
        pytest.param(
            "01:23:45:67:89:ab:", 
            False, 
            id="trailing_colon"
        ),
        pytest.param(
            "01:23::45:67:89:ab", 
            False, 
            id="double_colon"
        ),
        pytest.param(
            "-01-23-45-67-89-ab", 
            False, 
            id="leading_hyphen"
        ),
        pytest.param(
            "01-23-45-67-89-ab-", 
            False, 
            id="trailing_hyphen"
        ),
        pytest.param(
            "01-23--45-67-89-ab", 
            False, 
            id="double_hyphen"
        ),
        # Unsupported MAC notations
        pytest.param(
            "0123.4567.89ab", 
            False, 
            id="cisco_dots"
        ),
        pytest.param(
            "0123456789ab", 
            False, 
            id="bare_hex"
        ),
        pytest.param(
            "01 23 45 67 89 ab", 
            False, 
            id="spaces"
        ),
        pytest.param(
            "01_23_45_67_89_ab", 
            False, 
            id="underscores"
        ),
        # Whitespace, newline, and anchor mutation killers (fullmatch vs match)
        pytest.param(
            " 01:23:45:67:89:ab", 
            False, 
            id="leading_space"
        ),
        pytest.param(
            "01:23:45:67:89:ab ", 
            False, 
            id="trailing_space"
        ),
        pytest.param(
            "01:23:45:67:89:ab\n", 
            False, 
            id="trailing_newline"
        ),
        pytest.param(
            "xx01:23:45:67:89:ab", 
            False, 
            id="leading_text"
        ),
        pytest.param(
            "01:23:45:67:89:abxx", 
            False, 
            id="trailing_text"
        ),
        # Mixed-separator positions
        pytest.param(
            "01:23:45:67:89-ab", 
            False, 
            id="mixed_colon_then_hyphen"
        ),
        pytest.param(
            "01-23-45-67-89:ab", 
            False, 
            id="mixed_hyphen_then_colon"
        ),
        pytest.param(
            "01:23-45:67-89:ab", 
            False, 
            id="mixed_alternating"
        ),
        pytest.param(
            "01:23:45:67:89:ab-", 
            False, 
            id="mixed_trailing_hyphen"
        ),
    ],
)
def test_mac_address_boundaries_and_format(value, is_valid):
    """Test hex bounds, group counts, separator placement, and fullmatch edge cases."""
    result = mac_address(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)