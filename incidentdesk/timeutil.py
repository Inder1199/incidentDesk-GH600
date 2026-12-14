"""Time helpers. Times are stored in UTC; business rules use the service time zone."""

import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from incidentdesk.config import settings

UTC = timezone.utc


def localize(dt: datetime, tz: ZoneInfo) -> datetime:
    """Attach a zone to a naive wall time, choosing standard time for ambiguous or missing times."""
    if dt.tzinfo is not None:
        raise ValueError("localize() expects a naive datetime")

    candidates = [dt.replace(tzinfo=tz, fold=fold) for fold in (0, 1)]
    if candidates[0].utcoffset() == candidates[1].utcoffset():
        return candidates[0]

    valid = [
        candidate
        for candidate in candidates
        if candidate.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None) == dt
    ]
    if len(valid) == 1:
        return valid[0]

    standard = [candidate for candidate in candidates if candidate.dst() == timedelta(0)]
    return standard[0] if standard else candidates[0]


def normalize(dt: datetime, tz: ZoneInfo) -> datetime:
    """Recalculate local wall time after arithmetic so transition offsets are applied."""
    return dt.astimezone(timezone.utc).astimezone(tz)


def service_tz():
    return ZoneInfo(settings().timezone)


def now() -> datetime:
    """The current time in UTC. INCIDENTDESK_NOW pins it (demo data and tests)."""
    pinned = os.environ.get("INCIDENTDESK_NOW")
    if pinned:
        return parse_utc(pinned)
    return datetime.now(UTC)


def parse_utc(text: str) -> datetime:
    """An ISO 8601 string as an aware UTC datetime; a string without an offset is taken as UTC."""
    dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def to_local(dt: datetime) -> datetime:
    return normalize(dt, service_tz())


def local_datetime(year: int, month: int, day: int, hour: int = 0, minute: int = 0) -> datetime:
    """A wall-clock time in the service time zone, as an aware datetime."""
    return localize(datetime(year, month, day, hour, minute), service_tz())


def is_business_hours(dt: datetime) -> bool:
    local = to_local(dt)
    return local.weekday() < 5 and 9 <= local.hour < 18
