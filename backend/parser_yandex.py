import asyncio
import random
import re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from ddgs import DDGS
from typing import List, Dict

# Ключевые слова под тату-тематику
KEYWORDS = [
    "тату", "татуировка", "пирсинг", "реализм", "графика", "орнамент",
    "черно-серое", "эскиз", "сеанс", "перекрытие", "лазер"
]

# Класс карточки на Яндекс.Картах (нужно проверить через F12)
CARD_CLASS = "related-product-view _size_normal"

async def human_delay(min_sec=2, max_sec=4):
    await asyncio.sleep(random.uniform(min_sec, max_sec))

async def parse_yandex_maps(query: str, region: str = "Москва", max_items: int = 10) -> List[Dict]:
    """
    Парсит Яндекс.Карты: ищет организации по запросу, заходит на страницы цен.
    """
    results = []
    urls_to_parse = []
    
    # 1. Ищем ссылки через DDGS
    search_query = f"site:yandex.ru/maps/org/ {query} {region}"
    try:
        with DDGS() as ddgs:
            search_results = list(ddgs.text(search_query, max_results=30))
        
        for res in search_results:
            link = res.get("href", "")
            if "yandex.ru/maps/org/" in link:
                clean_link = link.split("?")[0]
                if clean_link not in urls_to_parse:
                    urls_to_parse.append(clean_link)
    except Exception as e:
        print(f"DDGS error: {e}")
        return []
    
    print(f"[Yandex] Найдено ссылок: {len(urls_to_parse)}")
    
    # 2. Парсим каждую ссылку через Playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)  # headless=True для сервера
        page = await browser.new_page()
        
        for url in urls_to_parse[:max_items]:
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await human_delay(1, 2)
                
                html = await page.content()
                soup = BeautifulSoup(html, "html.parser")
                
                # Название организации
                name_tag = soup.find("h1")
                org_name = name_tag.text.strip() if name_tag else "Неизвестная студия"
                
                # Ищем ссылку на прайс
                price_url = None
                for a_tag in soup.find_all("a", href=True):
                    if "prices" in a_tag["href"]:
                        price_url = a_tag["href"]
                        break
                
                if not price_url:
                    continue
                
                full_price_url = f"https://yandex.ru{price_url}" if price_url.startswith("/") else price_url
                
                await page.goto(full_price_url, wait_until="domcontentloaded", timeout=30000)
                await human_delay(2, 3)
                
                html_prices = await page.content()
                soup_prices = BeautifulSoup(html_prices, "html.parser")
                
                # Парсим карточки услуг
                cards = soup_prices.find_all(class_=CARD_CLASS)
                
                for card in cards:
                    price_tag = card.find(string=lambda text: text and "₽" in text)
                    if not price_tag:
                        continue
                    
                    clean_price = re.sub(r'[^\d]', '', price_tag.strip())
                    
                    name_tag = card.find(["h3", "h4"])
                    service_name = name_tag.text.strip() if name_tag else ""
                    
                    if not service_name:
                        for tag in card.find_all(["span", "div"]):
                            text = tag.text.strip()
                            if text and "₽" not in text and not any(c.isdigit() for c in text):
                                service_name = text
                                break
                    
                    if not service_name:
                        continue
                    
                    # Фильтр по ключевым словам
                    if any(kw in service_name.lower() for kw in KEYWORDS):
                        results.append({
                            "title": f"{org_name} — {service_name}",
                            "price": clean_price,
                            "url": full_price_url,
                            "location": region,
                            "source": "yandex"
                        })
                        
            except Exception as e:
                print(f"[Yandex] Ошибка {url}: {e}")
                continue
        
        await browser.close()
    
    return results