# scraper.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def normalize_url(base_url: str, url: str) -> str:
    """
    Ensure that `url` is a full absolute URL.
    - If `url` starts with 'http://' or 'https://', returns as is.
    - If relative or missing scheme, returns an absolute URL joined with base_url.
    """
    if not url:
        return ""
    parsed = urlparse(url)
    if parsed.scheme in ['http', 'https']:
        return url
    return urljoin(base_url, url)

def find_logo(site_url):
    """
    Try to find a logo (favicon or <img> with 'logo' in alt/src/class).
    Returns the absolute URL of the logo if found, else None.
    """
    try:
        response = requests.get(site_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, "html.parser")

        # 1. favicon
        icon = soup.find("link", rel=lambda x: x and "icon" in x.lower())
        if icon and icon.get("href"):
            return urljoin(site_url, icon["href"])

        # 2. <img> tags with logo in class/src/alt
        for img in soup.find_all("img"):
            attrs = " ".join([img.get("src", ""), img.get("alt", ""), " ".join(img.get("class", []))])
            if "logo" in attrs.lower():
                return urljoin(site_url, img.get("src"))

        return None
    except Exception as e:
        print(f"[scraper] Error fetching logo from {site_url}: {e}")
        return None
