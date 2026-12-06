import json
from collections import deque
from pathlib import Path
from typing import Dict, Optional
from src.models import Booking, Hotel, Tourist, TravelPackage
from src.pricing import PricingEngine
from src.validators import Validator


class TourismManager:
    def __init__(self, data_dir: str = "data"):
        self.data_path = Path(data_dir)
        self.data_path.mkdir(parents=True, exist_ok=True)

        self.tourists: Dict[str, Tourist] = {}
        self.hotels: Dict[str, Hotel] = {}
        self.packages: Dict[str, TravelPackage] = {}
        self.bookings: Dict[str, Booking] = {}
        self.waitlist_queues: Dict[str, deque] = {}

        self._load_all()
        if not self.tourists and not self.hotels:
            self._seed_sample_data()

    def _save_json(self, filename: str, records: dict):
        with open(self.data_path / filename, "w", encoding="utf-8") as f:
            json.dump({k: v.to_dict() for k, v in records.items()}, f, indent=2)

    def _load_json(self, filename: str) -> dict:
        file_path = self.data_path / filename
        if not file_path.exists():
            return {}
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_all(self):
        self._save_json("tourists.json", self.tourists)
        self._save_json("hotels.json", self.hotels)
        self._save_json("packages.json", self.packages)
        self._save_json("bookings.json", self.bookings)

    def _load_all(self):
        for tid, data in self._load_json("tourists.json").items():
            self.tourists[tid] = Tourist(**data)
        for hid, data in self._load_json("hotels.json").items():
            self.hotels[hid] = Hotel(**data)
            self.waitlist_queues[hid] = deque()
        for pid, data in self._load_json("packages.json").items():
            self.packages[pid] = TravelPackage(**data)
        for bid, data in self._load_json("bookings.json").items():
            booking = Booking(**data)
            self.bookings[bid] = booking
            if booking.status == "WAITLISTED" and booking.hotel_id in self.waitlist_queues:
                self.waitlist_queues[booking.hotel_id].append(bid)

    def add_tourist(self, tourist: Tourist):
        self.tourists[tourist.tourist_id] = tourist
        self.save_all()

    def add_hotel(self, hotel: Hotel):
        self.hotels[hotel.hotel_id] = hotel
        if hotel.hotel_id not in self.waitlist_queues:
            self.waitlist_queues[hotel.hotel_id] = deque()
        self.save_all()

    def add_package(self, package: TravelPackage):
        self.packages[package.package_id] = package
        self.save_all()

    def create_booking(
        self,
        booking_id: str,
        tourist_id: str,
        hotel_id: str,
        check_in: str,
        check_out: str,
        guests: int,
        rooms_requested: int,
        package_id: Optional[str] = None,
    ) -> Booking:
        if booking_id in self.bookings:
            raise ValueError(f"Booking ID {booking_id} already exists.")
        if tourist_id not in self.tourists:
            raise ValueError(f"Tourist ID {tourist_id} not found.")
        if hotel_id not in self.hotels:
            raise ValueError(f"Hotel ID {hotel_id} not found.")

        tourist = self.tourists[tourist_id]
        hotel = self.hotels[hotel_id]
        package = self.packages.get(package_id) if package_id else None
        nights = Validator.validate_travel_dates(check_in, check_out)

        bill = PricingEngine.calculate_total(hotel, nights, rooms_requested, guests, tourist.loyalty_tier, package)

        if hotel.available_rooms >= rooms_requested:
            hotel.available_rooms -= rooms_requested
            status = "CONFIRMED"
        else:
            status = "WAITLISTED"

        booking = Booking(
            booking_id=booking_id,
            tourist_id=tourist_id,
            hotel_id=hotel_id,
            package_id=package_id,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            rooms_booked=rooms_requested,
            status=status,
            total_amount=bill["final_total"],
        )
        self.bookings[booking_id] = booking
        if status == "WAITLISTED":
            self.waitlist_queues[hotel_id].append(booking_id)

        self.save_all()
        return booking

    def cancel_booking(self, booking_id: str) -> list:
        if booking_id not in self.bookings:
            raise ValueError(f"Booking ID {booking_id} not found.")

        booking = self.bookings[booking_id]
        hotel = self.hotels[booking.hotel_id]
        promoted = []

        if booking.status == "CONFIRMED":
            hotel.available_rooms += booking.rooms_booked
            booking.status = "CANCELLED"
            promoted = self._process_waitlist(hotel.hotel_id)
        elif booking.status == "WAITLISTED":
            booking.status = "CANCELLED"
            if booking_id in self.waitlist_queues[hotel.hotel_id]:
                self.waitlist_queues[hotel.hotel_id].remove(booking_id)
        else:
            raise ValueError("Booking is already cancelled.")

        self.save_all()
        return promoted

    def _process_waitlist(self, hotel_id: str) -> list:
        hotel = self.hotels[hotel_id]
        queue = self.waitlist_queues[hotel_id]
        promoted = []
        while queue:
            next_id = queue[0]
            next_booking = self.bookings[next_id]
            if hotel.available_rooms >= next_booking.rooms_booked:
                hotel.available_rooms -= next_booking.rooms_booked
                next_booking.status = "CONFIRMED"
                queue.popleft()
                promoted.append(next_id)
            else:
                break
        return promoted

    def add_review(self, booking_id: str, rating: float, review_text: str):
        if booking_id not in self.bookings:
            raise ValueError(f"Booking ID {booking_id} not found.")
        if not (1.0 <= rating <= 5.0):
            raise ValueError("Rating must be between 1.0 and 5.0.")
        booking = self.bookings[booking_id]
        booking.rating_given = rating
        booking.review_text = review_text
        self.save_all()

    def _seed_sample_data(self):
        self.add_tourist(Tourist("T01", "Ananya Sharma", "ananya@example.com", "+91-9876543210", "Gold"))
        self.add_tourist(Tourist("T02", "Karthik R", "karthik.r@example.com", "9123456789", "Silver"))
        self.add_tourist(Tourist("T03", "Meera Nair", "meera@example.com", "9988776655", "Platinum"))

        self.add_hotel(Hotel("H01", "Nilgiri Mist Resort", "Ooty", 4500.0, 2, 2, 4.6, ["wifi", "breakfast", "view"]))
        self.add_hotel(Hotel("H02", "Backwater Breeze", "Alleppey", 6000.0, 5, 5, 4.8, ["pool", "spa", "food"]))

        self.add_package(TravelPackage("P01", "Ooty Tea Trail", "Ooty", 3, 3000.0, ["Sightseeing", "Tea Factory"]))
        self.add_package(TravelPackage("P02", "Houseboat Cruise", "Alleppey", 2, 5000.0, ["Houseboat", "Meals"]))

        self.create_booking("BK-2026-1001", "T01", "H01", "2026-12-10", "2026-12-13", 2, 2, "P01")
        self.create_booking("BK-2026-1002", "T02", "H01", "2026-12-11", "2026-12-14", 4, 1, "P01")
        self.create_booking("BK-2026-1003", "T03", "H02", "2026-12-15", "2026-12-18", 2, 1, "P02")

        self.add_review("BK-2026-1001", 4.5, "Clean rooms and great view, breakfast was delicious but wifi was slow.")
        self.add_review("BK-2026-1003", 4.9, "Luxury spa, clean pool, quiet nature stay and amazing local food.")