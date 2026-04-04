from rapidfuzz import fuzz
from typing import List, Dict, Tuple
import re
from category_detector import CategoryDetector

class ProductMatcher:
    def __init__(self, similarity_threshold: float = 80.0):
        self.similarity_threshold = similarity_threshold

    # ---------------------------
    # UNIVERSAL FEATURE EXTRACTOR
    # ---------------------------
    def extract_features(self, name: str) -> Dict:
        text = name.lower()
        category = CategoryDetector.detect(text)

        features = {
            "category": category,
            "brand": "",
            "type": "",
            "color": "",
            "material": "",
            "size": "",
            "fit": "",
            "specs": []
        }

        # --- BRAND (works for all categories)
        brands = [
            "nike", "adidas", "puma", "zara", "h&m", "levis", "roadster", "allen solly",
            "samsung", "apple", "oneplus", "xiaomi", "realme", "vivo", "oppo"
        ]
        for b in brands:
            if b in text:
                features["brand"] = b
                break

        # ELECTRONICS -------------------------
        if category == "electronics":
            # Model numbers
            model_match = re.findall(r"[a-z]*\d+[a-z0-9]*", text)
            if model_match:
                features["specs"].extend(model_match)

            # Specs (RAM, storage)
            ram = re.findall(r"\d+\s*gb\s*ram", text)
            storage = re.findall(r"\d+\s*gb|\d+\s*tb", text)
            cam = re.findall(r"\d+mp", text)
            inch = re.findall(r"\d+\.?\d*\s*inch", text)

            features["specs"].extend(ram + storage + cam + inch)

        # CLOTHING -------------------------
        if category == "clothing":
            # Type
            types = ["shirt", "tshirt", "jeans", "dress", "hoodie", "kurta"]
            for t in types:
                if t in text:
                    features["type"] = t
                    break

            # Fit
            fits = ["slim fit", "regular fit", "relaxed fit", "skinny"]
            for f in fits:
                if f in text:
                    features["fit"] = f
                    break

            # Material
            materials = ["cotton", "polyester", "denim", "wool", "silk", "linen"]
            for m in materials:
                if m in text:
                    features["material"] = m
                    break

            # Size
            size_match = re.findall(r"\b(xs|s|m|l|xl|xxl|xxxl)\b", text)
            if size_match:
                features["size"] = size_match[0]

            # Color
            colors = ["black", "white", "blue", "navy", "red", "green", "yellow"]
            for c in colors:
                if c in text:
                    features["color"] = c
                    break

        # FOOTWEAR -------------------------
        if category == "footwear":
            types = ["shoes", "sneakers", "running", "sports"]
            for t in types:
                if t in text:
                    features["type"] = t
                    break

            sizes = re.findall(r"\b(6|7|8|9|10|11)\b", text)
            if sizes:
                features["size"] = sizes[0]

        # HOME + FURNITURE -------------------------
        if category in ["home_kitchen", "furniture"]:
            material_match = re.findall(r"(steel|ceramic|wood|glass|plastic|sheesham)", text)
            if material_match:
                features["material"] = material_match[0]

            capacity = re.findall(r"\d+\s*(litre|ml|l)", text)
            features["specs"].extend(capacity)

        return features

    # ---------------------------
    # MATCHING LOGIC
    # ---------------------------
    def calculate_fuzzy_similarity(self, a: str, b: str) -> float:
        token = fuzz.token_sort_ratio(a.lower(), b.lower())
        partial = fuzz.partial_ratio(a.lower(), b.lower())
        set_ratio = fuzz.token_set_ratio(a.lower(), b.lower())
        return (token * 0.4 + partial * 0.3 + set_ratio * 0.3)

    def match_products(self, source_name: str, candidates: List[Dict]) -> List[Tuple[Dict, float]]:
        source_features = self.extract_features(source_name)
        matches = []

        for candidate in candidates:
            name = candidate.get("name", "")
            cfeat = self.extract_features(name)

            score = 0

            # CATEGORY MATCH (MAJOR)
            if source_features["category"] == cfeat["category"]:
                score += 25

            # BRAND
            if source_features["brand"] and cfeat["brand"]:
                if source_features["brand"] == cfeat["brand"]:
                    score += 20

            # TYPE
            if source_features["type"] and cfeat["type"]:
                if source_features["type"] == cfeat["type"]:
                    score += 15

            # MATERIAL
            if source_features["material"] and cfeat["material"]:
                if source_features["material"] == cfeat["material"]:
                    score += 10

            # COLOR
            if source_features["color"] and cfeat["color"]:
                if source_features["color"] == cfeat["color"]:
                    score += 8

            # FIT / SIZE
            if source_features["fit"] == cfeat["fit"]:
                score += 7
            if source_features["size"] == cfeat["size"]:
                score += 7

            # FUZZY NAME SIMILARITY
            fuzzy = self.calculate_fuzzy_similarity(source_name, name)
            score += fuzzy * 0.3

            # Only include if above threshold
            if score >= self.similarity_threshold:
                matches.append((candidate, score))

        matches.sort(key=lambda x: x[1], reverse=True)
        return matches
