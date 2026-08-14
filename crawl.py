from urllib.parse import urlsplit
from bs4 import BeautifulSoup, Tag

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




