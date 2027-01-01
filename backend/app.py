# backend/app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
from database import Database
from matching import ProductMatcher  # keep matcher if needed later
from utils import extract_product_keywords, build_search_query
from scrapers import (
    FlipkartScraper,
    SnapdealScraper ,
)
import sys
import traceback
from typing import List, Dict
from urllib.parse import urlparse

app = Flask(__name__)
CORS(app)

# Initialize components
db = Database()
matcher = ProductMatcher(similarity_threshold=85.0)

scrapers = {
    "flipkart": FlipkartScraper(),
    "snapdeal": SnapdealScraper(),
}

# ------------------------------
# UTILS
# ------------------------------
def is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False

def detect_site(url: str) -> str:
    url_lower = url.lower()
    if "flipkart" in url_lower: return "flipkart"
    if "snapdeal" in url_lower: return "snapdeal"
    if "croma" in url_lower: return "croma"
    if "reliancedigital" in url_lower or ("reliance" in url_lower and "digital" in url_lower):
        return "reliance_digital"
    if "amazon." in url_lower: return "amazon"
    if "vijaysales" in url_lower or ("vijay" in url_lower and "sales" in url_lower):
        return "vijaysales"
    return "unknown"

def normalize_product(product: Dict) -> Dict:
    p = dict(product) if product else {}
    site = p.get("site") or detect_site(p.get("url", ""))
    p["site"] = site or "unknown"
    p["name"] = p.get("name") or p.get("title") or ""
    price = p.get("price") or p.get("offer_price") or p.get("mrp") or ""
    p["price"] = str(price)
    rating = p.get("rating") or ""
    p["rating"] = str(rating)
    p["image"] = p.get("image") or p.get("image_url") or ""
    specs = p.get("specs") or {}
    if not isinstance(specs, dict):
        try:
            specs = dict(specs)
        except Exception:
            specs = {"raw": str(specs)}
    p["specs"] = specs
    p["url"] = p.get("url") or ""
    return p

# ------------------------------
# ROUTES
# ------------------------------
@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "message": "API is running"})

@app.route("/api/compare", methods=["POST"])
def compare_product():
    try:
        data = request.get_json(force=True) or {}
        urls = data.get("urls") if isinstance(data.get("urls"), list) else [data.get("url")]
        urls = [u for u in urls if u and is_valid_url(u)]
        if not urls:
            return jsonify({"error": "No valid URLs provided"}), 400

        all_products: List[Dict] = []

        # Extract each URL
        for input_url in urls:
            site = detect_site(input_url)
            if site == "unknown":
                all_products.append({
                    "site": "unknown",
                    "name": "",
                    "price": "",
                    "rating": "",
                    "image": "",
                    "specs": {"error": "Unsupported site"},
                    "url": input_url
                })
                continue

            scraper = scrapers.get(site)
            if not scraper:
                all_products.append({
                    "site": site,
                    "name": "",
                    "price": "",
                    "rating": "",
                    "image": "",
                    "specs": {"error": "No scraper available"},
                    "url": input_url
                })
                continue

            try:
                prod = None
                if hasattr(scraper, "extract_product_from_url"):
                    prod = scraper.extract_product_from_url(input_url)
                elif hasattr(scraper, "extract"):
                    prod = scraper.extract(input_url)

                if not prod:
                    all_products.append({
                        "site": site,
                        "name": "",
                        "price": "",
                        "rating": "",
                        "image": "",
                        "specs": {"error": "Failed to extract product"},
                        "url": input_url
                    })
                    continue

                if not prod.get("url"):
                    prod["url"] = input_url

                normalized = normalize_product(prod)
                all_products.append(normalized)
            except Exception as e:
                print(f"Error extracting {input_url}: {str(e)}", file=sys.stderr)
                traceback.print_exc()
                all_products.append({
                    "site": site,
                    "name": "",
                    "price": "",
                    "rating": "",
                    "image": "",
                    "specs": {"error": str(e)},
                    "url": input_url
                })

        # AUTO-SEARCH: add more products from other sites
        try:
            first_product = next((p for p in all_products if p.get("name")), None)
            if first_product:
                keywords = extract_product_keywords(first_product["name"])
                query = build_search_query(keywords)
                for s_name, scraper in scrapers.items():
                    try:
                        if hasattr(scraper, "search_product"):
                            results = scraper.search_product(query, max_results=5)
                            for r in results:
                                r_norm = normalize_product(r)
                                if r_norm.get("url") and all(p["url"] != r_norm["url"] for p in all_products):
                                    all_products.append(r_norm)
                    except:
                        continue
        except:
            pass

        # Deduplicate by URL
        unique_products = []
        seen_urls = set()
        for p in all_products:
            u = p.get("url")
            if u and u not in seen_urls:
                seen_urls.add(u)
                unique_products.append(p)

        # Save search to DB
        try:
            db.add_search(
                product_url=urls[0],
                product_name=first_product.get("name") if first_product else "",
                results=unique_products,
                best_price=0,
                best_rating=0
            )
        except Exception as e:
            print(f"Warning: failed to save search: {str(e)}", file=sys.stderr)

        return jsonify({"success": True, "products": unique_products})

    except Exception as e:
        print(f"Error in compare_product: {str(e)}", file=sys.stderr)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# ------------------------------
# HISTORY ROUTES
# ------------------------------
@app.route("/api/history", methods=["GET"])
def get_history():
    try:
        limit = request.args.get("limit", 20, type=int)
        history = db.get_search_history(limit=limit)
        return jsonify({"success": True, "history": history})
    except Exception as e:
        print(f"Error in get_history: {str(e)}", file=sys.stderr)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route("/api/history/<int:search_id>", methods=["GET"])
def get_search_details(search_id):
    try:
        search = db.get_search_by_id(search_id)
        if not search:
            return jsonify({"error": "Search not found"}), 404
        return jsonify({"success": True, "search": search})
    except Exception as e:
        print(f"Error in get_search_details: {str(e)}", file=sys.stderr)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route("/api/history/<int:search_id>", methods=["DELETE"])
def delete_search(search_id):
    try:
        deleted = db.delete_search(search_id)
        if not deleted:
            return jsonify({"error": "Search not found"}), 404
        return jsonify({"success": True, "message": "Search deleted successfully"})
    except Exception as e:
        print(f"Error in delete_search: {str(e)}", file=sys.stderr)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# ------------------------------
# RECHECK (re-run extraction for a previous search)
# ------------------------------
@app.route("/api/recheck/<int:search_id>", methods=["POST"])
def recheck_search(search_id):
    try:
        search = db.get_search_by_id(search_id)
        if not search:
            return jsonify({"error": "Search not found"}), 404

        urls = search.get("product_urls") or [r.get("url") for r in search.get("results", []) if r.get("url")]
        if not urls:
            return jsonify({"error": "No URLs to recheck"}), 400

        with app.test_request_context(json={"urls": urls}):
            return compare_product()

    except Exception as e:
        print(f"Error in recheck_search: {str(e)}", file=sys.stderr)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# ------------------------------
# RUN SERVER
# ------------------------------
if __name__ == "__main__":
    print("Starting Smart Product Comparison API...", file=sys.stderr)
    print("Available scrapers:", list(scrapers.keys()), file=sys.stderr)
    app.run(host="0.0.0.0", port=5000, debug=True)
