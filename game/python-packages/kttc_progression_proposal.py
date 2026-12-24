"""Propose one elapsed-time step from a caller-supplied UTC cursor."""

import datetime

from kttc_time_observation import _parse_utc, measure_utc_interval

try:
    _INTEGER_TYPES = (int, long)
except NameError:
    _INTEGER_TYPES = (int,)


def propose_time_step(previous_utc, observed_utc, step_seconds):
    """Return a status and detached proposal, using only the supplied values."""
    if type(step_seconds) not in _INTEGER_TYPES or step_seconds <= 0:
        return "invalid_step_seconds", None

    status, elapsed_seconds = measure_utc_interval(previous_utc, observed_utc)
    if status != "interval":
        return status, None
    if elapsed_seconds < step_seconds:
        return "not_due", None

    next_cursor = _parse_utc(previous_utc) + datetime.timedelta(seconds=step_seconds)
    whole = next_cursor.replace(microsecond=0).isoformat()
    next_cursor_utc = "%s.%06dZ" % (whole, next_cursor.microsecond)
    return "proposal_ready", {
        "previous_utc": previous_utc,
        "observed_utc": observed_utc,
        "elapsed_seconds": elapsed_seconds,
        "step_seconds": step_seconds,
        "next_cursor_utc": next_cursor_utc,
    }
