"""Test Cron."""

# external
import pytest

# local
from validators import ValidationError, cron


@pytest.mark.parametrize(
    "value",
    [
        "* * * * *",
        "*/5 * * * *",
        "0 0 * * *",
        "30 3 * * 1-5",
        "15 5 * * 1,3,5",
        "0 12 1 */2 *",
        "0 */3 * * *",
        "0 0 1 1 *",
        "0 12 * 1-6 1-5",
        "0 3-6 * * *",
        "*/15 0,6,12,18 * * *",
        "0 12 * * 0",
        "0 12 * * 7",
        "0 0 * * 0-7",
        "0 0 * * 0,7",
        "*/61 * * * *",
        "5-10/2 * * * *",
        "1-30/2 * * * *",
        "15,45 6-18/3 * * *",
        "0 9 * * MON-FRI",
        "0 0 1 JAN *",
        "0 0 * jan,jun *",
        "30 8 * * mon,wed,fri",
        "0 0 * JAN-JUN/2 *",
        "0 0 * * SUN",
        "0 0 * * SAT",
    ],
)
def test_returns_true_on_valid_cron(value: str):
    """Test returns true on valid cron string."""
    assert cron(value)


@pytest.mark.parametrize(
    "value",
    [
        "* * * * * *",
        "* * * *",
        "*/5 25 * * *",
        "*/5 * *-1 * *",
        "32-30 * * * *",
        "0 12 32 * *",
        "0 12 * * 8",
        "0 */0 * * *",
        "30-20 * * * *",
        "10-* * * * *",
        "*/15 0,6,12,24 * * *",
        "& * * & * *",
        "* - * * - *",
        "0 9 * * FUNDAY",
        "0 0 * FOO *",
        "0 9 * * FRI-MON",
        "0 0 * DEC-JAN *",
        "MON * * * *",
        "0 0 * * JAN",
    ],
)
def test_returns_failed_validation_on_invalid_cron(value: str):
    """Test returns failed validation on invalid cron string."""
    assert isinstance(cron(value), ValidationError)
