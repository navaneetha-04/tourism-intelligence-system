import re
from datetime import datetime


class Validator:
    BOOKING_ID_PATTERN = re.compile(r"^BK-\d{4}-\d{4}$")
    EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    PHONE_PATTERN = re.compile(r"^(\+91[\-\s]?)?[6-9]\d{9}$")

    @classmethod
    def validate_booking_id(cls, booking_id: str) -> bool:
        return bool(cls.BOOKING_ID_PATTERN.match(booking_id.strip()))

    @classmethod
    def validate_email(cls, email: str) -> bool:
        return bool(cls.EMAIL_PATTERN.match(email.strip()))

    @classmethod
    def validate_phone(cls, phone: str) -> bool:
        return bool(cls.PHONE_PATTERN.match(phone.strip()))

    @classmethod
    def validate_travel_dates(cls, check_in: str, check_out: str) -> int:
        """Validates YYYY-MM-DD format and ensures check_out is after check_in. Returns nights."""
        try:
            start = datetime.strptime(check_in.strip(), "%Y-%m-%d")
            end = datetime.strptime(check_out.strip(), "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Dates must follow YYYY-MM-DD format (e.g., 2026-12-15).") from exc

        if end <= start:
            raise ValueError("Check-out date must be strictly after check-in date.")
        return (end - start).days