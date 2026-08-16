import sys
from crawl import crawl_page

def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    if len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")
    page_data = {}
    try:
        crawl_page(base_url,base_url,page_data)
    except Exception as e:
        print(f"Error while crawling {base_url}: {str(e)}")
        sys.exit(1)

    print(f"Number of pages found: {len(page_data)}")
    for page in page_data:
        print(f"page url: {page}")
        print(page_data[page])
        print()


    sys.exit(0)


if __name__ == "__main__":
    main()
