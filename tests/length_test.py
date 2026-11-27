#TODO

"""Tests for validators.length using ISP, Logic Coverage, and boundary/branch checks."""

import pytest

from validators.length import length
from validators.utils import ValidationError


def _assert_invalid(result) -> None:
    """Confirm invalid validations return a falsy ValidationError."""
    assert isinstance(result, ValidationError)
    assert not result


# ---------------------------------------------------------------------------
# 1. ISP: Argument type (Table 2 - All validators)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "kwargs", "is_valid"),
    [
        pytest.param("something", {"min_val": 2, "max_val": 10}, True, id="str_valid"),
        pytest.param("", {"min_val": 0, "max_val": 5}, True, id="str_empty_valid"),
        pytest.param(None, {"min_val": 1}, False, id="none"),
        pytest.param(0, {"min_val": 0}, False, id="int_zero"),
        pytest.param(123, {"min_val": 1}, False, id="int_positive"),
        # length() delegates directly to len(value) without checking isinstance(value, str),
        # so bytes values succeed when byte length falls within bounds.
        pytest.param(b"hello", {"min_val": 1, "max_val": 5}, True, id="bytes_in_range"),
        pytest.param(b"hello", {"max_val": 3}, False, id="bytes_out_of_range"),
        pytest.param(b"", {"min_val": 1}, False, id="bytes_empty_rejected"),
    ],
)
def test_length_argument_types(value, kwargs, is_valid):
    """Cover argument types from Table 2 (str, None, int, bytes)."""
    result = length(value, **kwargs)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 2. ISP: Pairwise Coverage (PWC) & String-Against-Bounds (Table 2 - length)
# ---------------------------------------------------------------------------
# Full ACoC across (min_val [4] x max_val [4] x String length [5]) yields 80
# combinations (> 20), many of which are infeasible (e.g., max_val cannot be
# below an unset min_val, and len(value) cannot be below min_val=0).
# These 16 tests cover all feasible parameter pairs across the three factors:
#
#   ID    | min_val  | max_val      | String length vs bounds
#   ------+----------+--------------+------------------------
#   pwc1  | Unset    | Unset        | Between
#   pwc2  | Unset    | Negative     | Above maximum
#   pwc3  | Unset    | >= min_val   | At maximum
#   pwc4  | Unset    | >= min_val   | Above maximum
#   pwc5  | Negative | Unset        | Between
#   pwc6  | Negative | Negative     | Above maximum
#   pwc7  | Negative | >= min_val   | Between
#   pwc8  | Zero     | Unset        | At minimum
#   pwc9  | Zero     | Negative     | Above maximum
#   pwc10 | Zero     | >= min_val   | Between
#   pwc11 | Zero     | >= min_val   | At maximum
#   pwc12 | Zero     | >= min_val   | Above maximum
#   pwc13 | Positive | Unset        | Below minimum
#   pwc14 | Positive | Negative     | Above maximum
#   pwc15 | Positive | >= min_val   | Below minimum
#   pwc16 | Positive | < min_val    | Between


@pytest.mark.parametrize(
    ("value", "min_val", "max_val", "is_valid"),
    [
        pytest.param("hello", None, None, True, id="pwc1_unset_min_unset_max"),
        pytest.param("hello", None, -1, False, id="pwc2_unset_min_neg_max"),
        pytest.param("hello", None, 5, True, id="pwc3_unset_min_at_max"),
        pytest.param("toolong", None, 5, False, id="pwc4_unset_min_above_max"),
        pytest.param("hello", -1, None, False, id="pwc5_neg_min_unset_max"),
        pytest.param("hello", -1, -2, False, id="pwc6_neg_min_neg_max"),
        pytest.param("hi", -1, 5, False, id="pwc7_neg_min_valid_max"),
        pytest.param("", 0, None, True, id="pwc8_zero_min_unset_max_at_min"),
        pytest.param("a", 0, -1, False, id="pwc9_zero_min_neg_max"),
        pytest.param("abc", 0, 5, True, id="pwc10_zero_min_between"),
        pytest.param("hello", 0, 5, True, id="pwc11_zero_min_at_max"),
        pytest.param("toolong", 0, 5, False, id="pwc12_zero_min_above_max"),
        pytest.param("ab", 3, None, False, id="pwc13_pos_min_unset_max_below"),
        pytest.param("abc", 3, -1, False, id="pwc14_pos_min_neg_max"),
        pytest.param("ab", 3, 5, False, id="pwc15_pos_min_valid_max_below"),
        pytest.param("abc", 5, 2, False, id="pwc16_pos_min_inverted_max"),
    ],
)
def test_length_isp_pairwise(value, min_val, max_val, is_valid):
    """Verify Pairwise Coverage (PWC) across all feasible length ISP characteristics."""
    result = length(value, min_val=min_val, max_val=max_val)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        pytest.param("ab", False, id="below_minimum"),
        pytest.param("abc", True, id="at_minimum"),
        pytest.param("abcd", True, id="between_bounds"),
        pytest.param("abcde", True, id="at_maximum"),
        pytest.param("abcdef", False, id="above_maximum"),
    ],
)
def test_length_isp_string_against_bounds(value, is_valid):
    """Cover all five string-length blocks (below, at min, between, at max, above) for [3, 5]."""
    result = length(value, min_val=3, max_val=5)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 3. Logic Coverage (PC, CC, CACC) for compound predicates
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "min_val", "is_valid"),
    [
        # Predicate P1 (Section 2.4 example): A and B
        #   A: min_val is not None
        #   B: min_val < 0
        #
        # Infeasible row: (A=F, B=T) is impossible because min_val < 0 cannot be
        # true when min_val is None (and short-circuits in Python). As noted in
        # Section 2.4, Predicate Coverage and Clause Coverage cover A while CACC
        # covers B via (T, T) vs (T, F).
        pytest.param("hello", -1, False, id="min_val_negative"),    # A=T, B=T -> P1=T
        pytest.param("hello", 0, True, id="min_val_zero"),         # A=T, B=F -> P1=F
        pytest.param("hello", 2, True, id="min_val_positive"),     # A=T, B=F -> P1=F
        pytest.param("hello", None, True, id="min_val_none"),      # A=F (short-circuits B) -> P1=F
    ],
)
def test_logic_coverage_min_val_predicate(value, min_val, is_valid):
    """CACC/CC/PC for (min_val is not None and min_val < 0)."""
    result = length(value, min_val=min_val, max_val=10)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "max_val", "is_valid"),
    [
        # Predicate P2: C and D
        #   C: max_val is not None
        #   D: max_val < 0
        #
        # Infeasible row: (C=F, D=T) is impossible because max_val < 0 cannot be
        # true when max_val is None.
        pytest.param("hello", -1, False, id="max_val_negative"),    # C=T, D=T -> P2=T
        pytest.param("", 0, True, id="max_val_zero"),              # C=T, D=F -> P2=F
        pytest.param("hello", 5, True, id="max_val_positive"),     # C=T, D=F -> P2=F
        pytest.param("hello", None, True, id="max_val_none"),      # C=F (short-circuits D) -> P2=F
    ],
)
def test_logic_coverage_max_val_predicate(value, max_val, is_valid):
    """CACC/CC/PC for (max_val is not None and max_val < 0)."""
    result = length(value, min_val=0, max_val=max_val)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 4. Boundary, Branch, and Mutation-Killing Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "min_val", "max_val", "is_valid"),
    [
        # Zero-length & zero-bound boundaries (kill `< 0` -> `<= 0` and falsy-zero bugs)
        pytest.param("", 0, 0, True, id="empty_exact_zero_bounds"),
        pytest.param("", 0, None, True, id="empty_zero_min_only"),
        pytest.param("", None, 0, True, id="empty_zero_max_only"),
        pytest.param("a", None, 0, False, id="nonempty_zero_max_fails"),
        pytest.param("a", 0, None, True, id="min_zero_boundary_not_negative"),
        # Negative bound bypass killers (ensure negative check runs before between())
        pytest.param("a", -1, 5, False, id="min_minus_one_with_valid_max"),
        pytest.param("a", 0, -1, False, id="max_minus_one_with_valid_min"),
        # Exact equal bounds (min_val == max_val)
        pytest.param("something", 9, 9, True, id="exact_equal_bounds_match"),
        pytest.param("somethin", 9, 9, False, id="exact_equal_bounds_short"),
        pytest.param("somethings", 9, 9, False, id="exact_equal_bounds_long"),
        # Inverted bounds (min_val > max_val delegated to between())
        pytest.param("abc", 5, 3, False, id="inverted_bounds_equal_to_len"),
        pytest.param("abcd", 4, 3, False, id="inverted_bounds_one_apart"),
        # Whitespace and Unicode code-point counting via Python len()
        pytest.param("   ", 3, 3, True, id="whitespace_counts_as_chars"),
        pytest.param("caf\u00e9", 4, 4, True, id="unicode_precomposed_codepoints"),
        pytest.param("cafe\u0301", 5, 5, True, id="unicode_decomposed_codepoints"),
        pytest.param("\U0001f600", 1, 1, True, id="emoji_single_codepoint"),
        # Invalid bound types caught as TypeError -> ValidationError
        pytest.param("abc", "2", 5, False, id="non_int_min_val_type_error"),
        pytest.param("abc", 1, "5", False, id="non_int_max_val_type_error"),
    ],
)
def test_length_boundaries_and_edge_cases(value, min_val, max_val, is_valid):
    """Test zero/negative boundaries, equal/inverted bounds, Unicode len(), and bound types."""
    result = length(value, min_val=min_val, max_val=max_val)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)