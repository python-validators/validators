"""Cron."""

# local
from .utils import validator

_MONTH_NAMES = {
    name: index
    for index, name in enumerate(
        ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"),
        start=1,
    )
}
_WEEKDAY_NAMES = {
    name: index for index, name in enumerate(("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"))
}


def _cron_value(token: str, names: dict[str, int] | None) -> int | None:
    """Return the numeric value of a cron token, resolving month/weekday names."""
    if token.isdecimal():
        return int(token)
    if names:
        return names.get(token.upper())
    return None


def _validate_cron_item(item: str, min_val: int, max_val: int, names: dict[str, int] | None = None):
    # An item may carry a step, e.g. "*/5", "1-30/2" or "5/10".
    if "/" in item:
        base, _, step = item.partition("/")
        if not step.isdecimal() or int(step) < 1:
            return False
    else:
        base = item

    if base == "*":
        return True

    if "-" in base:
        parts = base.split("-")
        if len(parts) != 2:
            return False
        start, end = _cron_value(parts[0], names), _cron_value(parts[1], names)
        if start is None or end is None:
            return False
        return min_val <= start <= max_val and min_val <= end <= max_val and start <= end

    value = _cron_value(base, names)
    return value is not None and min_val <= value <= max_val


def _validate_cron_component(
    component: str, min_val: int, max_val: int, names: dict[str, int] | None = None
):
    # A field is a comma-separated list of items, each optionally stepped.
    return all(_validate_cron_item(item, min_val, max_val, names) for item in component.split(","))


@validator
def cron(value: str, /):
    """Return whether or not given value is a valid cron string.

    Examples:
        >>> cron('*/5 * * * *')
        True
        >>> cron('0 9 * * MON-FRI')
        True
        >>> cron('30-20 * * * *')
        ValidationError(func=cron, args={'value': '30-20 * * * *'})

    Args:
        value:
            Cron string to validate.

    Returns:
        (Literal[True]): If `value` is a valid cron string.
        (ValidationError): If `value` is an invalid cron string.
    """
    if not value:
        return False

    try:
        minutes, hours, days, months, weekdays = value.strip().split()
    except ValueError as err:
        raise ValueError("Badly formatted cron string") from err

    if not _validate_cron_component(minutes, 0, 59):
        return False
    if not _validate_cron_component(hours, 0, 23):
        return False
    if not _validate_cron_component(days, 1, 31):
        return False
    if not _validate_cron_component(months, 1, 12, _MONTH_NAMES):
        return False
    if not _validate_cron_component(weekdays, 0, 7, _WEEKDAY_NAMES):
        return False

    return True
