from scrapers.base_scraper import BaseScraper
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

class AmazonScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.base_url = "https://www.amazon.in"

    def _init_driver(self, headless=False):
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-infobars")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-gpu")
        return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    def extract_product_from_url(self, url: str) -> Optional[Dict]:
        driver = self._init_driver(headless=False)
        driver.get(url)
        wait = WebDriverWait(driver, 10)
        time.sleep(2)

        product = {
            "site": "Amazon",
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
                name_elem = wait.until(EC.presence_of_element_located((By.ID, "productTitle")))
                product["name"] = self.clean_text(name_elem.text)
            except:
                pass

            # ---------------- PRICE ----------------
            price_selectors = ["priceblock_ourprice", "priceblock_dealprice", "corePrice_feature_div","a-price-whole"]
            for sel in price_selectors:
                try:
                    elem = driver.find_element(By.XPATH, "//span[@class='a-price-whole']/span")
                    if elem.text.strip():
                        product["price"] = self.clean_price(elem.text)
                        break
                except:
                    continue

            # ---------------- RATING ----------------
            try:
                rating_elem = driver.find_element(By.XPATH, "//span[@data-hook='rating-out-of-text']")
                product["rating"] = self.clean_rating(rating_elem.text)
            except:
                product["rating"] = None

            # ---------------- IMAGE ----------------
            try:
                img_elem = driver.find_element(By.ID, "landingImage")
                product["image"] = img_elem.get_attribute("src")
            except:
                try:
                    img_elem = driver.find_element(By.XPATH, "//img[@id='imgBlkFront']")
                    product["image"] = img_elem.get_attribute("src")
                except:
                    product["image"] = ""

            # ---------------- SPECS ----------------
            specs = {}
            try:
                rows = driver.find_elements(By.XPATH, "//table[@id='productDetails_techSpec_section_1']//tr")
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

            # Alternative specs section
            try:
                bullets = driver.find_elements(By.XPATH, "//div[@id='feature-bullets']//li")
                for idx, b in enumerate(bullets):
                    text = b.text.strip()
                    if text:
                        specs[f"feature_{idx+1}"] = text
            except:
                pass

            product["specs"] = specs
            return product if product["name"] else None
        finally:
            driver.quit()

    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        driver = self._init_driver(headless=False)
        search_url = f"{self.base_url}/s?k={query.replace(' ', '+')}"
        driver.get(search_url)
        time.sleep(2)

        products = []
        seen = set()

        try:
            cards = driver.find_elements(By.XPATH, "//div[contains(@class,'s-result-item')]//h2/a")
            for card in cards:
                try:
                    url = card.get_attribute("href")
                    if not url or url in seen:
                        continue
                    seen.add(url)

                    # ---------------- NAME ----------------
                    try:
                        name = self.clean_text(card.text)
                    except:
                        name = ""

                    # ---------------- PRICE ----------------
                    try:
                        parent = card.find_element(By.XPATH, "../../..")
                        price_elem = parent.find_element(By.XPATH, ".//span[contains(@class,'a-price-whole')]")
                        price = self.clean_price(price_elem.text)
                    except:
                        price = None

                    # ---------------- IMAGE ----------------
                    try:
                        img_elem = parent.find_element(By.TAG_NAME, "img")
                        image = img_elem.get_attribute("src")
                    except:
                        image = ""

                    products.append({
                        "site": "Amazon",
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
