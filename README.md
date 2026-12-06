# Group 9: Tourism, Hotel Booking and Destination Intelligence System

A modular Python application for managing tourist profiles, hotel room inventory, waitlist queues, dynamic package pricing, permitted web scraping, customer review analysis, and NumPy/Pandas business intelligence reporting.

## Project Structure

- `main.py` — Interactive CLI menu entry point
- `requirements.txt` — Python dependencies (`numpy`, `pandas`, `beautifulsoup4`, `requests`)
- `data/` — Persistent JSON storage (`tourists.json`, `hotels.json`, `packages.json`, `bookings.json`)
- `src/models.py` — Dataclasses for `Tourist`, `Hotel`, `TravelPackage`, and `Booking`
- `src/validators.py` — Regex validation for Booking IDs, emails, phone numbers, and date ranges
- `src/pricing.py` — Tiered loyalty discounts, group discounts, GST, and service charge calculation
- `src/scraper.py` — Permitted web scraping with `BeautifulSoup` and offline HTML fallback
- `src/analytics.py` — Review keyword extraction and NumPy/Pandas statistical & summary reports
- `src/manager.py` — Booking operations, FIFO waitlist queue (`collections.deque`), and JSON persistence

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt