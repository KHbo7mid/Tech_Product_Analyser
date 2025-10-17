import asyncio
import re
from typing import List, Dict
from tqdm import tqdm
from fake_useragent import UserAgent
from playwright.async_api import async_playwright
from src.config import TUNISIAN_ECOMMERCE_SITE, PRODUCT_SPECS_MAPPING


class TunisianScraper:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.ua = UserAgent()
        self.timeout = 30000  # 30s

    async def search_products(self, product_name: str, sites: List[str] = None, max_results_per_site: int = 10) -> List[Dict]:
        """Search for products across multiple Tunisian e-commerce sites"""
        if sites is None:
            sites = list(TUNISIAN_ECOMMERCE_SITE.keys())

        all_products = []

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage'
                ]
            )

            context = await browser.new_context(
                user_agent=self.ua.random,
            )

            try:
                for site_key in tqdm(sites, desc="Scraping sites"):
                    if site_key not in TUNISIAN_ECOMMERCE_SITE:
                        continue

                    site_config = TUNISIAN_ECOMMERCE_SITE[site_key]
                    print(f"🔍 Searching {site_config['name']} for '{product_name}'...")

                    try:
                        products = await self._scrape_site(context, site_config, product_name, max_results_per_site)
                        all_products.extend(products)
                        await asyncio.sleep(2)  # polite delay between sites
                    except Exception as e:
                        print(f"❌ Error scraping {site_config['name']}: {e}")
                        continue

            finally:
                await browser.close()

        return all_products

    async def _scrape_site(self, context, site_config: Dict, product_name: str, max_results: int = 10) -> List[Dict]:
        """Scrape products from a specific e-commerce site"""
        page = await context.new_page()
        products = []

        try:
            search_url = site_config['search_url']+product_name.replace(' ', '+')
            await page.goto(search_url, timeout=self.timeout, wait_until='load')

            await page.wait_for_selector(site_config['selectors']['product'], timeout=self.timeout)
            product_elements = await page.query_selector_all(site_config['selectors']['product'])

            for element in product_elements[:max_results]:
                try:
                    data = await self._extract_product_data(context, element, site_config)
                    if data and data.get('title'):
                        data['site'] = site_config['name']
                        data['site_url'] = site_config['base_url']
                        products.append(data)
                except Exception as e:
                    print(f"⚠️ Error extracting product: {e}")
                    continue

        except Exception as e:
            print(f"❌ Error scraping site {site_config['name']}: {e}")

        finally:
            await page.close()

        return products

    async def _extract_product_data(self, context, element, site_config: Dict) -> Dict:
        """Extract product details from a product card"""
        selectors = site_config['selectors']
        data = {}
        desc_text = ""

        try:
            # Title
            title_el = await element.query_selector(selectors['title'])
            if title_el:
                title_text = (await title_el.text_content()) or "N/A"
                data['title'] = title_text.strip()

                # URL
                href = await title_el.get_attribute('href')
                if href:
                    data['url'] = href if href.startswith('http') else site_config['base_url'] + href

            # Price
            price_el = await element.query_selector(selectors['price'])
            if price_el:
                price_text = (await price_el.text_content()) or ""
                data['price'] = self.clean_price(price_text)

            # Image
            image_el = await element.query_selector(selectors['image'])
            if image_el:
                img_src = await image_el.get_attribute('src')
                if img_src:
                    data['image'] = img_src if img_src.startswith('http') else site_config['base_url'] + img_src

            # Description (try from card first)
            description_el = await element.query_selector(selectors.get('description', ''))
            if description_el:
                desc_text = ((await description_el.inner_text()) or "").strip()

            # If no description found, go to product page
            if not desc_text and data.get('url'):
                try:
                    detail_page = await context.new_page()
                    await detail_page.goto(data['url'], timeout=self.timeout, wait_until='load')
                    desc_el = await detail_page.query_selector(selectors.get('description', ''))
                    if desc_el:
                        desc_text = ((await desc_el.inner_text()) or "").strip()
                    await detail_page.close()
                except Exception as e:
                    print(f"⚠️ Error fetching description from detail page: {str(e)}")

            # Clean description
            data['description'] = re.sub(r'\s+', ' ', desc_text.replace('\xa0', ' ')).strip()

            # Extract specifications only if description exists
            if desc_text:
                data['specifications'] = self._extract_specifications(desc_text)

        except Exception as e:
            print(f"❌ Error in extract_product_data: {str(e)}")

        return data

    def _extract_specifications(self, description: str) -> Dict:
        """Extract product specifications from description"""
        specs = {}
        text_lower = description.lower()

        for category, keywords in PRODUCT_SPECS_MAPPING.items():
            for keyword in keywords:
                if keyword in text_lower:
                    for line in description.split('\n'):
                        if keyword in line.lower():
                            specs[category] = line.strip()
                            break
                    break

        return specs

    def clean_price(self, price_text: str) -> float:
        """Clean price string into float"""
        if not price_text:
            return 0.0

        cleaned = re.sub(r'[^\d,.]', '', price_text)
        try:
            if ',' in cleaned and '.' in cleaned:
                cleaned = cleaned.replace(',', '')
            elif ',' in cleaned:
                cleaned = cleaned.replace(',', '.')
            return float(cleaned)
        except:
            return 0.0

    

class SyncTunisianScraper:
    def __init__(self,headless: bool =True):
        self.scraper= TunisianScraper(headless=headless)
        
    def search_products(self,product_name: str,sites: List[str]=None, max_results_per_site: int=10) -> List[Dict]:
        try:
            loop =asyncio.ProactorEventLoop()
            asyncio.set_event_loop(loop)
            
            products=loop.run_until_complete(
                self.scraper.search_products(
                    product_name,
                    sites=sites,
                    max_results_per_site=max_results_per_site
                )
            )
            return products
        except Exception as e:
            print(f"Error in synchronous wrapper: {e}")
            return []
        finally:
            if loop:
                loop.close()


