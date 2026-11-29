"""Tests for validators.url using ISP, Logic Coverage, and boundary/branch checks."""

import pytest

from validators.url import url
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
            "https://example.com", 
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
            b"https://example.com", 
            False, 
            id="bytes_url"
        ),
        pytest.param(
            b"", 
            False, 
            id="bytes_empty"
        ),
    ],
)
def test_url_argument_types(value, is_valid):
    """Cover argument types from Table 2; non-str types return ValidationError."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


# ---------------------------------------------------------------------------
# 2. ISP: Pairwise Coverage (PWC) & Option Flags (Table 2 - url)
# ---------------------------------------------------------------------------
# ACoC across (Scheme [3] x Host form [5] x Whitespace/control [2]) alone yields
# 30 combinations (> 20), before adding option flags. These 15 tests cover every
# pair across all three Table 2 url characteristics:
#
#   ID    | Scheme  | Host form          | Whitespace / control
#   ------+---------+--------------------+---------------------
#   pwc1  | Valid   | Hostname           | Absent
#   pwc2  | Valid   | IPv4               | Absent
#   pwc3  | Valid   | IPv6               | Present
#   pwc4  | Valid   | Empty or localhost | Absent
#   pwc5  | Valid   | Missing            | Present
#   pwc6  | Invalid | Hostname           | Present
#   pwc7  | Invalid | IPv4               | Present
#   pwc8  | Invalid | IPv6               | Absent
#   pwc9  | Invalid | Empty or localhost | Present
#   pwc10 | Invalid | Missing            | Absent
#   pwc11 | file    | Hostname           | Present
#   pwc12 | file    | IPv4               | Present
#   pwc13 | file    | IPv6               | Absent
#   pwc14 | file    | Empty or localhost | Absent
#   pwc15 | file    | Missing            | Absent


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        pytest.param(
            "https://example.com/path", 
            True, 
            id="pwc1_valid_scheme_hostname"
        ),
        pytest.param(
            "http://192.0.2.1/path", 
            True, 
            id="pwc2_valid_scheme_ipv4"
        ),
        pytest.param(
            "http://[::1]/path name", 
            False, 
            id="pwc3_valid_scheme_ipv6_space"
        ),
        pytest.param(
            "http://localhost/path", 
            False, 
            id="pwc4_valid_scheme_localhost"
        ),
        pytest.param(
            "http:///path\t", 
            False, 
            id="pwc5_valid_scheme_missing_tab"
        ),
        pytest.param(
            "ftp_bad://example.com/a b", 
            False, 
            id="pwc6_invalid_scheme_host_space"
        ),
        pytest.param(
            "javascript://127.0.0.1/\n", 
            False, 
            id="pwc7_invalid_scheme_ipv4_newline"
        ),
        pytest.param(
            "gopher://[2001:db8::1]/path", 
            False, 
            id="pwc8_invalid_scheme_ipv6"
        ),
        pytest.param(
            "custom://localhost/a b", 
            False, 
            id="pwc9_invalid_scheme_localhost_space"
        ),
        pytest.param(
            "example.com/path", 
            False, 
            id="pwc10_missing_scheme_and_host"
        ),
        pytest.param(
            "file://example.com/my file", 
            False, 
            id="pwc11_file_hostname_space"
        ),
        pytest.param(
            "file://127.0.0.1/\x00", 
            False, 
            id="pwc12_file_ipv4_nul"
        ),
        pytest.param(
            "file://[::1]/etc/hosts", 
            True, 
            id="pwc13_file_ipv6"
        ),
        pytest.param(
            "file:///etc/hosts", 
            True, 
            id="pwc14_file_empty_host"
        ),
        pytest.param(
            "file://:8080/etc/hosts", 
            False, 
            id="pwc15_file_missing_host"
        ),
    ],
)
def test_url_isp_pairwise(value, is_valid):
    """Verify Pairwise Coverage (PWC) across all Table 2 url characteristics."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "kwargs", "is_valid"),
    [
        pytest.param(
            "http://[::1]", 
            {"skip_ipv6_addr": False}, 
            True, 
            id="skip_ipv6_off"
        ),
        pytest.param(
            "http://[::1]", 
            {"skip_ipv6_addr": True}, 
            False, 
            id="skip_ipv6_on"
        ),
        pytest.param(
            "http://127.0.0.1", 
            {"skip_ipv4_addr": False}, 
            True, 
            id="skip_ipv4_off"
        ),
        pytest.param(
            "http://127.0.0.1", 
            {"skip_ipv4_addr": True}, 
            False, 
            id="skip_ipv4_on"
        ),
        pytest.param(
            "http://example.com:8080", 
            {"may_have_port": True}, 
            True, 
            id="may_have_port_on_host"
        ),
        pytest.param(
            "http://example.com:8080", 
            {"may_have_port": False}, 
            False, 
            id="may_have_port_off_host"
        ),
        pytest.param(
            "http://[::1]:8080", 
            {"may_have_port": True}, 
            True, 
            id="may_have_port_on_ipv6"
        ),
        pytest.param(
            "http://[::1]:8080", 
            {"may_have_port": False}, 
            False, 
            id="may_have_port_off_ipv6"
        ),
        pytest.param(
            "http://localhost", 
            {"simple_host": True}, 
            True, 
            id="simple_host_on"
        ),
        pytest.param(
            "http://localhost", 
            {"simple_host": False}, 
            False, 
            id="simple_host_off"
        ),
        pytest.param(
            "https://example.com?a=1&", 
            {"strict_query": False}, 
            True, 
            id="strict_query_off_trailing_amp"
        ),
        pytest.param(
            "https://example.com?a=1&", 
            {"strict_query": True}, 
            False, 
            id="strict_query_on_trailing_amp"
        ),
        pytest.param(
            "https://example.com", 
            {"consider_tld": True}, 
            True, 
            id="consider_tld_on_valid"
        ),
        pytest.param(
            "https://example.notatld", 
            {"consider_tld": True}, 
            False, 
            id="consider_tld_on_unknown"
        ),
        pytest.param(
            "https://example.notatld", 
            {"consider_tld": False}, 
            True, 
            id="consider_tld_off_unknown"
        ),
        pytest.param(
            "http://10.0.0.1", 
            {"private": True}, 
            True, 
            id="private_true_accepts_private"
        ),
        pytest.param(
            "http://10.0.0.1", 
            {"private": False}, 
            False, 
            id="private_false_rejects_private"
        ),
        pytest.param(
            "http://8.8.8.8", 
            {"private": False}, 
            True, 
            id="private_false_accepts_public"
        ),
        pytest.param(
            "http://8.8.8.8", 
            {"private": True}, 
            False, 
            id="private_true_rejects_public"
        ),
        pytest.param(
            "https://example.com.", 
            {"rfc_1034": True}, 
            True, 
            id="rfc1034_on_trailing_dot"
        ),
        pytest.param(
            "https://example.com.", 
            {"rfc_1034": False}, 
            False, 
            id="rfc1034_off_trailing_dot"
        ),
        pytest.param(
            "https://_http._tcp.example.com", 
            {"rfc_2782": True}, 
            True, 
            id="rfc2782_on_underscore"
        ),
        pytest.param(
            "https://_http._tcp.example.com", 
            {"rfc_2782": False}, 
            False, 
            id="rfc2782_off_underscore"
        ),
        pytest.param(
            "custom://example.com",
            {"validate_scheme": lambda s: s == "custom"},
            True,
            id="custom_scheme_accepted",
        ),
        pytest.param(
            "https://example.com",
            {"validate_scheme": lambda s: s == "custom"},
            False,
            id="custom_scheme_rejects_https",
        ),
    ],
)
def test_url_isp_option_flags(value, kwargs, is_valid):
    """Ensure each keyword option flag toggles matching valid and invalid URLs."""
    result = url(value, **kwargs)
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
        # Predicate P1: A or B
        #   A: not value
        #   B: re.search(r"[\s\x00-\x1f\x7f]", value)
        #
        # Note: (A=T, B=T) is infeasible since an empty string has no characters.
        pytest.param(
            "", 
            False, 
            id="empty_string"
        ),    # A=T -> P1=T
        pytest.param(
            "https://example.com/a b", 
            False, 
            id="space_in_url"
        ),   # A=F, B=T -> P1=T
        pytest.param(
            "https://example.com/\t", 
            False, 
            id="tab_in_url"
        ),   # A=F, B=T -> P1=T
        pytest.param(
            "https://example.com/\n", 
            False, 
            id="newline_in_url"
        ),   # A=F, B=T -> P1=T
        pytest.param(
            "https://example.com/\x00", 
            False, 
            id="nul_char_in_url"
        ),  # A=F, B=T -> P1=T
        pytest.param(
            "https://example.com/\x1f", 
            False, 
            id="unit_sep_in_url"
        ),# A=F, B=T -> P1=T
        pytest.param(
            "https://example.com/\x7f", 
            False, 
            id="del_char_in_url"
        ),# A=F, B=T -> P1=T
        pytest.param(
            "https://example.com", 
            True, 
            id="no_whitespace_valid"
        ),  # A=F, B=F -> P1=F
    ],
)
def test_logic_coverage_whitespace_and_control_predicate(value, is_valid):
    """CACC/CC/PC for the emptiness and whitespace/control-character guard."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        # Predicate P2 (is_local_file): C and D
        #   C: scheme == "file"
        #   D: netloc in ("", "localhost")
        pytest.param(
            "file:///etc/hosts", 
            True, 
            id="file_empty_netloc"
        ), # C=T, D=T -> P2=T
        pytest.param(
            "file://localhost/etc/hosts", 
            True, 
            id="file_localhost_netloc"
        ), # C=T, D=T -> P2=T
        pytest.param(
            "file://example.com/etc/hosts", 
            True, 
            id="file_domain_netloc"
        ), # C=T, D=F -> P2=F (netloc valid)
        pytest.param(
            "file://:8080/etc/hosts", 
            False, 
            id="file_missing_host_port"
        ), # C=T, D=F -> P2=F (netloc fails)
        pytest.param(
            "http://localhost/path", 
            False, 
            id="http_localhost_without_simple"
        ), # C=F, D=T -> P2=F
        pytest.param(
            "http:///path", 
            False, 
            id="http_empty_netloc"
        ), # C=F, D=T -> P2=F
        pytest.param(
            "http://example.com/path", 
            True, 
            id="http_domain_netloc"
        ), # C=F, D=F -> P2=F
    ],
)
def test_logic_coverage_is_local_file_predicate(value, is_valid):
    """CACC/CC/PC for is_local_file = (scheme == 'file' and netloc in ('', 'localhost'))."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        # Predicate P3: S and (L or N) and O
        #   S: validate_scheme(scheme)
        #   L: is_local_file
        #   N: _validate_netloc(...)
        #   O: _validate_optionals(...)
        pytest.param(
            "https://example.com/path?a=1#frag", 
            True, 
            id="all_parts_valid"
        ), # S=T, L=F, N=T, O=T -> T
        pytest.param(
            "unknown://example.com/path?a=1#frag", 
            False, 
            id="invalid_scheme_fails"
        ), # S=F -> F
        pytest.param(
            "file:///path?a=1#frag", 
            True, 
            id="file_bypasses_netloc"
        ), # S=T, L=T, N=F, O=T -> T
        pytest.param(
            "http:///path?a=1#frag", 
            False, 
            id="http_empty_netloc_fails"
        ),        # S=T, L=F, N=F, O=T -> F
        pytest.param(
            "https://example.com/path?flag", 
            False, 
            id="invalid_query_fails"
        ),       # S=T, L=F, N=T, O=F -> F
    ],
)
def test_logic_coverage_main_return_predicate(value, is_valid):
    """CACC/CC/PC for the top-level scheme, authority/file, and optionals predicate."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "skip_ipv6_addr", "is_valid"),
    [
        # Predicate P4 (_confirm_ipv6_skip): X or Y or Z
        #   X: skip_ipv6_addr
        #   Y: value.count(":") < 2
        #   Z: not value.startswith("[")
        pytest.param(
            "http://[::1]", 
            False, 
            True, 
            id="ipv6_enabled_valid"
        ),  # X=F, Y=F, Z=F -> P4=F
        pytest.param(
            "http://[::1]", 
            True, 
            False, 
            id="ipv6_skipped_fails"
        ),  # X=T, Y=F, Z=F -> P4=T
        pytest.param(
            "http://[127.0.0.1]", 
            False, 
            False, 
            id="non_ipv6_in_brackets_fails"
        ),  # X=F, Y=T, Z=F -> P4=T
        pytest.param(
            "http://::1", 
            False, 
            False, 
            id="unbracketed_ipv6_fails"
        ),  # X=F, Y=F, Z=T -> P4=T
    ],
)
def test_logic_coverage_confirm_ipv6_skip_predicate(value, skip_ipv6_addr, is_valid):
    """CACC/CC/PC for _confirm_ipv6_skip(value, skip_ipv6_addr)."""
    result = url(value, skip_ipv6_addr=skip_ipv6_addr)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "strict_query", "is_valid"),
    [
        # Predicate P5 (_validate_optionals):
        #   query and parse_qs(..., separator="&") and parse_qs(..., separator=";")
        pytest.param(
            "https://example.com?a=1&b=2;c=3", 
            True, 
            True, 
            id="amp_and_semicolon_valid"
        ),
        pytest.param(
            "https://example.com?a=1&", 
            True, 
            False, 
            id="trailing_amp_fails"
        ),
        pytest.param(
            "https://example.com?a=1;", 
            True, 
            False, 
            id="trailing_semicolon_fails"
        ),
        pytest.param(
            "https://example.com?flag", 
            True, 
            False, 
            id="no_equals_fails_strict"
        ),
        pytest.param(
            "https://example.com?flag", 
            False, 
            True, 
            id="no_equals_passes_non_strict"
        ),
        pytest.param(
            "https://example.com?=\0", 
            True, 
            False, 
            id="empty_key_equals_fails_strict"
        ),
    ],
)
def test_logic_coverage_query_separator_predicate(value, strict_query, is_valid):
    """Verify both '&' and ';' strict query parsing checks in _validate_optionals."""
    result = url(value, strict_query=strict_query)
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
        pytest.param(
            "file:///path", 
            True, 
            id="scheme_file"
        ),
        pytest.param(
            "ftp://example.com", 
            True, 
            id="scheme_ftp"
        ),
        pytest.param(
            "ftps://example.com", 
            True, 
            id="scheme_ftps"
        ),
        pytest.param(
            "git://example.com", 
            True, 
            id="scheme_git"
        ),
        pytest.param(
            "http://example.com", 
            True, 
            id="scheme_http"
        ),
        pytest.param(
            "https://example.com", 
            True, 
            id="scheme_https"
        ),
        pytest.param(
            "irc://example.com", 
            True, 
            id="scheme_irc"
        ),
        pytest.param(
            "rtmp://example.com", 
            True, 
            id="scheme_rtmp"
        ),
        pytest.param(
            "rtmps://example.com", 
            True, 
            id="scheme_rtmps"
        ),
        pytest.param(
            "rtsp://example.com", 
            True, 
            id="scheme_rtsp"
        ),
        pytest.param(
            "sftp://example.com", 
            True, 
            id="scheme_sftp"
        ),
        pytest.param(
            "ssh://example.com", 
            True, 
            id="scheme_ssh"
        ),
        pytest.param(
            "telnet://example.com", 
            True, 
            id="scheme_telnet"
        ),
        pytest.param(
            "HTTPS://example.com", 
            True, 
            id="scheme_uppercase_https"
        ),
        pytest.param(
            "mailto:user@example.com", 
            False, 
            id="scheme_mailto_invalid"
        ),
        pytest.param(
            "javascript:alert(1)", 
            False, 
            id="scheme_javascript_invalid"
        ),
    ],
)
def test_url_schemes(value, is_valid):
    """Cover every allowed scheme in _validate_scheme plus unsupported schemes."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)


@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        # Auth segment & netloc '@' handling
        pytest.param(
            "http://@example.com", 
            True, 
            id="empty_auth"
        ),
        pytest.param(
            "http://admin@example.com", 
            True, 
            id="username_only"
        ),
        pytest.param(
            "http://admin:hunter1@example.com", 
            True, 
            id="username_and_password"
        ),
        pytest.param(
            "http://\u0100admin:pass@example.com", 
            True, 
            id="extended_latin_username"
        ),
        pytest.param(
            "http://user:pass:extra@example.com", 
            True, 
            id="multi_colon_auth"
        ),
        pytest.param(
            "http://user%20name:a:b@example.com", 
            False, 
            id="multi_colon_decoded_space_fails"
        ),
        pytest.param(
            'http://"bad"@example.com', 
            False, 
            id="quoted_username_rejected"
        ),
        pytest.param(
            "http://user@extra@example.com", 
            False, 
            id="double_at_netloc_rejected"
        ),
        pytest.param(
            "http://user:pa/ss@example.com", 
            False, 
            id="password_slash_rejected"
        ),
        pytest.param(
            "http://user:pa?ss@example.com", 
            False, 
            id="password_question_rejected"
        ),
        pytest.param(
            "http://user:pa#ss@example.com", 
            False, 
            id="password_hash_rejected"
        ),
        pytest.param(
            "http://user:pass@[::1]:8080", 
            True, 
            id="ipv6_with_auth_and_port"
        ),
        pytest.param(
            "http://user:pass@[::1]", 
            True, 
            id="ipv6_with_auth_no_port"
        ),
        # urlsplit ValueError & port boundaries
        pytest.param(
            "http://[::1", 
            False, 
            id="unclosed_ipv6_bracket"
        ),
        pytest.param(
            "http://example.com]", 
            False, 
            id="unmatched_closing_bracket"
        ),
        pytest.param(
            "http://example.com:65536", 
            False, 
            id="port_out_of_range"
        ),
        pytest.param(
            "http://example.com:abc", 
            False, 
            id="non_numeric_port"
        ),
        # Path & fragment regex branches
        pytest.param(
            "https://example.com/a/b-c_d.e~f!$&'()*+,;=:@%20", 
            True, 
            id="path_allowed_symbols"
        ),
        pytest.param(
            "https://example.com/\U0001f600", 
            True, 
            id="path_emoji"
        ),
        pytest.param(
            "https://example.com/\U0001f300", 
            True, 
            id="path_pictograph"
        ),
        pytest.param(
            "https://example.com/caf\u00e9", 
            True, 
            id="path_unicode_latin"
        ),
        pytest.param(
            'http://example.com/">user@example.com', 
            False, 
            id="path_docstring_xss_invalid"
        ),
        pytest.param(
            "https://example.com/<script>", 
            False, 
            id="path_angle_brackets_invalid"
        ),
        pytest.param(
            "https://example.com/a\\b", 
            False, 
            id="path_backslash_invalid"
        ),
        pytest.param(
            "https://example.com/a^b", 
            False, 
            id="path_caret_invalid"
        ),
        pytest.param(
            "https://example.com#/a?b=c:d@e!$&'()*+,;=%20#inner", 
            True, 
            id="fragment_valid_with_hash"
        ),
        pytest.param(
            "https://example.com#", 
            True, 
            id="fragment_empty"
        ),
        pytest.param(
            "https://example.com#bad<tag>", 
            False, 
            id="fragment_angle_brackets_invalid"
        ),
        pytest.param(
            'https://example.com#"quote"', 
            False, 
            id="fragment_quote_invalid"
        ),
    ],
)
def test_url_auth_netloc_path_and_fragment_edges(value, is_valid):
    """Test auth segments, urlsplit ValueError handling, port bounds, paths, and fragments."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)

@pytest.mark.parametrize(
    ("value", "is_valid"),
    [
        pytest.param(
            "http://example.notarealtld", 
            True, 
            id="consider_tld_off_by_default"
        ),
        pytest.param(
            "http://example.com./", 
            False, 
            id="rfc_1034_off_by_default"
        ),
        pytest.param(
            "http://_sip._tcp.example.com", 
            False, 
            id="rfc_2782_off_by_default"
        ),
    ],
)
def test_url_option_flags_off_by_default(value, is_valid):
    """Verify that consider_tld, rfc_1034, and rfc_2782 are off when not given."""
    result = url(value)
    if is_valid:
        assert result is True
    else:
        _assert_invalid(result)