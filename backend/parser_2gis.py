import asyncio
import random
import re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from typing import List, Dict

KEYWORDS = [
    "тату", "татуировка", "пирсинг", "реализм", "графика", "орнамент",
    "черно-серое", "эскиз", "сеанс", "перекрытие"
]

async def human_delay(min_sec=2, max_sec=4):
    await asyncio.sleep(random.uniform(min_sec, max_sec))

async def parse_2gis(query: str, region: str = "Москва", max_items: int = 10) -> List[Dict]:
    """
    Парсит 2ГИС: ищет организации по запросу, собирает названия и адреса.
    """
    results = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Формируем URL поиска 2ГИС
        search_url = f"https://2gis.ru/search/{query}%20{region}"
        
        try:
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            await human_delay(2, 3)
            
            html = await page.content()
            soup = BeautifulSoup(html, "html.parser")
            
            # 2ГИС использует разные классы, ищем карточки организаций
            # Обычно это ссылки с /firm/ в href
            firm_links = soup.find_all("a", href=re.compile(r"/firm/"))
            
            seen = set()
            for link in firm_links[:max_items * 2]:
                href = link.get("href", "")
                if href in seen:
                    continue
                seen.add(href)
                
                title = link.get_text(strip=True)
                if not title or len(title) < 3:
                    continue
                
                full_url = f"https://2gis.ru{href}" if href.startswith("/") else href
                
                results.append({
                    "title": title,
                    "price": "не указана",  # 2ГИС не всегда показывает цены в поиске
                    "url": full_url,
                    "location": region,
                    "source": "2gis"
                })
                
                if len(results) >= max_items:
                    break
                    
        except Exception as e:
            print(f"[2GIS] Ошибка: {e}")
        
        await browser.close()
    
    return results