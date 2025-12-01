"""
Date Parser Module
Converts natural language date expressions to timezone-aware datetime ranges.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Optional, Tuple
from zoneinfo import ZoneInfo

import dateparser
from dateparser.search import search_dates


class DateParser:
    """Parse natural language date expressions into datetime ranges."""

    def __init__(self, timezone: str = "UTC", default_window_days: int = 30) -> None:
        self.timezone = ZoneInfo(timezone)
        self.default_window_days = default_window_days
        self._settings = {
            "RETURN_AS_TIMEZONE_AWARE": True,
            "TIMEZONE": timezone,
            "TO_TIMEZONE": timezone,
            "PREFER_DATES_FROM": "past",
        }

    def parse_date_expression(self, expression: str) -> Tuple[datetime, datetime]:
        if not expression or expression.lower() == "null":
            return self._default_range()

        text = expression.strip()
        lowered = text.lower()

        range_result = self._parse_explicit_range(text, lowered)
        if range_result:
            return range_result

        relative_result = self._parse_relative_expression(lowered)
        if relative_result:
            return relative_result

        quarter_result = self._parse_quarter_expression(lowered)
        if quarter_result:
            return quarter_result

        season_result = self._parse_season_expression(lowered)
        if season_result:
            return season_result

        year_result = self._parse_year_expression(lowered)
        if year_result:
            return year_result

        month_result = self._parse_month_expression(text, lowered)
        if month_result:
            return month_result

        single_result = self._parse_single_day(text)
        if single_result:
            return single_result

        return self._default_range()

    def format_datetime(self, dt: datetime) -> str:
        """Format datetime for SQL queries."""
        localized = self._ensure_timezone(dt)
        return localized.strftime("%Y-%m-%d %H:%M:%S")

    # ------------------------------------------------------------------
    # Parsing helpers
    # ------------------------------------------------------------------

    def _parse_explicit_range(self, original: str, lowered: str) -> Optional[Tuple[datetime, datetime]]:
        keywords = ("from", "between", "till", "until", "through", "to")
        if not any(keyword in lowered for keyword in keywords) and "-" not in lowered:
            return None
        matches = search_dates(original, settings=self._settings)
        if matches and len(matches) >= 2:
            start_text, start_dt = matches[0]
            end_text, end_dt = matches[1]
            start_dt = self._ensure_timezone(start_dt)
            end_dt = self._ensure_timezone(end_dt)
            start_year = self._extract_year(start_text)
            end_year = self._extract_year(end_text)
            if start_year is None and end_year is not None:
                start_dt = start_dt.replace(year=end_year)
            if end_year is None and start_year is not None:
                end_dt = end_dt.replace(year=start_year)
            return self._normalize_range(start_dt, end_dt)
        return None

    def _parse_relative_expression(self, lowered: str) -> Optional[Tuple[datetime, datetime]]:
        now = self._now()
        if "yesterday" in lowered:
            target = now - timedelta(days=1)
            return self._day_span(target)
        if "today" in lowered:
            return self._day_span(now)
        if "last night" in lowered:
            day = now - timedelta(days=1)
            start = self._ensure_timezone(day).replace(hour=18, minute=0, second=0, microsecond=0)
            end = self._ensure_timezone(day).replace(hour=23, minute=59, second=59, microsecond=999999)
            return start, end
        if "tonight" in lowered:
            start = self._ensure_timezone(now).replace(hour=18, minute=0, second=0, microsecond=0)
            end = self._ensure_timezone(now).replace(hour=23, minute=59, second=59, microsecond=999999)
            return start, end

        if "last weekend" in lowered:
            start_of_week = self._start_of_week(now) - timedelta(days=7)
            end_of_weekend = start_of_week + timedelta(days=1, hours=23, minutes=59, seconds=59, microseconds=999999)
            return start_of_week, end_of_weekend

        weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        for idx, day in enumerate(weekdays):
            if f"last {day}" in lowered:
                target = self._previous_weekday(now, idx)
                return self._day_span(target)

        if "last week" in lowered:
            return self._previous_week_span(now)
        if "this week" in lowered:
            start = self._start_of_week(now)
            end = start + timedelta(days=6, hours=23, minutes=59, seconds=59, microseconds=999999)
            return start, end
        if "last month" in lowered:
            return self._previous_month_span(now)
        if "this month" in lowered:
            start = self._start_of_month(now)
            end = self._end_of_month(now)
            return start, end
        if "last year" in lowered:
            start = datetime(now.year - 1, 1, 1, tzinfo=self.timezone)
            end = datetime(now.year - 1, 12, 31, 23, 59, 59, 999999, tzinfo=self.timezone)
            return start, end
        if "this year" in lowered:
            start = datetime(now.year, 1, 1, tzinfo=self.timezone)
            end = datetime(now.year, 12, 31, 23, 59, 59, 999999, tzinfo=self.timezone)
            return start, end

        range_match = re.search(r"(?:last|past)\s+(\d+)\s+(day|days|week|weeks|month|months|year|years)", lowered)
        if range_match:
            count = int(range_match.group(1))
            unit = range_match.group(2)
            if "day" in unit:
                start = now - timedelta(days=count)
            elif "week" in unit:
                start = now - timedelta(weeks=count)
            elif "month" in unit:
                start = now - timedelta(days=30 * count)
            else:
                start = now - timedelta(days=365 * count)
            return self._normalize_range(start, now)

        return None

    def _parse_quarter_expression(self, lowered: str) -> Optional[Tuple[datetime, datetime]]:
        quarter_match = re.search(r"(?:q|quarter)\s?([1-4])\s*(\d{4})", lowered)
        if not quarter_match:
            return None
        quarter = int(quarter_match.group(1))
        year = int(quarter_match.group(2))
        start_month = (quarter - 1) * 3 + 1
        start = datetime(year, start_month, 1, tzinfo=self.timezone)
        if start_month + 3 > 12:
            next_year = year + 1
            next_month = 1
        else:
            next_year = year
            next_month = start_month + 3
        end = datetime(next_year, next_month, 1, tzinfo=self.timezone) - timedelta(microseconds=1)
        return start, end

    def _parse_season_expression(self, lowered: str) -> Optional[Tuple[datetime, datetime]]:
        if "last summer" in lowered:
            year = self._now().year - 1
            return self._season_span(year, 6, 8)
        season_match = re.search(r"(spring|summer|autumn|fall|winter)\s*(\d{4})?", lowered)
        if not season_match:
            return None
        season = season_match.group(1)
        year = int(season_match.group(2)) if season_match.group(2) else self._now().year
        if season in {"autumn", "fall"}:
            return self._season_span(year, 9, 11)
        if season == "summer":
            return self._season_span(year, 6, 8)
        if season == "spring":
            return self._season_span(year, 3, 5)
        if season == "winter":
            return (
                datetime(year, 12, 1, tzinfo=self.timezone),
                datetime(year + 1, 2, 28, 23, 59, 59, 999999, tzinfo=self.timezone),
            )
        return None

    def _parse_year_expression(self, lowered: str) -> Optional[Tuple[datetime, datetime]]:
        year_match = re.fullmatch(r"(19\d{2}|20\d{2})", lowered.strip())
        if not year_match:
            return None
        year = int(year_match.group(1))
        start = datetime(year, 1, 1, tzinfo=self.timezone)
        end = datetime(year, 12, 31, 23, 59, 59, 999999, tzinfo=self.timezone)
        return start, end

    def _parse_month_expression(self, original: str, lowered: str) -> Optional[Tuple[datetime, datetime]]:
        months = {
            "january": 1,
            "february": 2,
            "march": 3,
            "april": 4,
            "may": 5,
            "june": 6,
            "july": 7,
            "august": 8,
            "september": 9,
            "october": 10,
            "november": 11,
            "december": 12,
        }
        for name, number in months.items():
            if name in lowered:
                year_match = re.search(r"(19\d{2}|20\d{2})", lowered)
                year = int(year_match.group(1)) if year_match else self._now().year
                if re.search(r"\b\d{1,2}(st|nd|rd|th)?\b", lowered):
                    parsed = self._parse_point(original)
                    if parsed:
                        return self._day_span(parsed)
                start = datetime(year, number, 1, tzinfo=self.timezone)
                end = self._end_of_month(start)
                return start, end
        return None

    def _parse_single_day(self, text: str) -> Optional[Tuple[datetime, datetime]]:
        parsed = self._parse_point(text)
        if not parsed:
            return None
        return self._day_span(parsed)

    # ------------------------------------------------------------------
    # Utility methods
    # ------------------------------------------------------------------

    def _parse_point(self, text: str) -> Optional[datetime]:
        parsed = dateparser.parse(text, settings=self._settings)
        if not parsed:
            return None
        return self._ensure_timezone(parsed)

    def _ensure_timezone(self, dt: datetime) -> datetime:
        if dt.tzinfo is None:
            return dt.replace(tzinfo=self.timezone)
        return dt.astimezone(self.timezone)

    def _normalize_range(self, start: datetime, end: datetime) -> Tuple[datetime, datetime]:
        start_dt = self._start_of_day(start)
        end_dt = self._end_of_day(end)
        if start_dt > end_dt:
            start_dt, end_dt = end_dt, start_dt
        return start_dt, end_dt

    def _default_range(self) -> Tuple[datetime, datetime]:
        now = self._now()
        start = now - timedelta(days=self.default_window_days)
        return self._start_of_day(start), self._end_of_day(now)

    def _day_span(self, dt: datetime) -> Tuple[datetime, datetime]:
        start = self._start_of_day(dt)
        end = self._end_of_day(dt)
        return start, end

    def _start_of_day(self, dt: datetime) -> datetime:
        localized = self._ensure_timezone(dt)
        return localized.replace(hour=0, minute=0, second=0, microsecond=0)

    def _end_of_day(self, dt: datetime) -> datetime:
        localized = self._ensure_timezone(dt)
        return localized.replace(hour=23, minute=59, second=59, microsecond=999999)

    def _start_of_week(self, dt: datetime) -> datetime:
        localized = self._ensure_timezone(dt)
        start = localized - timedelta(days=localized.weekday())
        return self._start_of_day(start)

    def _previous_week_span(self, dt: datetime) -> Tuple[datetime, datetime]:
        start_of_this_week = self._start_of_week(dt)
        start = start_of_this_week - timedelta(days=7)
        end = start + timedelta(days=6, hours=23, minutes=59, seconds=59, microseconds=999999)
        return start, end

    def _start_of_month(self, dt: datetime) -> datetime:
        localized = self._ensure_timezone(dt)
        return localized.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    def _end_of_month(self, dt: datetime) -> datetime:
        localized = self._ensure_timezone(dt)
        if localized.month == 12:
            next_month = localized.replace(year=localized.year + 1, month=1, day=1)
        else:
            next_month = localized.replace(month=localized.month + 1, day=1)
        return (next_month - timedelta(microseconds=1)).replace(tzinfo=self.timezone)

    def _previous_month_span(self, dt: datetime) -> Tuple[datetime, datetime]:
        first_of_this_month = self._start_of_month(dt)
        last_day_previous = first_of_this_month - timedelta(microseconds=1)
        start = last_day_previous.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return start, last_day_previous

    def _previous_weekday(self, now: datetime, target_weekday: int) -> datetime:
        localized = self._ensure_timezone(now)
        days_back = (localized.weekday() - target_weekday) % 7 or 7
        return localized - timedelta(days=days_back)

    def _season_span(self, year: int, start_month: int, end_month: int) -> Tuple[datetime, datetime]:
        start = datetime(year, start_month, 1, tzinfo=self.timezone)
        if end_month == 12:
            next_year = year + 1
            next_month = 1
        else:
            next_year = year
            next_month = end_month + 1
        end = datetime(next_year, next_month, 1, tzinfo=self.timezone) - timedelta(microseconds=1)
        return start, end

    def _now(self) -> datetime:
        return datetime.now(self.timezone)

    def _extract_year(self, text: str) -> Optional[int]:
        match = re.search(r"(19\d{2}|20\d{2})", text)
        if match:
            return int(match.group(1))
        return None

