"""Small pure time helpers shared by pages and configuration validation.

This module intentionally has no project imports and does not require a
display at import time, so the helpers can be unit-tested headlessly.
The single Qt-dependent helper (``start_second_aligned_timer``) imports
PyQt lazily inside the function.
"""

from datetime import datetime, timedelta


def format_utc_offset(offset: timedelta | None) -> str:
    """Format a UTC offset as ``UTC+5:30`` / ``UTC-3:30`` / ``UTC+0``.

    Returns an empty string for ``None`` offsets.  Negative offsets must be
    based on the absolute value: ``-4:30`` is ``UTC-4:30``, while naive
    floor division of the total seconds would wrongly produce ``UTC-5:30``.
    """

    if offset is None:
        return ""
    total_seconds = int(offset.total_seconds())
    sign = "+" if total_seconds >= 0 else "-"
    hours, remainder = divmod(abs(total_seconds), 3600)
    minutes = remainder // 60
    if minutes:
        return f"UTC{sign}{hours}:{minutes:02d}"
    return f"UTC{sign}{hours}"


def parse_hhmm(value: object) -> tuple[int, int] | None:
    """Parse an ``"HH:MM"`` string into ``(hour, minute)`` or ``None``.

    Accepts single-digit hours (``"8:05"``) and surrounding whitespace;
    anything else (wrong type, missing colon, out-of-range values) returns
    ``None`` instead of raising.
    """

    if not isinstance(value, str):
        return None
    parts = value.strip().split(":")
    if len(parts) != 2:
        return None
    try:
        hour = int(parts[0])
        minute = int(parts[1])
    except ValueError:
        return None
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None
    return hour, minute


def total_iso_weeks(year: int) -> int:
    """Return the number of ISO weeks in ``year`` (52 or 53).

    December 28 always falls in the last ISO week of its year, so reading
    its week number yields the total without a lookup table.
    """

    return datetime(year, 12, 28).isocalendar()[1]


def duration_seconds(hours: object, minutes: object, seconds: object) -> int:
    """Convert timer input fields to a total number of seconds.

    Empty fields count as zero.  Non-numeric or negative values raise
    ``ValueError`` so callers can reject the input instead of crashing.
    """

    def _parse(value: object) -> int:
        if value is None:
            return 0
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return 0
        number = int(value)  # raises TypeError/ValueError for bad input
        if number < 0:
            raise ValueError(f"duration component must not be negative: {value!r}")
        return number

    return _parse(hours) * 3600 + _parse(minutes) * 60 + _parse(seconds)


def format_hms(total_seconds: int) -> str:
    """Format a duration as ``HH:MM:SS`` (hours may exceed two digits)."""

    if total_seconds < 0:
        raise ValueError("total_seconds must not be negative")
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def milliseconds_until_next_second(moment: datetime | None = None) -> int:
    """Milliseconds from ``moment`` until the next whole-second boundary."""

    if moment is None:
        moment = datetime.now()
    return 1000 - (moment.microsecond // 1000)


def start_second_aligned_timer(parent, callback):
    """Start a 1-second timer whose ticks land on wall-clock boundaries.

    A plain ``QTimer.start(1000)`` fires one second after the widget was
    created, so a seconds display can lag the real clock by up to a second
    (and drift).  This helper fires once at the next second boundary and
    then continues every second, keeping displays in sync with wall time.
    """

    from PyQt6.QtCore import QTimer

    timer = QTimer(parent)
    aligned = False

    def _tick() -> None:
        nonlocal aligned
        callback()
        if not aligned:
            aligned = True
            timer.setSingleShot(False)
            timer.setInterval(1000)
            timer.start()

    timer.timeout.connect(_tick)
    timer.setSingleShot(True)
    timer.start(milliseconds_until_next_second())
    return timer
