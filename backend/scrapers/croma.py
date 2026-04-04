from scrapers.base_scraper import BaseScraper
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

class CromaScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.base_url = 'https://www.croma.com'

    # -------------------------------
    # Initialize Selenium driver
    # -------------------------------
    def _init_driver(self, headless=False):
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        return webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )

    # -------------------------------
    # Extract product from URL
    # -------------------------------
    def extract_product_from_url(self, url: str) -> Optional[Dict]:
        driver = self._init_driver(headless=False)
        driver.get(url)
        wait = WebDriverWait(driver, 10)

        # scroll down a bit to load dynamic content
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
        time.sleep(2)

        product = {
            'site': 'Croma',
            'url': url,
            'name': '',
            'price': None,
            'rating': None,
            'image': '',
            'specs': {}
        }

        try:
            # -------------------------------
            # PRODUCT NAME
            # -------------------------------
            try:
                elem = wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
                product['name'] = self.clean_text(elem.text)
            except:
                product['name'] = ""

            # -------------------------------
            # PRICE
            # -------------------------------
            try:
                price_elem = driver.find_element(By.CLASS_NAME, "pdp-product-price")
                product['price'] = (price_elem.text)
            except:
                product['price'] = None

            # -------------------------------
            # IMAGE
            # -------------------------------
            try:
                img_elem = driver.find_element(By.CLASS_NAME, "pdp__image")
                product['image'] = img_elem.get_attribute("src") or ""
            except:
                product['image'] = ""

            # -------------------------------
            # SPECS (TABLE + LIST fallback)
            # -------------------------------
            specs = {}

            # Try table rows (electronics)
            try:
                rows = driver.find_elements(By.XPATH, "//table//tr")
                for r in rows:
                    try:
                        key = r.find_element(By.XPATH, ".//th").text.strip()
                        value = r.find_element(By.XPATH, ".//td").text.strip()
                        if key and value:
                            specs[key] = value
                    except:
                        continue
            except:
                pass

            # Try list items (UL / LI)
            try:
                li_elems = driver.find_elements(By.XPATH, "//ul/li")
                for li in li_elems:
                    text = li.text.strip()
                    if ":" in text:
                        parts = text.split(":", 1)
                        key = parts[0].strip()
                        value = parts[1].strip()
                        specs[key] = value
            except:
                pass

            product["specs"] = specs

            return product if product['name'] else None

        finally:
            driver.quit()

    # -------------------------------
    # SEARCH PRODUCTS
    # -------------------------------
    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        driver = self._init_driver(headless=False)
        search_url = f"{self.base_url}/search?q={query.replace(' ', '+')}"
        driver.get(search_url)
        time.sleep(2)

        products = []
        seen = set()

        try:
            cards = driver.find_elements(By.XPATH, "//a[contains(@href,'/p/')]")
            for card in cards:
                try:
                    url = card.get_attribute("href")
                    if not url or url in seen:
                        continue
                    seen.add(url)

                    # Name
                    try:
                        name_elem = card.find_element(By.XPATH, ".//h2")
                        name = self.clean_text(name_elem.text)
                    except:
                        name = ""

                    # Price
                    try:
                        price_elem = card.find_element(By.CLASS_NAME, "product-price")
                        price = self.clean_price(price_elem.text)
                    except:
                        price = None

                    # Image
                    try:
                        img_elem = card.find_element(By.TAG_NAME, "img")
                        image = img_elem.get_attribute("src")
                    except:
                        image = ""

                    products.append({
                        "site": "Croma",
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
