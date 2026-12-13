"""URI."""

# Read: https://stackoverflow.com/questions/176264
# https://www.rfc-editor.org/rfc/rfc3986#section-3

# standard
import base64
import binascii
import re
from urllib.parse import urlsplit

# local
from .email import email
from .hostname import hostname
from .url import url
from .utils import validator

# Characters allowed unescaped in a URI component (RFC 3986 unreserved,
# sub-delims and the gen-delims used as separators), plus percent-encoding.
_URI_CHARS = r"A-Za-z0-9\-._~!$&'()*+,;=:@/?#\[\]%"
_INVALID_PERCENT = re.compile(r"%(?![0-9A-Fa-f]{2})")


def _valid_uri_chars(value: str, extra: str = ""):
    """Return whether value uses only URI characters and valid escapes."""
    if _INVALID_PERCENT.search(value):
        return False
    return bool(re.fullmatch(rf"[{_URI_CHARS}{extra}]*", value))


def _file_url(value: str):
    """Validate a file URL: file:/// followed by a non-empty path."""
    if not value.startswith("file:///"):
        return False
    path = value[len("file://") :]
    if path == "/" or "?" in path or "#" in path:
        return False
    return _valid_uri_chars(path)


def _ipfs_url(value: str):
    """Validate an IPFS URL: ipfs:// followed by a CID and optional path."""
    if not value.startswith("ipfs://"):
        return False
    authority, _, path = value[len("ipfs://") :].partition("/")
    # CIDv0 is base58btc (Qm...), CIDv1 is commonly base32 (bafy...).
    is_cid = bool(
        re.fullmatch(r"Qm[1-9A-HJ-NP-Za-km-z]{44}", authority)
        or re.fullmatch(r"b[a-z2-7]{20,}", authority)
    )
    if not is_cid:
        return False
    return _valid_uri_chars(path)


def _magnet_url(value: str):
    """Validate a magnet URI: query parameters including an xt URN."""
    if not value.startswith("magnet:?"):
        return False
    params = value[len("magnet:?") :].split("&")
    has_xt = False
    for param in params:
        key, sep, param_value = param.partition("=")
        if not sep or not re.fullmatch(r"[A-Za-z][A-Za-z0-9.]*", key):
            return False
        if not param_value or not _valid_uri_chars(param_value):
            return False
        if key == "xt":
            if not _urn_url(param_value):
                return False
            has_xt = True
    return has_xt


def _tel_url(value: str):
    """Validate a tel URI per RFC 3966 (global or local number)."""
    if not value.startswith("tel:"):
        return False
    number, *params = value[len("tel:") :].split(";")
    is_global = number.startswith("+")
    digits = number[1:] if is_global else number
    if not re.fullmatch(r"[0-9().\-]*[0-9][0-9().\-]*", digits):
        return False
    digit_count = sum(char.isdigit() for char in digits)
    if digit_count < 3 or (is_global and digit_count > 15):
        return False
    for param in params:
        key, sep, param_value = param.partition("=")
        if not sep or not re.fullmatch(r"[A-Za-z][A-Za-z0-9\-]*", key):
            return False
        if not param_value or not _valid_uri_chars(param_value):
            return False
    return True


def _data_url(value: str):
    """Validate a data URL per RFC 2397."""
    if not value.startswith("data:"):
        return False
    header, sep, data = value[len("data:") :].partition(",")
    if not sep:
        return False
    parts = header.split(";")
    mediatype, params = parts[0], parts[1:]
    if mediatype and not re.fullmatch(r"[A-Za-z0-9!#$&^_.+\-]+/[A-Za-z0-9!#$&^_.+\-]+", mediatype):
        return False
    is_base64 = False
    for index, param in enumerate(params):
        if param == "base64" and index == len(params) - 1:
            is_base64 = True
        elif not re.fullmatch(r"[A-Za-z0-9!#$&^_.+\-]+=[A-Za-z0-9!#$&^_.+\-]+", param):
            return False
    if is_base64:
        if not data:
            return False
        try:
            base64.b64decode(data, validate=True)
        except (binascii.Error, ValueError):
            return False
        return True
    return _valid_uri_chars(data)


def _urn_url(value: str):
    """Validate a URN per RFC 8141: urn:<NID>:<NSS>."""
    match = re.fullmatch(r"urn:([A-Za-z0-9][A-Za-z0-9\-]{0,31}):(.+)", value)
    if not match:
        return False
    nid, nss = match.groups()
    if nid.lower().startswith("urn-"):
        return False
    return _valid_uri_chars(nss)


def _urc_url(value: str):
    """Validate a urc URI: non-empty remainder with URI characters."""
    if not value.startswith("urc:"):
        return False
    remainder = value[len("urc:") :]
    return bool(remainder) and _valid_uri_chars(remainder)


def _telnet_url(value: str):
    """Validate a telnet URL per RFC 4248.

    Ref: https://www.rfc-editor.org/rfc/rfc4248

    Examples:
    >>> _telnet_url('telnet://example.com')
    True
    >>> _telnet_url('telnet://example.com:23')
    True
    >>> _telnet_url('telnet://example.com:23/')
    True

    Args:
        value:
            Telnet URL to validate.

    Returns:
        (Literal[True]): If `value` is a Telnet URI.
        (ValidationError): If `value` is an invalid URI.
    """
    # urlsplit silently strips tabs and newlines, so reject them up front
    if any(char.isspace() or not char.isprintable() for char in value):
        return False

    try:
        scheme, netloc, path, query, fragment = urlsplit(value)
    except ValueError:
        return False

    if scheme != "telnet":
        return False
    if not netloc:
        return False
    if query or fragment:
        return False
    if path and path != "/":
        return False

    # handling any additional checks user/pass
    if "@" in netloc:
        netloc = netloc.rsplit("@", 1)[1]
    return hostname(netloc, may_have_port=True)


@validator
def uri(value: str, /):
    """Return whether or not given value is a valid URI.

    Examples:
        >>> uri('mailto:example@domain.com')
        True
        >>> uri('file:path.txt')
        ValidationError(func=uri, args={'value': 'file:path.txt'})

    Args:
        value:
            URI to validate.

    Returns:
        (Literal[True]): If `value` is a valid URI.
        (ValidationError): If `value` is an invalid URI.
    """
    if not value or re.search(r"[\x00-\x20\x7f]", value):
        return False

    # TODO: work on various validations

    # url
    if any(
        # fmt: off
        value.startswith(item)
        for item in {
            "ftp",
            "ftps",
            "git",
            "http",
            "https",
            "irc",
            "rtmp",
            "rtmps",
            "rtsp",
            "sftp",
            "ssh",
        }
        # fmt: on
    ):
        return url(value)

    # email
    if value.startswith("mailto:"):
        return email(value[len("mailto:") :])

    # file
    if value.startswith("file:"):
        return _file_url(value)

    # ipfs
    if value.startswith("ipfs:"):
        return _ipfs_url(value)

    # magnet
    if value.startswith("magnet:"):
        return _magnet_url(value)

    # telephone
    if value.startswith("tel:"):
        return _tel_url(value)

    # data
    if value.startswith("data:"):
        return _data_url(value)

    # urn
    if value.startswith("urn:"):
        return _urn_url(value)

    # urc
    if value.startswith("urc:"):
        return _urc_url(value)

    # telnet
    if value.startswith("telnet:"):
        return _telnet_url(value)

    return False
