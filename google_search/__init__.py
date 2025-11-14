import os
from requests import get
import random

from utils import  settings

def get_useragent():
    return random.choice(_useragent_list)

_useragent_list = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:66.0) Gecko/20100101 Firefox/66.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36 Edg/111.0.1661.62',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/111.0'
]

class SearchResult:
    def __init__(self, url, title):
        self.url = url
        self.title = title

    def __repr__(self):
        return f"SearchResult(url={self.url}, title={self.title}"


async def search(term):
    """Search the Google search engine"""

    result_data = {"organic_links": []}

    result = get("https://customsearch.googleapis.com/customsearch/v1", params={
        "q": term,
        "cx": settings.search_engine_id,
        "key": settings.custom_search_api_key
    }, headers={
        "User-Agent": get_useragent(),
    }, timeout=10)

    results = result.json()
    
    links = []
    for items in results["items"]:
        result_data["organic_links"].append(SearchResult(items["link"], items["title"]))


    return result_data

