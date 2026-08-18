import sys
import asyncio
from async_crawl import crawl_site_async
import time

async def main():
    args = sys.argv
    if len(args) < 4:
        print("Usage: python main.py <base_url> <max_concurrency> <max_pages>")
        sys.exit(1)
    if len(args) > 4:
        print("too many arguments provided")
        sys.exit(1)

    base_url = args[1]

    if not args[2].isdigit():
        print("max_concurrency must be an integer")
        sys.exit(1)
    if not args[3].isdigit():
        print("max_pages must be an integer")
        sys.exit(1)

    max_concurrency = int(args[2])
    max_pages = int(args[3])
    print(f"starting crawl of: {base_url}")
    
    start_time = time.perf_counter()
    page_data = await crawl_site_async(base_url, max_concurrency, max_pages)
    end_time = time.perf_counter()
    execution_time = end_time - start_time
    print(f"Program executed in {execution_time:.6f} seconds")
    print(f"Number of pages found: {len(page_data)}")
    for page in page_data.values():
        print(f"- {page['url']}: {len(page['outgoing_links'])} outgoing links")

    sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())

