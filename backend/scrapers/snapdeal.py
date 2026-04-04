from scrapers.base_scraper import BaseScraper
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

class SnapdealScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.base_url = "https://www.snapdeal.com"

    def _init_driver(self, headless=False):
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    def extract_product_from_url(self, url: str) -> Optional[Dict]:
        driver = self._init_driver(headless=False)
        driver.get(url)
        wait = WebDriverWait(driver, 10)
        time.sleep(2)

        product = {
            "site": "Snapdeal",
            "url": url,
            "name": "",
            "price": None,
            "rating": None,
            "image": "",
            "specs": {}
        }

        try:
            # ---------------- NAME ----------------
            try:
                name_elem = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "pdp-e-i-head")))
                product["name"] = self.clean_text(name_elem.text)
            except:
                pass

            # ---------------- PRICE ----------------
            try:
                price_elem = driver.find_element(By.CLASS_NAME, "payBlkBig")
                product["price"] = self.clean_price(price_elem.text)
            except:
                product["price"] = None

            # ---------------- RATING ----------------
            try:
                rating_elem = driver.find_element(By.CLASS_NAME, "avrg-rating")
                product["rating"] = self.clean_rating(rating_elem.text)
            except:
                product["rating"] = None

            # ---------------- IMAGE ----------------
            try:
                img_elem = driver.find_element(By.CLASS_NAME, "cloudzoom")
                product["image"] = img_elem.get_attribute("src")
            except:
                product["image"] = ""

            # ---------------- SPECS ----------------
            specs = {}
            try:
                rows = driver.find_elements(By.XPATH, "//div[contains(@class,'detailssubbox')]//table//tr")
                for r in rows:
                    try:
                        key = r.find_element(By.TAG_NAME, "th").text.strip()
                        value = r.find_element(By.TAG_NAME, "td").text.strip()
                        if key and value:
                            specs[self.clean_text(key)] = self.clean_text(value)
                    except:
                        continue
            except:
                pass

            product["specs"] = specs
            return product if product["name"] else None
        finally:
            driver.quit()

    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        driver = self._init_driver(headless=False)
        search_url = f"{self.base_url}/search?keyword={query.replace(' ', '%20')}"
        driver.get(search_url)
        time.sleep(2)

        products = []
        seen = set()

        try:
            cards = driver.find_elements(By.CLASS_NAME, "product-tuple-listing")
            for card in cards:
                try:
                    url_elem = card.find_element(By.TAG_NAME, "a")
                    url = url_elem.get_attribute("href")
                    if not url or url in seen:
                        continue
                    seen.add(url)

                    # ---------------- NAME ----------------
                    try:
                        name = card.find_element(By.CLASS_NAME, "product-title")
                        name = self.clean_text(name.text)
                    except:
                        name = ""

                    # ---------------- PRICE ----------------
                    try:
                        price_elem = card.find_element(By.CLASS_NAME, "product-price")
                        price = self.clean_price(price_elem.text)
                    except:
                        price = None

                    # ---------------- IMAGE ----------------
                    try:
                        img_elem = card.find_element(By.TAG_NAME, "img")
                        image = img_elem.get_attribute("src")
                    except:
                        image = ""

                    products.append({
                        "site": "Snapdeal",
                        "url": url,
                        "name": name,
                        "price": price,
                        "rating": None,
                        "image": image,
                        "specs": {}
                    })

                    if len(products) >= max_results:
                        break
                except:
                    continue

            return products
        finally:
            driver.quit()
