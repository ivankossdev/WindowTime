"""Pure time helpers used by the clock window."""

from __future__ import annotations

import datetime as dt


def format_time(moment: dt.datetime | None = None, *, use_24h: bool = True) -> str:
    """Format *moment* (or the current time) for the display."""
    if moment is None:
        moment = dt.datetime.now()
    if use_24h:
        return moment.strftime("%H:%M:%S")
    hour = moment.hour % 12 or 12
    meridiem = "AM" if moment.hour < 12 else "PM"
    return f"{hour:02d}:{moment.minute:02d}:{moment.second:02d} {meridiem}"


def delay_until_next_second(moment: dt.datetime | None = None) -> int:
    """Return milliseconds until the start of the next whole second.

    The result is in the range 1..1000, so it can be passed straight to
    ``widget.after``.
    """
    if moment is None:
        moment = dt.datetime.now()
    return 1000 - moment.microsecond // 1000
