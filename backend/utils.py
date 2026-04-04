# utils.py
import re
from typing import List

def extract_product_keywords(product_name: str) -> List[str]:
    """
    Simple keyword extraction: split by spaces, remove short/common words
    """
    stop_words = {"the", "and", "with", "for", "in", "of", "a", "an"}
    words = re.findall(r"\w+", product_name.lower())
    return [w for w in words if w not in stop_words and len(w) > 1]

def build_search_query(keywords: List[str]) -> str:
    """
    Build a simple search query by joining keywords
    """
    return "+".join(keywords)
