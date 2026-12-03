from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import re

BUCKET_ID = "aw-watcher-music_archlinux"
MPD_HOST = "localhost"
MPD_PORT = 6600

PERIOD = "this-year"  # 7d, 30d, 90d, this-month, this-year, last-year, all
START_DATE = None  # "YYYY-MM-DD" or None; overrides PERIOD start
END_DATE = None  # "YYYY-MM-DD" or None; overrides PERIOD end (inclusive)
TZ = "local"  # "local" or IANA timezone name

TOP_N = 10
MIN_PLAY_SECONDS = 0

GENERATE_WEB_REPORT = True
WEB_REPORT_DIR = "web_report"

PERIOD_PATTERN = re.compile(r"^(\d+)d$")


@dataclass(frozen=True)
class TimeRange:
    start: datetime | None
    end: datetime | None
    label: str


def _resolve_tz(tz_name: str):
    if tz_name == "local":
        return datetime.now().astimezone().tzinfo or timezone.utc
    from zoneinfo import ZoneInfo

    return ZoneInfo(tz_name)


def _parse_date(date_str: str, tzinfo) -> datetime:
    try:
        parsed = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"Invalid date '{date_str}', expected YYYY-MM-DD") from exc
    return parsed.replace(tzinfo=tzinfo)


def _end_of_day(dt: datetime) -> datetime:
    return dt.replace(hour=23, minute=59, second=59, microsecond=999999)


def _start_of_month(dt: datetime) -> datetime:
    return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def _start_of_year(dt: datetime) -> datetime:
    return dt.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)


def resolve_time_range(
    period: str = PERIOD,
    start_date: str | None = START_DATE,
    end_date: str | None = END_DATE,
    tz_name: str = TZ,
    now: datetime | None = None,
) -> TimeRange:
    tzinfo = _resolve_tz(tz_name)
    now = (now or datetime.now(tzinfo)).astimezone(tzinfo)

    start = None
    end = None
    label = period

    normalized = (period or "all").strip().lower()
    match = PERIOD_PATTERN.match(normalized)

    if normalized == "all":
        start, end, label = None, None, "all time"
    elif match:
        days = int(match.group(1))
        if days <= 0:
            raise ValueError("Period days must be positive")
        start = now - timedelta(days=days)
        end = now
        label = f"last {days} days"
    elif normalized == "this-month":
        start = _start_of_month(now)
        end = now
        label = f"this month ({now:%Y-%m})"
    elif normalized == "this-year":
        start = _start_of_year(now)
        end = now
        label = f"this year ({now:%Y})"
    elif normalized == "last-year":
        year_start = _start_of_year(now).replace(year=now.year - 1)
        year_end = _end_of_day(now.replace(year=now.year - 1, month=12, day=31))
        start, end = year_start, year_end
        label = f"last year ({now.year - 1})"
    else:
        raise ValueError(
            f"Unknown PERIOD '{period}'. Use Nd, this-month, this-year, last-year, or all."
        )

    if start_date:
        start = _parse_date(start_date, tzinfo)
        label = f"{start:%Y-%m-%d}.." + (f"{end:%Y-%m-%d}" if end else "now")
    if end_date:
        end = _end_of_day(_parse_date(end_date, tzinfo))
        start_label = f"{start:%Y-%m-%d}" if start else "start"
        label = f"{start_label}..{end:%Y-%m-%d}"

    if start and end and start > end:
        raise ValueError("START_DATE must be before or equal to END_DATE")

    return TimeRange(start=start, end=end, label=label)
