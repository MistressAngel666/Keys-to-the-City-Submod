"""Measure the difference between two UTC clock observations."""

import datetime
import re

try:
    _STRING_TYPE = basestring
except NameError:
    _STRING_TYPE = str

_UTC_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
_UTC_PATTERN = re.compile(
    r"\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6}Z\Z"
)


def _parse_utc(value):
    if not isinstance(value, _STRING_TYPE) or not _UTC_PATTERN.match(value):
        raise ValueError("Expected a UTC timestamp with six fractional digits.")
    return datetime.datetime.strptime(value, _UTC_FORMAT)


def measure_utc_interval(previous_utc, observed_utc):
    """Return a status and whole seconds for an observed UTC interval."""
    try:
        observed = _parse_utc(observed_utc)
        previous = None if previous_utc is None else _parse_utc(previous_utc)
    except (ValueError, OverflowError):
        return "invalid_timestamp", None

    if previous is None:
        return "first_observation", None
    if observed < previous:
        return "clock_reversed", None

    difference = observed - previous
    return "interval", difference.days * 86400 + difference.seconds
