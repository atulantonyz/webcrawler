import asyncio
import aiohttp
from typing import Union
from urllib.parse import urlsplit

from crawl import (
    normalize_url,
    PageData,
    extract_page_data,
    get_urls_from_html,
)

class AsyncCrawler:
    def __init__(self, base_url: str, max_concurrency: int, max_pages: int ) -> None:
        self.base_url:str = base_url
        self.base_domain:str = urlsplit(base_url).netloc
        self.page_data: dict[str,PageData] = {}
        self.lock = asyncio.Lock()
        self.max_concurrency: int = max_concurrency
        self.max_pages: int = max_pages
        self.should_stop = False
        self.all_tasks: set[asyncio.Task[None]] = set()
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session: Union[aiohttp.ClientSession,None] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self


    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session is not None:
            await self.session.close()

    async def add_page_visit(self, normalized_url) -> bool:
        async with self.lock:
            if self.should_stop:
                return False
            if len(self.page_data) == self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl")
                for task in self.all_tasks:
                    task.cancel()
                return False
            return normalized_url not in self.page_data

    async def get_html(self, url) -> Union[str,None]:
        if self.session is None:
            return None
        try:
            async with self.session.get(
                url, headers={"User-Agent": "BootCrawler/1.0"}
            ) as response:
                if response.status > 399:
                    print(f"Error: HTTP {response.status} for {url}")
                    return None
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    print(f"Error: Non-HTML content {content_type} for {url}")
                    return None

                return await response.text()
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    async def crawl_page(self,
               current_url: str,
               ) -> None:
        if self.should_stop:
            return
        current_url_obj = urlsplit(current_url)
        if current_url_obj.netloc != self.base_domain:
            return 

        normalized_url = normalize_url(current_url)

        is_new = await self.add_page_visit(normalized_url)
        if not is_new:
            return 


        async with self.semaphore:
            print(f"Crawling {current_url} (Active: {self.max_concurrency - self.semaphore._value})")
            html = await self.get_html(current_url)
            if html is None:
                return
            page_info = extract_page_data(html, current_url)
            async with self.lock:
                self.page_data[normalized_url] = page_info

            next_urls = get_urls_from_html(html, current_url)
        tasks: list[asyncio.Task[None]]  = []
        for url in next_urls:
            task = asyncio.create_task(self.crawl_page(url))
            self.all_tasks.add(task)
            task.add_done_callback(self.all_tasks.discard)
            tasks.append(task)

        await asyncio.gather(*tasks, return_exceptions=True)

    async def crawl(self) -> dict[str,PageData]:
        await self.crawl_page(self.base_url)
        return self.page_data

async def crawl_site_async(base_url: str, max_concurrency: int, max_pages: int) -> dict[str,PageData]:
    crawler = AsyncCrawler(base_url, max_concurrency, max_pages)
    async with crawler:
        page_data = await crawler.crawl()
    return page_data

