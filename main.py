import sys
import asyncio
from async_crawl import crawl_site_async
import time

async def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    if len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")
    
    start_time = time.perf_counter()
    page_data = await crawl_site_async(base_url)
    end_time = time.perf_counter()
    execution_time = end_time - start_time
    print(f"Program executed in {execution_time:.6f} seconds")
    print(f"Number of pages found: {len(page_data)}")
    for page in page_data.values():
        print(f"- {page['url']}: {len(page['outgoing_links'])} outgoing links")

    sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())

