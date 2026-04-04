import re

class CategoryDetector:
    ELECTRONICS = [
        "5g", "4g", "ram", "gb", "tb", "inch", "snapdragon", "mediatek", "intel", 
        "ryzen", "ssd", "hdd", "laptop", "mobile", "smartphone", "camera"
    ]

    CLOTHING = [
        "shirt", "tshirt", "t-shirt", "jeans", "jacket", "kurta", "dress", "hoodie",
        "cotton", "polyester", "slim fit", "regular fit", "men", "women"
    ]

    FOOTWEAR = [
        "shoes", "sneakers", "running", "sports", "sandals", "slippers", "footwear"
    ]

    HOME = [
        "bottle", "pan", "pot", "pressure cooker", "utensil", "steel", "ceramic", 
        "glass", "kitchen", "container"
    ]

    FURNITURE = [
        "sofa", "bed", "table", "chair", "cupboard", "wood", "sheesham", "engineered wood"
    ]

    @staticmethod
    def detect(product_name: str) -> str:
        text = product_name.lower()

        def match_any(word_list):
            return any(w in text for w in word_list)

        if match_any(CategoryDetector.ELECTRONICS):
            return "electronics"
        if match_any(CategoryDetector.CLOTHING):
            return "clothing"
        if match_any(CategoryDetector.FOOTWEAR):
            return "footwear"
        if match_any(CategoryDetector.HOME):
            return "home_kitchen"
        if match_any(CategoryDetector.FURNITURE):
            return "furniture"

        return "general"
