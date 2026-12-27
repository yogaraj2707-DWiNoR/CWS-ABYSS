"""
Date Utilities

Provides reusable date and time functions
for the CWS Media & Information Hub.
"""

from datetime import (
    datetime,
    date,
    timezone,
)
from typing import Optional, Union


DateInput = Union[str, datetime, date]


def get_current_utc_time() -> datetime:
    """Return the current UTC datetime."""

    return datetime.now(timezone.utc)


def get_current_utc_timestamp() -> str:
    """Return the current UTC timestamp in ISO format."""

    return get_current_utc_time().isoformat()


def parse_date(value: DateInput) -> Optional[datetime]:
    """
    Convert supported date inputs into datetime objects.

    Supports:
    - datetime objects
    - date objects
    - ISO date strings
    - ISO datetime strings
    """

    if value is None:
        return None

    if isinstance(value, datetime):
        return value

    if isinstance(value, date):
        return datetime(
            value.year,
            value.month,
            value.day,
            tzinfo=timezone.utc,
        )

    if isinstance(value, str):

        value = value.strip()

        if not value:
            return None

        try:
            parsed = datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )

            return parsed

        except ValueError:
            pass

        try:
            parsed_date = datetime.strptime(
                value,
                "%Y-%m-%d",
            )

            return parsed_date.replace(
                tzinfo=timezone.utc
            )

        except ValueError:
            raise ValueError(
                f"Unsupported date format: {value}"
            )

    raise TypeError("Unsupported date input type.")


def format_date(
    value: DateInput,
    output_format: str = "%d %B %Y",
) -> Optional[str]:
    """Format a date into a readable string."""

    parsed = parse_date(value)

    if parsed is None:
        return None

    return parsed.strftime(output_format)


def format_datetime(
    value: DateInput,
) -> Optional[str]:
    """Format datetime for display."""

    return format_date(
        value,
        "%d %B %Y, %I:%M %p",
    )


def is_date_in_range(
    value: DateInput,
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
) -> bool:
    """Check whether a date falls within a specified range."""

    target = parse_date(value)

    if target is None:
        return False

    start = parse_date(start_date) if start_date else None
    end = parse_date(end_date) if end_date else None

    # Compare dates rather than timezone-dependent clock times.
    target_date = target.date()

    if start and target_date < start.date():
        return False

    if end and target_date > end.date():
        return False

    return True


def get_days_difference(
    first_date: DateInput,
    second_date: DateInput,
) -> int:
    """Calculate the difference between two dates."""

    first = parse_date(first_date)
    second = parse_date(second_date)

    if first is None or second is None:
        raise ValueError("Both dates are required.")

    return (second.date() - first.date()).days


def is_valid_date(value: str) -> bool:
    """Check whether a string represents a supported date."""

    try:
        return parse_date(value) is not None

    except (ValueError, TypeError):
        return False