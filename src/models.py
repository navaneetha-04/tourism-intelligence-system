from dataclasses import asdict, dataclass, field
from typing import List, Optional
from src.validators import Validator


@dataclass
class Tourist:
    tourist_id: str
    name: str
    email: str
    phone: str
    loyalty_tier: str = "Standard"  # Standard, Silver, Gold, Platinum

    def __post_init__(self):
        if not Validator.validate_email(self.email):
            raise ValueError(f"Invalid email address: {self.email}")
        if not Validator.validate_phone(self.phone):
            raise ValueError(f"Invalid phone number: {self.phone}")

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Hotel:
    hotel_id: str
    name: str
    destination: str
    price_per_night: float
    total_rooms: int
    available_rooms: int
    rating: float
    amenities: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TravelPackage:
    package_id: str
    title: str
    destination: str
    duration_days: int
    base_price_per_person: float
    inclusions: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Booking:
    booking_id: str
    tourist_id: str
    hotel_id: str
    package_id: Optional[str]
    check_in: str
    check_out: str
    guests: int
    rooms_booked: int
    status: str  # CONFIRMED, WAITLISTED, CANCELLED
    total_amount: float = 0.0
    rating_given: Optional[float] = None
    review_text: str = ""

    def __post_init__(self):
        if not Validator.validate_booking_id(self.booking_id):
            raise ValueError(f"Invalid Booking ID (expected BK-YYYY-XXXX): {self.booking_id}")

    def to_dict(self) -> dict:
        return asdict(self)