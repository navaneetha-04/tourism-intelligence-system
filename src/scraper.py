from typing import Dict, List
import requests
from bs4 import BeautifulSoup


class WebDataExtractor:
    """Extracts hotel, destination, and package prices from permitted URLs or local HTML."""

    SAMPLE_HTML = """
    <div class="listing" data-dest="Ooty">
        <h2 class="hotel-name">Nilgiri Mist Resort</h2>
        <span class="price">4500</span>
        <span class="rating">4.6</span>
        <p class="package">Tea Garden Retreat - 3 Days @ 3000</p>
    </div>
    <div class="listing" data-dest="Munnar">
        <h2 class="hotel-name">Cloud Valley Inn</h2>
        <span class="price">5200</span>
        <span class="rating">4.8</span>
        <p class="package">Hilltop Escape - 4 Days @ 4500</p>
    </div>
    <div class="listing" data-dest="Kodaikanal">
        <h2 class="hotel-name">Pine Crest Residency</h2>
        <span class="price">3800</span>
        <span class="rating">4.4</span>
        <p class="package">Lake & Valley Tour - 2 Days @ 2500</p>
    </div>
    """

    @classmethod
    def extract_from_url(cls, url: str) -> List[Dict]:
        if not url.strip():
            return cls.parse_html(cls.SAMPLE_HTML)
        try:
            response = requests.get(url.strip(), timeout=5)
            response.raise_for_status()
            parsed = cls.parse_html(response.text)
            return parsed if parsed else cls.parse_html(cls.SAMPLE_HTML)
        except requests.RequestException:
            return cls.parse_html(cls.SAMPLE_HTML)

    @staticmethod
    def parse_html(html_content: str) -> List[Dict]:
        soup = BeautifulSoup(html_content, "html.parser")
        extracted = []
        for card in soup.select(".listing"):
            name_el = card.select_one(".hotel-name")
            price_el = card.select_one(".price")
            rating_el = card.select_one(".rating")
            pkg_el = card.select_one(".package")
            if name_el and price_el:
                extracted.append({
                    "destination": card.get("data-dest", "Unknown"),
                    "hotel_name": name_el.text.strip(),
                    "nightly_rate": float(price_el.text.strip()),
                    "rating": float(rating_el.text.strip()) if rating_el else 0.0,
                    "package_info": pkg_el.text.strip() if pkg_el else "N/A",
                })
        return extracted