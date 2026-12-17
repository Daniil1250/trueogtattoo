from typing import List, Dict
from parser_yandex import parse_yandex_maps
from parser_2gis import parse_2gis

async def parse_source(source: str, query: str, region: str = "Москва", max_items: int = 10) -> List[Dict]:
    """
    Диспетчер: выбирает парсер по источнику.
    Возвращает список: {title, price, url, location, source}
    """
    if source == "yandex":
        return await parse_yandex_maps(query, region, max_items)
    elif source == "2gis":
        return await parse_2gis(query, region, max_items)
    else:
        return []