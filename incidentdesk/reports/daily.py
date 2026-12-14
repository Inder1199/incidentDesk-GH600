"""The daily report: incidents of one calendar day in the service time zone."""

from collections import Counter
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from incidentdesk.config import settings
from incidentdesk.models import Incident
from incidentdesk.timeutil import UTC, localize


def day_bounds(day: date) -> tuple[datetime, datetime]:
    """Start and end of a local calendar day, in UTC. A daylight saving day is 23 or 25 hours long."""
    tz = ZoneInfo(settings().timezone)
    start = localize(datetime.combine(day, datetime.min.time()), tz)
    end = localize(datetime.combine(day + timedelta(days=1), datetime.min.time()), tz)
    return start.astimezone(UTC), end.astimezone(UTC)


def daily_report(incidents: list[Incident], day: date) -> dict:
    start, end = day_bounds(day)
    today = [i for i in incidents if start <= i.opened_at < end]
    return {
        "day": day.isoformat(),
        "opened": len(today),
        "by_priority": dict(sorted(Counter(i.priority for i in today).items())),
        "still_open": sum(1 for i in today if i.status != "resolved"),
    }
