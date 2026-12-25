import datetime as dt
import re

import pytest

from windowtime.clock import delay_until_next_second, format_time


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (dt.datetime(2024, 1, 2, 3, 4, 5), "03:04:05"),
        (dt.datetime(2024, 1, 1, 0, 0, 0), "00:00:00"),
        (dt.datetime(2024, 12, 31, 23, 59, 59), "23:59:59"),
    ],
)
def test_format_time_pads_values(moment: dt.datetime, expected: str) -> None:
    assert format_time(moment) == expected


def test_format_time_without_argument_uses_current_time() -> None:
    assert re.fullmatch(r"\d{2}:\d{2}:\d{2}", format_time())


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (dt.datetime(2024, 1, 2, 0, 0, 0), "12:00:00 AM"),
        (dt.datetime(2024, 1, 2, 12, 0, 0), "12:00:00 PM"),
        (dt.datetime(2024, 1, 2, 13, 4, 5), "01:04:05 PM"),
        (dt.datetime(2024, 1, 2, 23, 59, 59), "11:59:59 PM"),
    ],
)
def test_format_time_12h(moment: dt.datetime, expected: str) -> None:
    assert format_time(moment, use_24h=False) == expected


def test_format_time_12h_without_argument_uses_current_time() -> None:
    assert re.fullmatch(r"\d{2}:\d{2}:\d{2} [AP]M", format_time(use_24h=False))


@pytest.mark.parametrize(
    ("microsecond", "expected"),
    [
        (0, 1000),
        (1, 1000),
        (500_000, 500),
        (999_000, 1),
        (999_999, 1),
    ],
)
def test_delay_until_next_second(microsecond: int, expected: int) -> None:
    moment = dt.datetime(2024, 1, 1, 12, 0, 0, microsecond)
    assert delay_until_next_second(moment) == expected


def test_delay_without_argument_is_valid() -> None:
    assert 1 <= delay_until_next_second() <= 1000
