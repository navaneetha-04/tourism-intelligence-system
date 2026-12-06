from src.analytics import AnalyticsEngine, ReviewAnalyzer
from src.manager import TourismManager
from src.models import Hotel, Tourist, TravelPackage
from src.scraper import WebDataExtractor


def print_menu():
    print("\n" + "=" * 55)
    print("  GROUP 9: TOURISM & DESTINATION INTELLIGENCE SYSTEM")
    print("=" * 55)
    print("1. View Tourists, Hotels & Packages")
    print("2. Register New Tourist")
    print("3. Add New Hotel")
    print("4. Create New Booking (Auto-Pricing & Waitlist Queue)")
    print("5. Cancel Booking (Auto-Promote Waitlist)")
    print("6. Submit Customer Review & Rating")
    print("7. Extract Hotel/Package Data from Permitted Website")
    print("8. Analyse Customer Reviews (Facilities/Complaints/Prefs)")
    print("9. Generate Destination, Hotel & Booking Reports (Pandas/NumPy)")
    print("0. Exit")


def main():
    manager = TourismManager()

    while True:
        print_menu()
        choice = input("Enter choice (0-9): ").strip()

        try:
            if choice == "1":
                print("\n--- TOURISTS ---")
                for t in manager.tourists.values():
                    print(f"{t.tourist_id}: {t.name} | {t.email} | {t.phone} | Tier: {t.loyalty_tier}")

                print("\n--- HOTELS ---")
                for h in manager.hotels.values():
                    q_len = len(manager.waitlist_queues.get(h.hotel_id, []))
                    print(f"{h.hotel_id}: {h.name} ({h.destination}) | INR {h.price_per_night}/night | Rooms: {h.available_rooms}/{h.total_rooms} | Waitlist: {q_len}")

                print("\n--- PACKAGES ---")
                for p in manager.packages.values():
                    print(f"{p.package_id}: {p.title} ({p.destination}) | {p.duration_days} Days | INR {p.base_price_per_person}/person")

            elif choice == "2":
                tid = input("Tourist ID (e.g., T04): ").strip()
                name = input("Full Name: ").strip()
                email = input("Email: ").strip()
                phone = input("Phone (+91-XXXXXXXXXX or 10 digits): ").strip()
                tier = input("Loyalty Tier (Standard/Silver/Gold/Platinum): ").strip() or "Standard"
                manager.add_tourist(Tourist(tid, name, email, phone, tier))
                print("Tourist registered and saved.")

            elif choice == "3":
                hid = input("Hotel ID (e.g., H03): ").strip()
                name = input("Hotel Name: ").strip()
                dest = input("Destination: ").strip()
                rate = float(input("Price per night (INR): ").strip())
                rooms = int(input("Total rooms: ").strip())
                rating = float(input("Initial rating (1-5): ").strip())
                amenities = [a.strip().lower() for a in input("Amenities (comma-separated): ").split(",") if a.strip()]
                manager.add_hotel(Hotel(hid, name, dest, rate, rooms, rooms, rating, amenities))
                print("Hotel added and saved.")

            elif choice == "4":
                bid = input("Booking ID (format BK-YYYY-XXXX): ").strip()
                tid = input("Tourist ID: ").strip()
                hid = input("Hotel ID: ").strip()
                pid = input("Package ID (press Enter to skip): ").strip() or None
                check_in = input("Check-in Date (YYYY-MM-DD): ").strip()
                check_out = input("Check-out Date (YYYY-MM-DD): ").strip()
                guests = int(input("Number of guests: ").strip())
                rooms = int(input("Rooms requested: ").strip())

                booking = manager.create_booking(bid, tid, hid, check_in, check_out, guests, rooms, pid)
                print(f"\nBooking Created! Status: {booking.status} | Total Amount: INR {booking.total_amount:.2f}")

            elif choice == "5":
                bid = input("Enter Booking ID to cancel: ").strip()
                promoted = manager.cancel_booking(bid)
                print(f"Booking {bid} cancelled.")
                if promoted:
                    print(f"Waitlist Queue Promoted -> Confirmed: {', '.join(promoted)}")

            elif choice == "6":
                bid = input("Booking ID: ").strip()
                rating = float(input("Rating (1.0 - 5.0): ").strip())
                review = input("Review comments: ").strip()
                manager.add_review(bid, rating, review)
                print("Review recorded.")

            elif choice == "7":
                url = input("Enter permitted portal URL (or press Enter for offline demo HTML): ").strip()
                listings = WebDataExtractor.extract_from_url(url)
                print("\n--- EXTRACTED LISTINGS ---")
                for item in listings:
                    print(f"[{item['destination']}] {item['hotel_name']} - INR {item['nightly_rate']}/night (Rating: {item['rating']}) | {item['package_info']}")

            elif choice == "8":
                reviews = [b.review_text for b in manager.bookings.values() if b.review_text]
                insights = ReviewAnalyzer.analyze_reviews(reviews)
                print("\n--- CUSTOMER REVIEW NLP INSIGHTS ---")
                print("Top Facilities Mentioned :", insights["top_facilities"])
                print("Top Complaints Mentioned :", insights["top_complaints"])
                print("Top Tourist Preferences  :", insights["top_preferences"])

            elif choice == "9":
                AnalyticsEngine.generate_all_reports(manager.tourists, manager.hotels, manager.bookings)

            elif choice == "0":
                print("Exiting Tourism Intelligence System.")
                break
            else:
                print("Invalid choice. Select 0-9.")

        except Exception as err:
            print(f"[Error] {err}")


if __name__ == "__main__":
    main()