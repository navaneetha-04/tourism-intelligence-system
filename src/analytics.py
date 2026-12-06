import re
from collections import Counter
from typing import Dict, List
import numpy as np
import pandas as pd


class ReviewAnalyzer:
    FACILITY_KEYWORDS = {"wifi", "pool", "breakfast", "parking", "spa", "view", "ac", "service", "clean", "rooms"}
    COMPLAINT_KEYWORDS = {"dirty", "slow", "noisy", "cold", "expensive", "delay", "rude", "broken", "poor"}
    PREFERENCE_KEYWORDS = {"family", "couple", "trekking", "beach", "quiet", "luxury", "budget", "food", "nature"}

    @classmethod
    def analyze_reviews(cls, reviews: List[str]) -> Dict[str, List[tuple]]:
        facility_counts = Counter()
        complaint_counts = Counter()
        preference_counts = Counter()

        for text in reviews:
            tokens = re.findall(r"[a-z]+", text.lower())
            for token in tokens:
                if token in cls.FACILITY_KEYWORDS:
                    facility_counts[token] += 1
                if token in cls.COMPLAINT_KEYWORDS:
                    complaint_counts[token] += 1
                if token in cls.PREFERENCE_KEYWORDS:
                    preference_counts[token] += 1

        return {
            "top_facilities": facility_counts.most_common(5),
            "top_complaints": complaint_counts.most_common(5),
            "top_preferences": preference_counts.most_common(5),
        }


class AnalyticsEngine:
    @staticmethod
    def build_dataframe(tourists: dict, hotels: dict, bookings: dict) -> pd.DataFrame:
        rows = []
        for b in bookings.values():
            hotel = hotels.get(b.hotel_id)
            tourist = tourists.get(b.tourist_id)
            rows.append({
                "booking_id": b.booking_id,
                "tourist_name": tourist.name if tourist else b.tourist_id,
                "loyalty_tier": tourist.loyalty_tier if tourist else "Standard",
                "hotel_name": hotel.name if hotel else b.hotel_id,
                "destination": hotel.destination if hotel else "Unknown",
                "check_in": b.check_in,
                "guests": b.guests,
                "rooms": b.rooms_booked,
                "status": b.status,
                "revenue": b.total_amount if b.status == "CONFIRMED" else 0.0,
                "rating": b.rating_given if b.rating_given is not None else np.nan,
            })
        return pd.DataFrame(rows)

    @classmethod
    def generate_all_reports(cls, tourists: dict, hotels: dict, bookings: dict):
        if not bookings:
            print("\nNo bookings available to generate reports.")
            return

        df = cls.build_dataframe(tourists, hotels, bookings)
        confirmed_df = df[df["status"] == "CONFIRMED"]

        print("\n" + "=" * 72)
        print("1. BOOKING-WISE REPORT")
        print("=" * 72)
        print(df[["booking_id", "tourist_name", "hotel_name", "destination", "status", "revenue"]].to_string(index=False))

        print("\n" + "=" * 72)
        print("2. HOTEL-WISE REPORT")
        print("=" * 72)
        hotel_summary = df.groupby("hotel_name").agg(
            total_bookings=("booking_id", "count"),
            confirmed_rooms=("rooms", lambda s: s[df.loc[s.index, "status"] == "CONFIRMED"].sum()),
            total_revenue=("revenue", "sum"),
            avg_rating=("rating", "mean"),
        ).reset_index()
        print(hotel_summary.to_string(index=False))

        print("\n" + "=" * 72)
        print("3. DESTINATION-WISE POPULARITY & REVENUE REPORT")
        print("=" * 72)
        dest_summary = df.groupby("destination").agg(
            total_tourists=("guests", "sum"),
            booking_count=("booking_id", "count"),
            total_revenue=("revenue", "sum"),
            avg_rating=("rating", "mean"),
        ).sort_values(by="total_revenue", ascending=False).reset_index()
        print(dest_summary.to_string(index=False))

        revenues = confirmed_df["revenue"].to_numpy()
        ratings = df["rating"].dropna().to_numpy()

        print("\n" + "=" * 72)
        print("4. NUMPY STATISTICAL TRENDS")
        print("=" * 72)
        if len(revenues) > 0:
            print(f"Mean Confirmed Booking Revenue : INR {np.mean(revenues):.2f}")
            print(f"Median Booking Revenue         : INR {np.median(revenues):.2f}")
            print(f"Revenue Std Deviation          : INR {np.std(revenues):.2f}")
            print(f"75th Percentile Revenue        : INR {np.percentile(revenues, 75):.2f}")
        else:
            print("No confirmed bookings for revenue statistics.")

        if len(ratings) > 0:
            print(f"Average Customer Rating        : {np.mean(ratings):.2f} / 5.0")
            print(f"Highest / Lowest Rating        : {np.max(ratings):.1f} / {np.min(ratings):.1f}")