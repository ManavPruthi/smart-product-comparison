from scrapers.base_scraper import BaseScraper
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time


class FlipkartScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.base_url = 'https://www.flipkart.com'

    # ----------------------------------------------------
    # Init driver
    # ----------------------------------------------------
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

    # ----------------------------------------------------
    # Extract product from URL 
    # ----------------------------------------------------
    def extract_product_from_url(self, url: str) -> Optional[Dict]:
        driver = self._init_driver(headless=False)
        driver.get(url)
        wait = WebDriverWait(driver, 1)

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
        time.sleep(1)

        product = {
            'site': 'Flipkart',
            'url': url,
            'name': '',
            'price': None,
            'rating': None,
            'image': '',
            'specs': {}
        }

        try:
            # ---------------------------
            # NAME (More robust selector)
            # ---------------------------
            name_selectors = [
                "VU-ZEz",
                "B_NuCI",         # old Flipkart name class
                "aMaAEs",
                "LMizgS"         # current
            ]

            for sel in name_selectors:
                try:
                    elem = wait.until(EC.presence_of_element_located((By.CLASS_NAME, sel)))
                    product['name'] = self.clean_text(elem.text)
                    if product['name']:
                        break
                except:
                    continue

            # ---------------------------
            # PRICE (multiple selectors)
            # ---------------------------
            price_selectors = [
                "Nx9bqj", "CxhGGd",
                "hZ3P6w","bnqy13"          # current
                "_30jeq3",               # common
                "_16Jk6d"
            ]

            for sel in price_selectors:
                try:
                    elem = driver.find_element(By.XPATH, ".//div[contains(@class,'hZ3P6w bnqy13')]")
                    if elem.text.strip():
                        product['price'] = self.clean_price(elem.text)
                        break
                except:
                    continue

            # ---------------------------
            # RATING
            # ---------------------------
            rating_selectors = ["XQDdHH", "_3LWZlK", "MKiFS6"]

            for sel in rating_selectors:
                try:
                    elem = driver.find_element(By.CLASS_NAME, sel)
                    if elem.text.strip():
                        product['rating'] = self.clean_rating(elem.text)
                        break
                except:
                    continue

            # ---------------------------
            # IMAGE
            # ---------------------------
            image_selectors =[
                "UCc1lI", "xD43kG", "GgrFN0",
                "DByuf4", "IZexXJ", "jLEJ7H", 
                "_396cs4", "_2r_T1I",
                "MZeksS", "I5YBTD"
            ]
            for sel in image_selectors:
                try: 
                    img_elem = driver.find_element(By.CLASS_NAME, sel) 
                    src = img_elem.get_attribute("src") or img_elem.get_attribute("data-src") 
                    if src: 
                        product['image'] = src 
                        break 
                except: 
                    continue

            # ---------------------------
            # SPECS 
            # ---------------------------
            specs = {}

            # Method 1: Table specs (electronics)
            #rows = driver.find_elements(By.XPATH, "//tr")
            #for r in rows:
                #try:
                    #key = r.find_element(By.TAG_NAME, "td").text.strip()
                    #value = r.find_elements(By.TAG_NAME, "td")[1].text.strip()
                    #if key and value:
                        #specs[self.clean_text(key)] = self.clean_text(value)
                #except:
                    #pass

            # Method 2: Bullet-point specs (clothes, fashion)
            bullets = driver.find_elements(By.CLASS_NAME, "LS5qY1")
            for b in bullets:
                if ":" in b.text:
                    parts = b.text.split(":")
                    key = parts[0].strip()
                    value = parts[1].strip()
                    specs[key] = value
                else:
                    # simple bullet
                    key = f"spec_{len(specs)+1}"
                    specs[key] = b.text.strip()

            # Fallback: try list items
            li_elems = driver.find_elements(By.TAG_NAME, "li")
            for li in li_elems:
                if ":" in li.text:
                    key, value = li.text.split(":", 1)
                    specs[key.strip()] = value.strip()

            product["specs"] = specs

            return product if product['name'] else None

        finally:
            driver.quit()

    # ----------------------------------------------------
    # SEARCH PRODUCT (supports electronics + clothing)
    # ----------------------------------------------------
    def search_product(self, query: str, max_results: int = 8) -> List[Dict]:
        driver = self._init_driver(headless=False)
        search_url = f"{self.base_url}/search?q={query.replace(' ', '+')}"
        driver.get(search_url)
        time.sleep(2)

        products = []
        seen = set()

        try:
            # Grab all product containers (divs with products)
            cards = driver.find_elements(By.XPATH, "//div[contains(@class,'nZIRY7')]")

            for card in cards:
                try:
                    # Try to get the product URL
                    try:
                        url_elem = card.find_element(By.XPATH, ".//a[contains(@href,'/p/')]")
                        url = url_elem.get_attribute("href")
                        if not url or url in seen:
                            continue
                        seen.add(url)
                    except:
                        continue

                    # ---------------- NAME ----------------
                    name = ""
                    try:
                        name_elem = card.find_element(By.XPATH, ".//div[contains(@class,'RG5Slk')]")  # electronics
                        name = self.clean_text(name_elem.text)
                    except:
                        try:
                            name_elem = card.find_element(By.XPATH, ".//a[contains(@class,'atJtCj')]")  # clothing/fashion
                            name = self.clean_text(name_elem.text)
                        except:
                            name = ""

                    # ---------------- PRICE ----------------
                    price = None
                    try:
                        price_elem = card.find_element(By.XPATH, ".//div[contains(@class,'hZ3P6w DeU9vF')]")  # electronics
                        price = self.clean_price(price_elem.text)
                    except:
                        try:
                            price_elem = card.find_element(By.XPATH, ".//div[contains(@class,'hZ3P6w')]")  # fashion
                            price = self.clean_price(price_elem.text)
                        except:
                            price = None

                    # ---------------- RATING ----------------
                    rating = None
                    try:
                        rating_elem = card.find_element(By.XPATH, ".//div[contains(@class,'MKiFS6')]")  # electronics
                        rating = self.clean_rating(rating_elem.text)
                    except:
                        try:
                            rating_elem = card.find_element(By.XPATH, ".//div[contains(@class,'_1lRcqv')]")  # fashion
                            rating = self.clean_rating(rating_elem.text)
                        except:
                            rating = None

                    # ---------------- IMAGE ----------------
                    image = ""
                    try:
                        img_elem = card.find_element(By.TAG_NAME, "img")
                        image = img_elem.get_attribute("src") or img_elem.get_attribute("data-src")
                    except:
                        image = ""

                    # ---------------- SPECS ----------------
                    specs = {}
                    try:
                        bullets1 = card.find_elements(By.CLASS_NAME, "g_3iVf")
                        bullets2 = card.find_elements(By.CLASS_NAME, "DTBslk")

                        bullets = bullets1 + bullets2             # fashion bullet points
                        
                        for b in bullets:
                            if ":" in b.text:
                                key, value = b.text.split(":", 1)
                                specs[key.strip()] = value.strip()
                            else:
                                key = f"spec_{len(specs)+1}"
                                specs[key] = b.text.strip()
                    except:
                        pass

                    products.append({
                        "site": "Flipkart",
                        "url": url,
                        "name": name,
                        "price": price,
                        "rating": rating,
                        "image": image,
                        "specs": specs
                    })

                    if len(products) >= max_results:
                        break

                except:
                    continue

            return products

        finally:
            driver.quit()
