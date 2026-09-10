import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urldefrag
import os

# Substring blocks (anywhere in the URL)
EXCLUDE_PATTERNS = ["cdn-cgi", "mailto:", "tel:", "#", "?"]

# Exact-path blocks. Matched against the normalised path, so a real page like
# /blogs/indexing-guide is NOT caught by "/index".
EXCLUDE_PATHS = {"/index", "/404", "/401", "/style-guide"}

# File extensions that are assets, not pages
EXCLUDE_EXT = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".svg",
               ".css", ".js", ".zip", ".mp4", ".webm", ".ico", ".txt", ".xml")


def norm_path(url):
    p = urlparse(url).path or "/"
    if len(p) > 1 and p.endswith("/"):
        p = p[:-1]
    return p or "/"


def is_valid_url(url, base_url):
    """Same domain, not an asset, not an excluded pattern or path."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    if parsed.netloc and parsed.netloc != urlparse(base_url).netloc:
        return False
    if any(pattern in url for pattern in EXCLUDE_PATTERNS):
        return False
    if norm_path(url) in EXCLUDE_PATHS:
        return False
    if parsed.path.lower().endswith(EXCLUDE_EXT):
        return False
    return True


def crawl_website(base_url):
    """Breadth-first crawl using a queue (recursion overflows on large sites)."""
    start = urldefrag(base_url)[0]
    visited = set()
    seen = {norm_path(start)}
    queue = [start]

    while queue:
        url = queue.pop(0)
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
        except Exception as e:
            print(f"Failed to crawl {url}: {e}")
            continue

        visited.add(url)
        if len(visited) % 25 == 0:
            print(f"  ...{len(visited)} pages")

        soup = BeautifulSoup(response.text, "html.parser")
        for link in soup.find_all("a", href=True):
            full_url = urldefrag(urljoin(base_url, link["href"]))[0]
            if not is_valid_url(full_url, base_url):
                continue
            key = norm_path(full_url)
            if key not in seen:
                seen.add(key)
                queue.append(full_url)

    return visited


def generate_sitemap(base_url, output_file="sitemap.xml"):
    print("Starting to crawl the website...")
    visited_urls = crawl_website(base_url)

    print(f"\nGenerating sitemap with {len(visited_urls)} URLs...")
    with open(output_file, "w", encoding="utf-8") as file:
        file.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        file.write('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for url in sorted(visited_urls):
            file.write(f"  <url>\n")
            file.write(f"    <loc>{url}</loc>\n")
            file.write(f"  </url>\n")
        file.write("</urlset>")
    print(f"Sitemap generated: {os.path.abspath(output_file)}")


if __name__ == "__main__":
    start_url = "https://doc-transport.webflow.io/"  # Replace with your website URL
    generate_sitemap(start_url)
