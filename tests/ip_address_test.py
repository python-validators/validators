"""Tests for validators.ip_address (ipv4 and ipv6) using ISP, Logic Coverage, and boundary checks."""

import pytest

from validators.ip_address import ipv4, ipv6
from validators.utils import ValidationError


def _assert_invalid(result) -> None:
    """Confirm invalid validations return a falsy ValidationError."""
    assert isinstance(result, ValidationError)
    assert not result


# ---------------------------------------------------------------------------
# 1. ISP: Argument type (Table 2 - All validators) & Section 2.2 Defects
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("func", "value", "is_valid"),
    [
        pytest.param(
            ipv4, 
            "192.0.2.1", 
            True, 
            id="ipv4_str"
        ),
        pytest.param(
            ipv4, 
            "", 
            False, 
            id="ipv4_empty"
        ),
        pytest.param(
            ipv4, 
            None, 
            False, 
            id="ipv4_none"
        ),
        pytest.param(
            ipv4, 
            0, 
            False, 
            id="ipv4_int_zero"
        ),
        pytest.param(
            ipv4, 
            b"192.0.2.1", 
            False, 
            id="ipv4_bytes_str"
        ),
        pytest.param(
            ipv4, 
            b"", 
            False, 
            id="ipv4_bytes_empty"
        ),
        pytest.param(
            ipv6, 
            "2001:db8::1", 
            True, 
            id="ipv6_str"
        ),
        pytest.param(
            ipv6, 
            "", 
            False, 
            id="ipv6_empty"
        ),
        pytest.param(
            ipv6, 
            None, 
            False, 
            id="ipv6_none"
        ),
        pytest.param(
            ipv6, 
            0, 
            False, 
            id="ipv6_int_zero"
        ),
        pytest.param(
            ipv6, 
            b"2001:db8::1", 
            False, 
            id="ipv6_bytes_str"
        ),
        pytest.param(
            ipv6, 
            b"", 
            False, 
            id="ipv6_bytes_empty"
        ),
    ],
)
def test_ip_argument_types(func, value, is_valid):
    """Cover non-defect argument types from Table 2 (str, None, falsy int, bytes)."""
    result = func(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("func", "value"),
    [
        pytest.param(
            ipv4, 
            123, 
            id="ipv4_int_123_returns_true"
        ),
        pytest.param(
            ipv6, 
            123, 
            id="ipv6_int_123_returns_true"
        ),
    ],
)
def test_ip_truthy_int_accepted_defect(func, value):
    """Document Section 2.2 defect: ipaddress accepts positive integers as valid addresses."""
    assert func(value) is True


@pytest.mark.parametrize(
    ("func", "kwargs"),
    [
        pytest.param(
            ipv4, 
            {"strict": True}, 
            id="ipv4_int_123_strict"
        ),
        pytest.param(
            ipv4, 
            {"private": True}, 
            id="ipv4_int_123_private"
        ),
        pytest.param(
            ipv6, 
            {"strict": True}, 
            id="ipv6_int_123_strict"
        ),
    ],
)
def test_ip_truthy_int_attribute_error_defect(func, kwargs):
    """Document Section 2.2 defect: string methods on int input raise AttributeError."""
    with pytest.raises(AttributeError):
        func(123, **kwargs)


# ---------------------------------------------------------------------------
# 2. ISP: Pairwise Coverage (PWC) & Option Flag Matching (Table 2 - ipv4 / ipv6)
# ---------------------------------------------------------------------------
# Because ACoC across ipv4 characteristics (Octet count [3] x private flag [3]
# x Octet value [2] x Address class [2] x cidr [2] x strict [2] x host_bit [2])
# yields 288 combinations (> 20), these 9 tests form a Pairwise Covering Array
# covering every parameter pair across all 7 ipv4 characteristics:
#
#   ID   | Octets | private | Value | Class | cidr | strict | host_bit
#   -----+--------+---------+-------+-------+------+--------+---------
#   pwc1 | few    | None    | 0-255 | priv  | T    | T      | T
#   pwc2 | few    | True    | 256+  | pub   | F    | T      | T
#   pwc3 | few    | False   | 0-255 | priv  | F    | F      | F
#   pwc4 | four   | None    | 0-255 | pub   | F    | F      | F
#   pwc5 | four   | True    | 0-255 | priv  | T    | T      | F
#   pwc6 | four   | False   | 256+  | priv  | T    | T      | T
#   pwc7 | many   | None    | 256+  | priv  | T    | T      | F
#   pwc8 | many   | True    | 0-255 | priv  | F    | F      | T
#   pwc9 | many   | False   | 256+  | pub   | T    | F      | F


@pytest.mark.parametrize(
    ("value", "private", "cidr", "strict", "host_bit", "is_valid"),
    [
        pytest.param(
            "10.0.1/24", 
            None, 
            True, 
            True, 
            True, 
            False, 
            id="pwc1_few_priv_cidr_strict"
        ),
        pytest.param(
            "300.1.1", 
            True, 
            False, 
            True, 
            True, 
            False, 
            id="pwc2_few_256plus_noncidr"
        ),
        pytest.param(
            "192.168.1", 
            False, 
            False, 
            False, 
            False, 
            False, 
            id="pwc3_few_priv_noncidr"
        ),
        pytest.param(
            "8.8.8.8", 
            None, 
            False, 
            False, 
            False, 
            True, 
            id="pwc4_valid_public_noncidr"
        ),
        pytest.param(
            "10.0.0.0/8", 
            True, 
            True, 
            True, 
            False, 
            True, 
            id="pwc5_valid_priv_cidr_strict"
        ),
        pytest.param(
            "192.168.300.1/24", 
            False, 
            True, 
            True, 
            True, 
            False, 
            id="pwc6_four_256plus_cidr"
        ),
        pytest.param(
            "10.0.0.1.256/24", 
            None, 
            True, 
            True, 
            False, 
            False, 
            id="pwc7_many_256plus_cidr"
        ),
        pytest.param(
            "127.0.0.1.1", 
            True, 
            False, 
            False, 
            True, 
            False, 
            id="pwc8_many_priv_noncidr"
        ),
        pytest.param(
            "8.8.8.8.999", 
            False, 
            True, 
            False, 
            False, 
            False, 
            id="pwc9_many_256plus_public"
        ),
    ],
)
def test_ipv4_isp_pairwise(value, private, cidr, strict, host_bit, is_valid):
    """Verify Pairwise Coverage (PWC) across all ipv4 ISP characteristics."""
    result = ipv4(
        value,
        cidr=cidr,
        strict=strict,
        private=private,
        host_bit=host_bit,
    )
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "kwargs", "is_valid"),
    [
        pytest.param(
            "192.0.2.0/24", 
            {"cidr": True},
            True, 
            id="cidr_on_with_prefix"
        ),
        pytest.param(
            "192.0.2.0/24", 
            {"cidr": False}, 
            False, 
            id="cidr_off_with_prefix"
        ),
        pytest.param(
            "192.0.2.1", 
            {"cidr": False}, 
            True, 
            id="cidr_off_plain_ip"
        ),
        pytest.param(
            "192.0.2.0/24", 
            {"strict": True}, 
            True, 
            id="strict_on_with_prefix"
        ),
        pytest.param(
            "192.0.2.1", 
            {"strict": True}, 
            False, 
            id="strict_on_without_prefix"
        ),
        pytest.param(
            "192.0.2.1", 
            {"strict": False}, 
            True, 
            id="strict_off_without_prefix"
        ),
        pytest.param(
            "192.0.2.1", 
            {"cidr": False, "strict": True}, 
            True, 
            id="strict_ignored_when_cidr_off"
        ),
        pytest.param(
            "192.0.2.1/24", 
            {"host_bit": True}, 
            True, 
            id="host_bit_on_with_host_bits"
        ),
        pytest.param(
            "192.0.2.1/24", 
            {"host_bit": False}, 
            False, 
            id="host_bit_off_with_host_bits"
        ),
        pytest.param(
            "192.0.2.0/24", 
            {"host_bit": False}, 
            True, 
            id="host_bit_off_network_addr"
        ),
        pytest.param(
            "192.0.2.1/32", 
            {"host_bit": False}, 
            True, 
            id="host_bit_off_slash_32"
        ),
        pytest.param(
            "192.0.2.1", 
            {"host_bit": False}, 
            True, 
            id="host_bit_off_plain_ip"
        ),
        pytest.param(
            "10.0.0.1", 
            {"private": None}, 
            True, 
            id="private_none_allows_private"
        ),
        pytest.param(
            "8.8.8.8", 
            {"private": None}, 
            True, 
            id="private_none_allows_public"
        ),
        pytest.param(
            "10.0.0.1", 
            {"private": True}, 
            True, 
            id="private_true_allows_private"
        ),
        pytest.param(
            "8.8.8.8", 
            {"private": True}, 
            False, 
            id="private_true_rejects_public"
        ),
        pytest.param(
            "10.0.0.1", 
            {"private": False}, 
            False, 
            id="private_false_rejects_private"
        ),
        pytest.param(
            "8.8.8.8", 
            {"private": False}, 
            True, 
            id="private_false_allows_public"
        ),
    ],
)
def test_ipv4_isp_option_flags(value, kwargs, is_valid):
    """Ensure every ipv4 option flag toggles matching valid and invalid inputs."""
    result = ipv4(value, **kwargs)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# Because ipv6 (Hex group form [4] x cidr [2] x strict [2] x host_bit [2]) yields
# 32 combinations (> 20), these 8 tests provide Pairwise Coverage (PWC) for ipv6:
#
#   ID   | Form             | cidr | strict | host_bit
#   -----+------------------+------+--------+---------
#   pwc1 | compressed hex   | T    | F      | T
#   pwc2 | compressed hex   | F    | T      | F
#   pwc3 | ipv4-mapped      | T    | T      | F
#   pwc4 | ipv4-mapped      | F    | F      | T
#   pwc5 | too few groups   | T    | T      | T
#   pwc6 | too few groups   | F    | F      | F
#   pwc7 | too many groups  | T    | F      | F
#   pwc8 | non-hex digit    | F    | T      | T


@pytest.mark.parametrize(
    ("value", "cidr", "strict", "host_bit", "is_valid"),
    [
        pytest.param(
            "::1", 
            True, 
            False, 
            True, 
            True, 
            id="pwc1_compressed_cidr"
        ),
        pytest.param(
            "2001:db8::1", 
            False, 
            True, 
            False, 
            True, 
            id="pwc2_compressed_noncidr"
        ),
        pytest.param(
            "::ffff:192.0.2.0/120", 
            True, 
            True, 
            False, 
            True, 
            id="pwc3_ipv4_mapped_cidr"
        ),
        pytest.param(
            "::ffff:192.0.2.128", 
            False, 
            False, 
            True, 
            True, 
            id="pwc4_ipv4_mapped_noncidr"
        ),
        pytest.param(
            "2001:db8:1/64", 
            True, 
            True, 
            True, 
            False, 
            id="pwc5_too_few_cidr"
        ),
        pytest.param(
            "2001:db8:1", 
            False, 
            False, 
            False, 
            False, 
            id="pwc6_too_few_noncidr"
        ),
        pytest.param(
            "1:2:3:4:5:6:7:8:9", 
            True, 
            False, 
            False, 
            False, 
            id="pwc7_too_many_cidr"
        ),
        pytest.param(
            "2001:db8::g", 
            False, 
            True, 
            True, 
            False, 
            id="pwc8_bad_hex_noncidr"
        ),
    ],
)
def test_ipv6_isp_pairwise(value, cidr, strict, host_bit, is_valid):
    """Verify Pairwise Coverage (PWC) across ipv6 formats and option flags."""
    result = ipv6(value, cidr=cidr, strict=strict, host_bit=host_bit)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "kwargs", "is_valid"),
    [
        pytest.param(
            "2001:db8::/32", 
            {"cidr": True}, 
            True, 
            id="cidr_on_with_prefix"
        ),
        pytest.param(
            "2001:db8::/32", 
            {"cidr": False}, 
            False, 
            id="cidr_off_with_prefix"
        ),
        pytest.param(
            "2001:db8::1", 
            {"cidr": False}, 
            True, 
            id="cidr_off_plain_ip"
        ),
        pytest.param(
            "2001:db8::/32", 
            {"strict": True}, 
            True, 
            id="strict_on_with_prefix"
        ),
        pytest.param(
            "2001:db8::1", 
            {"strict": True}, 
            False, 
            id="strict_on_without_prefix"
        ),
        pytest.param(
            "2001:db8::1", 
            {"strict": False}, 
            True, 
            id="strict_off_without_prefix"
        ),
        pytest.param(
            "2001:db8::1", 
            {"cidr": False, "strict": True}, 
            True, 
            id="strict_ignored_when_cidr_off"
        ),
        pytest.param(
            "2001:db8::1/64", 
            {"host_bit": True}, 
            True, 
            id="host_bit_on_with_host_bits"
        ),
        pytest.param(
            "2001:db8::1/64", 
            {"host_bit": False}, 
            False, 
            id="host_bit_off_with_host_bits"
        ),
        pytest.param(
            "2001:db8::/64", 
            {"host_bit": False}, 
            True, 
            id="host_bit_off_network_addr"
        ),
        pytest.param(
            "2001:db8::1/128", 
            {"host_bit": False}, 
            True, 
            id="host_bit_off_slash_128"
        ),
        pytest.param(
            "2001:db8::1", 
            {"host_bit": False}, 
            True, 
            id="host_bit_off_plain_ip"
        ),
    ],
)
def test_ipv6_isp_option_flags(value, kwargs, is_valid):
    """Ensure every ipv6 option flag toggles matching valid and invalid inputs."""
    result = ipv6(value, **kwargs)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 3. Logic Coverage (PC, CC, CACC) for compound predicates
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "private", "is_valid"),
    [
        # Predicate P1 (_check_private_ip): A or B or C
        #   A: any(value.startswith(l_bit) for l_bit in {"10.", "192.168.", "169.254.", "127.", "0.0.0.0"})
        #   B: re.match(r"^172\.(?:1[6-9]|2\d|3[0-1])\.", value)
        #   C: re.match(r"^(?:22[4-9]|23[0-9]|24[0-9]|25[0-5])\.", value)
        #
        # Note: A, B, and C check disjoint leading octets, so at most one clause
        # can be True for any given IPv4 address.
        pytest.param(
            "10.0.0.1", 
            True, 
            True, 
            id="prefix_10_private"
        ),                     # A=T, B=F, C=F -> P1=T
        pytest.param(
            "10.0.0.1", 
            False, 
            False, 
            id="prefix_10_rejected_as_public"
        ),
        pytest.param(
            "192.168.1.1", 
            True, 
            True, 
            id="prefix_192_168_private"
        ),            # A=T, B=F, C=F -> P1=T
        pytest.param(
            "169.254.1.1", 
            True, 
            True, 
            id="prefix_169_254_link_local"
        ),         # A=T, B=F, C=F -> P1=T
        pytest.param(
            "127.0.0.1", 
            True, 
            True, 
            id="prefix_127_localhost"
        ),                # A=T, B=F, C=F -> P1=T
        pytest.param(
            "0.0.0.0", 
            True, 
            True, 
            id="prefix_0_0_0_0_loopback"
        ),               # A=T, B=F, C=F -> P1=T
        pytest.param(
            "172.16.0.1", 
            True, 
            True, 
            id="range_172_16_private"
        ),               # A=F, B=T, C=F -> P1=T
        pytest.param(
            "172.31.255.255", 
            True, 
            True, 
            id="range_172_31_private"
        ),           # A=F, B=T, C=F -> P1=T
        pytest.param(
            "172.16.0.1", 
            False, 
            False, 
            id="range_172_16_rejected_as_public"
        ),
        pytest.param(
            "224.0.0.1", 
            True, 
            True, 
            id="range_224_broadcast"
        ),                 # A=F, B=F, C=T -> P1=T
        pytest.param(
            "255.255.255.255", 
            True, 
            True, 
            id="range_255_broadcast"
        ),           # A=F, B=F, C=T -> P1=T
        pytest.param(
            "224.0.0.1", 
            False, 
            False, 
            id="range_224_rejected_as_public"
        ),
        pytest.param(
            "8.8.8.8", 
            False, 
            True, 
            id="public_ip_valid"
        ),                      # A=F, B=F, C=F -> P1=F
        pytest.param(
            "8.8.8.8", 
            True, 
            False, 
            id="public_ip_rejected_as_private"
        ),
    ],
)
def test_logic_coverage_private_ip_predicate(value, private, is_valid):
    """CACC/CC/PC for _check_private_ip's compound range predicate."""
    result = ipv4(value, private=private)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("func", "value", "strict", "is_valid"),
    [
        # Predicate P2 (Section 2.4): D and E
        #   D: strict
        #   E: value.count("/") != 1
        pytest.param(
            ipv4, 
            "192.0.2.1", 
            True, 
            False, 
            id="ipv4_strict_on_no_slash"
        ),          # D=T, E=T -> P2=T
        pytest.param(
            ipv4, 
            "192.0.2.0/24/8", 
            True, False, 
            id="ipv4_strict_on_two_slashes"
        ),  # D=T, E=T -> P2=T
        pytest.param(
            ipv4, 
            "192.0.2.1", 
            False, 
            True, 
            id="ipv4_strict_off_no_slash"
        ),         # D=F, E=T -> P2=F
        pytest.param(
            ipv4, 
            "192.0.2.0/24", 
            True, 
            True, 
            id="ipv4_strict_on_one_slash"
        ),       # D=T, E=F -> P2=F
        pytest.param(
            ipv4, 
            "192.0.2.0/24", 
            False, 
            True, 
            id="ipv4_strict_off_one_slash"
        ),     # D=F, E=F -> P2=F
        pytest.param(
            ipv6, 
            "2001:db8::1", 
            True, 
            False, 
            id="ipv6_strict_on_no_slash"
        ),        # D=T, E=T -> P2=T
        pytest.param(
            ipv6, 
            "2001:db8::/32/64", 
            True, 
            False, 
            id="ipv6_strict_on_two_slashes"
        ),# D=T, E=T -> P2=T
        pytest.param(
            ipv6, 
            "2001:db8::1", 
            False, 
            True, 
            id="ipv6_strict_off_no_slash"
        ),       # D=F, E=T -> P2=F
        pytest.param(
            ipv6, 
            "2001:db8::/32", 
            True, 
            True, 
            id="ipv6_strict_on_one_slash"
        ),      # D=T, E=F -> P2=F
        pytest.param(
            ipv6, 
            "2001:db8::/32", 
            False, 
            True, 
            id="ipv6_strict_off_one_slash"
        ),    # D=F, E=F -> P2=F
    ],
)
def test_logic_coverage_strict_cidr_predicate(func, value, strict, is_valid):
    """CACC/CC/PC for the strict and value.count('/') != 1 condition in ipv4 and ipv6."""
    result = func(value, cidr=True, strict=strict)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "cidr", "private", "host_bit", "is_valid"),
    [
        # Predicate P3 / P4: IPv4Network/IPv4Address(...) and _check_private_ip(value, private)
        # Note: IPv4Network/IPv4Address either returns a truthy object or raises an
        # exception (caught and turned into False), short-circuiting the right-hand side.
        pytest.param(
            "10.0.0.0/8", 
            True, 
            True, 
            False, 
            True, 
            id="cidr_valid_and_private_true"
        ),
        pytest.param(
            "10.0.0.0/8", 
            True, 
            False, 
            False, 
            False, 
            id="cidr_valid_and_private_false"
        ),
        pytest.param(
            "10.0.0.1/8", 
            True, 
            True, 
            False, 
            False, 
            id="cidr_host_bits_rejected"
        ),
        pytest.param(
            "999.0.0.1/8", 
            True, 
            True, 
            True, 
            False, 
            id="cidr_invalid_octet_rejected"
        ),
        pytest.param(
            "10.0.0.1", 
            False, 
            True, 
            True, 
            True, 
            id="noncidr_valid_and_private_true"
        ),
        pytest.param(
            "10.0.0.1", 
            False, 
            False, 
            True, 
            False, 
            id="noncidr_valid_and_private_false"
        ),
        pytest.param(
            "10.0.0.0/8", 
            False, 
            True, 
            True, 
            False, 
            id="noncidr_prefix_rejected"
        ),
        pytest.param(
            "999.0.0.1", 
            False, 
            False, 
            True, 
            False, 
            id="noncidr_invalid_octet_rejected"
        ),
    ],
)
def test_logic_coverage_ipv4_return_predicates(value, cidr, private, host_bit, is_valid):
    """Exercise both sides of the short-circuiting return conjunctions in ipv4."""
    result = ipv4(value, cidr=cidr, private=private, host_bit=host_bit)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 4. Boundary, Branch, and Mutation-Killing Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "kwargs", "is_valid"),
    [
        # Octet value & leading zero boundaries
        pytest.param(
            "0.0.0.0", 
            {}, True, 
            id="all_zeros"
        ),
        pytest.param(
            "255.255.255.255", 
            {}, True, 
            id="all_255s"
        ),
        pytest.param(
            "256.0.0.1", 
            {}, False, 
            id="octet_256"
        ),
        pytest.param(
            "192.0.2.-1", 
            {}, False, 
            id="negative_octet"
        ),
        pytest.param(
            "01.02.03.04", 
            {}, False, 
            id="leading_zeros_all_octets"
        ),
        pytest.param(
            "192.168.01.1", 
            {}, False, 
            id="leading_zero_single_octet"
        ),
        # CIDR prefix & netmask boundaries
        pytest.param(
            "0.0.0.0/0", 
            {}, True, 
            id="prefix_0"
        ),
        pytest.param(
            "192.0.2.1/32", 
            {}, True, 
            id="prefix_32"
        ),
        pytest.param(
            "192.0.2.0/255.255.255.0", 
            {}, True, 
            id="dotted_netmask"
        ),
        pytest.param(
            "192.0.2.0/33", 
            {}, False, 
            id="prefix_33"
        ),
        pytest.param(
            "192.0.2.0/-1", 
            {}, False, 
            id="prefix_negative"
        ),
        pytest.param(
            "192.0.2.1/", 
            {}, False, 
            id="trailing_slash"
        ),
        pytest.param(
            "192.0.2.1/24/8", 
            {}, False, 
            id="multiple_slashes"
        ),
        # Private / local / loopback / broadcast regex boundaries
        pytest.param(
            "172.15.255.255", 
            {"private": False}, 
            True, 
            id="172_15_is_public"
        ),
        pytest.param(
            "172.16.0.0", 
            {"private": True}, 
            True, 
            id="172_16_lower_bound"
        ),
        pytest.param(
            "172.20.0.1", 
            {"private": True}, 
            True, 
            id="172_20_mid_range"
        ),
        pytest.param(
            "172.31.255.255", 
            {"private": True}, 
            True, 
            id="172_31_upper_bound"
        ),
        pytest.param(
            "172.32.0.0", 
            {"private": False}, 
            True, 
            id="172_32_is_public"
        ),
        pytest.param(
            "172.160.0.1", 
            {"private": False}, 
            True, 
            id="172_160_dot_required"
        ),
        pytest.param(
            "223.255.255.255", 
            {"private": False}, 
            True, 
            id="223_is_public"
        ),
        pytest.param(
            "224.0.0.0", 
            {"private": True}, 
            True, 
            id="224_lower_bound"
        ),
        pytest.param(
            "235.0.0.1", 
            {"private": True}, 
            True, 
            id="235_mid_range"
        ),
        pytest.param(
            "245.0.0.1", 
            {"private": True}, 
            True, 
            id="245_upper_mid_range"
        ),
        pytest.param(
            "255.255.255.255", 
            {"private": True}, 
            True, 
            id="255_upper_bound"
        ),
        pytest.param(
            "100.64.0.1", 
            {"private": False}, 
            True, 
            id="100_not_10_dot"
        ),
        pytest.param(
            "192.167.1.1", 
            {"private": False}, 
            True, 
            id="192_167_is_public"
        ),
        pytest.param(
            "169.253.1.1", 
            {"private": False}, 
            True, 
            id="169_253_is_public"
        ),
        pytest.param(
            "0.0.0.0", 
            {"private": False}, 
            False, 
            id="0_0_0_0_rejected_as_public"
        ),
        pytest.param(
            "0.0.0.0/8", 
            {"private": True}, 
            True, 
            id="0_0_0_0_cidr_private"
        ),
        # Malformed strings & whitespace
        pytest.param(
            " 192.0.2.1", 
            {}, 
            False, 
            id="leading_space"
        ),
        pytest.param(
            "192.0.2.1 ", 
            {}, 
            False, 
            id="trailing_space"
        ),
        pytest.param(
            "192.0.2.a", 
            {}, 
            False, 
            id="non_digit_octet"
        ),
        pytest.param(
            "192..0.1", 
            {}, 
            False, 
            id="empty_octet"
        ),
    ],
)
def test_ipv4_boundaries_and_private_ranges(value, kwargs, is_valid):
    """Test IPv4 octet, leading-zero, CIDR netmask, and _check_private_ip regex boundaries."""
    result = ipv4(value, **kwargs)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "kwargs", "is_valid"),
    [
        # Valid IPv6 representations
        pytest.param(
            "2001:0db8:85a3:0000:0000:8a2e:0370:7334", 
            {}, 
            True, 
            id="full_8_hextets"
        ),
        pytest.param(
            "2001:DB8::1", 
            {}, 
            True, 
            id="uppercase_hex"
        ),
        pytest.param(
            "::", 
            {}, 
            True, 
            id="unspecified_addr"
        ),
        pytest.param(
            "::/0", 
            {}, 
            True, 
            id="prefix_0"
        ),
        pytest.param(
            "::1/128", 
            {}, 
            True, 
            id="prefix_128"
        ),
        pytest.param(
            "::ffff:192.0.2.128", 
            {}, 
            True, 
            id="ipv4_mapped"
        ),
        # Invalid IPv6 representations and boundaries
        pytest.param(
            "::ffff:192.0.2.1/120", 
            {"host_bit": False}, 
            False, 
            id="ipv4_mapped_host_bits"
        ),
        pytest.param(
            "::ffff:256.0.2.128", 
            {}, 
            False, 
            id="ipv4_mapped_bad_octet"
        ),
        pytest.param(
            "::1/129", 
            {}, 
            False, 
            id="prefix_129"
        ),
        pytest.param(
            "::1/-1", 
            {}, 
            False, 
            id="prefix_negative"
        ),
        pytest.param(
            "2001::db8::1", 
            {}, 
            False, 
            id="multiple_double_colons"
        ),
        pytest.param(
            "2001:0db80::1", 
            {}, 
            False, 
            id="hextet_over_4_digits"
        ),
        pytest.param(
            "abc.0.0.1", 
            {}, 
            False, 
            id="ipv4_style_non_hex"
        ),
        pytest.param(
            " ::1", 
            {}, 
            False, 
            id="leading_space"
        ),
        pytest.param(
            "::1/", 
            {}, 
            False, 
            id="trailing_slash"
        ),
        pytest.param(
            "::1/64/32", 
            {}, 
            False, 
            id="multiple_slashes"
        ),
    ],
)
def test_ipv6_boundaries_and_structure(value, kwargs, is_valid):
    """Test IPv6 hextet counts, prefix bounds, IPv4-mapped forms, and syntax errors."""
    result = ipv6(value, **kwargs)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)

@pytest.mark.parametrize(
    ("func", "value"),
    [
        pytest.param(
            ipv4, 
            "192.168.0.1/24", 
            id="ipv4_default_host_bit_allows_host_bits"
        ),
        pytest.param(
            ipv6, 
            "2001:db8::1/32", 
            id="ipv6_default_host_bit_allows_host_bits"
        ),
    ],
)
def test_ip_default_host_bit_allows_host_bits(func, value):
    """Verify that host bits are accepted when host_bit is not given."""
    assert func(value) is True