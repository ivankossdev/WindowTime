"""Pure time helpers used by the clock window."""

from __future__ import annotations

import datetime as dt

TIME_FORMAT = "%H:%M:%S"


def format_time(moment: dt.datetime | None = None) -> str:
    """Format *moment* (or the current time) as ``HH:MM:SS``."""
    if moment is None:
        moment = dt.datetime.now()
    return moment.strftime(TIME_FORMAT)


def delay_until_next_second(moment: dt.datetime | None = None) -> int:
    """Return milliseconds until the start of the next whole second.

    The result is in the range 1..1000, so it can be passed straight to
    ``widget.after``.
    """
    if moment is None:
        moment = dt.datetime.now()
    return 1000 - moment.microsecond // 1000
