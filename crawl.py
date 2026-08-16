from urllib.parse import urlsplit,urljoin
from bs4 import BeautifulSoup, Tag

from typing import TypedDict,Union
import requests


class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]

def normalize_url(url: str) -> str:
    o = urlsplit(url)
    return o.netloc+o.path.rstrip("/")

def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    h_tag = soup.find('h1') or soup.find('h2')
    return h_tag.get_text(strip=True) if isinstance(h_tag, Tag) else ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    main_tag = soup.find('main')
    first_p = None
    if isinstance(main_tag, Tag):
        first_p = main_tag.find('p')
    if not first_p:
        first_p = soup.find('p')
    return first_p.get_text(strip=True) if isinstance(first_p, Tag) else ""

def get_urls_from_html(html: str, base_url: str) -> list[str]:
    res = []
    soup = BeautifulSoup(html, 'html.parser')
    anchors = soup.find_all('a')

    for anchor in anchors:
        if not isinstance(anchor, Tag):
            continue
        href = anchor.get('href')
        if isinstance(href,str) and href:
            try:
                absolute_url = urljoin(base_url, href)
                res.append(absolute_url)
            except Exception as e:
                print(f"{str(e)}: {href}")
    return res

def get_images_from_html(html, base_url):
    image_urls = []
    soup = BeautifulSoup(html, 'html.parser')
    images = soup.find_all('img')
    for img in images:
        if not isinstance(img, Tag):
            continue
        src = img.get('src')
        if isinstance(src,str) and src:
            try:
                absolute_url = urljoin(base_url, src)
                image_urls.append(absolute_url)
            except Exception as e:
                print(f"{str(e)}: {src}")
    return image_urls

def extract_page_data(html: str, page_url: str) -> PageData:
    heading = get_heading_from_html(html)
    first_paragraph = get_first_paragraph_from_html(html)
    outgoing_links = get_urls_from_html(html, page_url)
    image_urls = get_images_from_html(html, page_url)
    return {
            "url" : page_url,
            "heading" : heading,
            "first_paragraph" : first_paragraph,
            "outgoing_links" : outgoing_links,
            "image_urls" : image_urls
    }

def get_html(url: str) -> str:    
    try:
        response = requests.get(url, headers={"User-agent": "BootCrawler/1.0"})
    except Exception as e:
        raise Exception(f"network error while fetching {url}: {e}")
    if response.status_code > 399:
        raise Exception(f"got HTTP error: {response.status_code} {response.reason}")
    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type:
        raise Exception(f"got not-HTML response: {content_type}")

    return response.text

def crawl_page(base_url: str,
               current_url: Union[str, None] = None,
               page_data: Union[dict[str, PageData],None] = None,
               ) -> dict[str, PageData]:
    if current_url is None:
        current_url = base_url
    if page_data is None:
        page_data = {}

    base_url_obj = urlsplit(base_url)
    current_url_obj = urlsplit(current_url)
    if current_url_obj.netloc != base_url_obj.netloc:
        return page_data

    normalized_url = normalize_url(current_url)

    if normalized_url in page_data:
        return page_data

    print(f"crawling {current_url}")
    html = safe_get_html(current_url)
    if html is None:
        return page_data

    page_info = extract_page_data(html, current_url)
    page_data[normalized_url] = page_info

    next_urls = get_urls_from_html(html, base_url)
    for url in next_urls:
        page_data = crawl_page(base_url, url, page_data)

    return page_data

def safe_get_html(url: str) -> Union[str,None]:
    try:
        return get_html(url)
    except Exception as e:
        print(f"{e}")
        return None
    
    

