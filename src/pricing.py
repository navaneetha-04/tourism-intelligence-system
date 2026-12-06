from typing import Dict, Optional
from src.models import Hotel, TravelPackage


class PricingEngine:
    TIER_DISCOUNTS = {
        "Standard": 0.00,
        "Silver": 0.05,
        "Gold": 0.10,
        "Platinum": 0.15,
    }
    GST_RATE = 0.12
    SERVICE_FEE = 250.0

    @classmethod
    def calculate_total(
        cls,
        hotel: Hotel,
        nights: int,
        rooms: int,
        guests: int,
        loyalty_tier: str,
        package: Optional[TravelPackage] = None,
    ) -> Dict[str, float]:
        room_cost = hotel.price_per_night * nights * rooms
        package_cost = (package.base_price_per_person * guests) if package else 0.0
        subtotal = room_cost + package_cost

        discount_rate = cls.TIER_DISCOUNTS.get(loyalty_tier, 0.0)
        if guests >= 4:
            discount_rate += 0.05  # Additional 5% group discount

        discount_amount = subtotal * discount_rate
        taxable_amount = subtotal - discount_amount
        gst_amount = taxable_amount * cls.GST_RATE
        final_total = taxable_amount + gst_amount + cls.SERVICE_FEE

        return {
            "room_cost": round(room_cost, 2),
            "package_cost": round(package_cost, 2),
            "discount": round(discount_amount, 2),
            "gst": round(gst_amount, 2),
            "service_fee": cls.SERVICE_FEE,
            "final_total": round(final_total, 2),
        }