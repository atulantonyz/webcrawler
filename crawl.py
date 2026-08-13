from urllib.parse import urlsplit

def normalize_url(url: str) -> str:
    o = urlsplit(url)
    return o.netloc+o.path.rstrip("/")


