# base_scraper.py
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import re

class BaseScraper(ABC):
    def __init__(self):
        self.base_url = ""

    @abstractmethod
    def extract_product_from_url(self, url: str) -> Optional[Dict]:
        pass

    @abstractmethod
    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        pass

    # ------------------------------
    # Helper Methods (Improved)
    # ------------------------------
    def clean_text(self, text: str) -> str:
        return text.strip() if text else ""

    def clean_price(self, price_str: str) -> Optional[float]:
        """
        Converts price string like '₹12,499' or '12,499' to float 12499.0
        Returns None if conversion fails
        """
        if not price_str:
            return None
        try:
            # Remove currency symbols and spaces
            cleaned = re.sub(r"^\D*(\d[\d,\.]*)\D*$", r"\1", price_str)
            # Remove commas
            cleaned = cleaned.replace(",", "")
            return float(cleaned) if cleaned else None
        except Exception:
            return None

    def clean_rating(self, rating_str: str) -> Optional[float]:
        """
        Converts rating string like '4.3 ★' or '4.5 / 5' to float 4.3
        Returns None if conversion fails
        """
        if not rating_str:
            return None
        try:
            # Extract first number in string
            match = re.search(r"\d+(\.\d+)?", rating_str)
            if match:
                return float(match.group())
        except Exception:
            pass
        return None
