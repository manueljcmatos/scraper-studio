import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
import time
from urllib.parse import urljoin
from dataclasses import dataclass


@dataclass
class SelectorConfig:
    """Configuration for a single data selector."""
    name: str
    selector: str
    type: str = "css"            # css or xpath
    attribute: Optional[str] = None   # text, href, src, html, or any attribute
    multiple: bool = True


class Scraper:
    """Core web scraping engine with retry logic, pagination, and proxy support."""

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 ScraperStudio/1.0"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)

    def scrape(
        self,
        url: str,
        selectors: List[Dict],
        **options,
    ) -> List[Dict[str, Any]]:
        """
        Scrape data from a URL using provided selectors.

        Args:
            url: Target URL to scrape.
            selectors: List of selector dicts with keys: name, selector, attribute.
            **options: delay, max_pages, pagination_selector, proxy, timeout.

        Returns:
            List of dicts, one per extracted row.
        """
        delay = options.get("delay", 1)
        max_pages = min(options.get("max_pages", 1), 50)  # safety cap
        pagination_selector = options.get("pagination_selector")
        proxy = options.get("proxy")
        timeout = options.get("timeout", 15)

        if proxy:
            self.session.proxies = {"http": proxy, "https": proxy}

        all_data: List[Dict[str, Any]] = []
        current_url = url
        visited = set()

        for page in range(max_pages):
            if current_url in visited:
                break
            visited.add(current_url)

            html = self._fetch(current_url, timeout=timeout)
            soup = BeautifulSoup(html, "html.parser")
            page_data = self._extract(soup, selectors, current_url)
            all_data.extend(page_data)

            # Handle pagination
            if pagination_selector and page < max_pages - 1:
                next_link = soup.select_one(pagination_selector)
                if next_link and next_link.get("href"):
                    current_url = urljoin(url, next_link["href"])
                    time.sleep(delay)
                else:
                    break
            else:
                break

        return all_data

    def preview(
        self,
        url: str,
        selector: str,
        selector_type: str = "css",
    ) -> List[Dict[str, str]]:
        """
        Preview what a selector matches on a page.

        Returns up to 20 matching elements with their text, outer HTML snippet, and tag name.
        """
        html = self._fetch(url)
        soup = BeautifulSoup(html, "html.parser")

        if selector_type == "css":
            elements = soup.select(selector)
        else:
            # lxml xpath fallback
            try:
                from lxml import etree

                tree = etree.HTML(html)
                lxml_els = tree.xpath(selector)
                # Convert back to text snippets
                return [
                    {
                        "text": (el.text or "")[:200],
                        "html": etree.tostring(el, encoding="unicode")[:500],
                        "tag": el.tag,
                    }
                    for el in lxml_els[:20]
                ]
            except Exception:
                elements = soup.select(selector)

        return [
            {
                "text": el.get_text(strip=True)[:200],
                "html": str(el)[:500],
                "tag": el.name,
            }
            for el in elements[:20]
        ]

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _fetch(self, url: str, timeout: int = 15) -> str:
        """Fetch a URL with exponential-backoff retry (up to 3 attempts)."""
        last_error = None
        for attempt in range(3):
            try:
                response = self.session.get(url, timeout=timeout)
                response.raise_for_status()
                return response.text
            except requests.RequestException as exc:
                last_error = exc
                if attempt < 2:
                    time.sleep(2 ** attempt)

        raise RuntimeError(f"Failed to fetch {url} after 3 attempts: {last_error}")

    def _extract(
        self,
        soup: BeautifulSoup,
        selectors: List[Dict],
        base_url: str,
    ) -> List[Dict[str, Any]]:
        """
        Extract structured data from a parsed page.

        Strategy:
        - Use the first selector to find the repeating row elements.
        - For each row, resolve every subsequent selector relative to that row.
        """
        if not selectors:
            return []

        first_sel = selectors[0]
        row_elements = soup.select(first_sel.get("selector", ""))

        results: List[Dict[str, Any]] = []
        for row_el in row_elements:
            row: Dict[str, Any] = {}
            for sel in selectors:
                name = sel.get("name", "field")
                css = sel.get("selector", "")
                attr = sel.get("attribute", "text")

                # If this selector is the same as the row selector, use the row directly
                if css == first_sel.get("selector"):
                    target = row_el
                else:
                    target = row_el.select_one(css)

                if target is None:
                    row[name] = ""
                    continue

                if attr == "text":
                    row[name] = target.get_text(strip=True)
                elif attr == "html":
                    row[name] = str(target)
                else:
                    value = target.get(attr, "")
                    if attr in ("href", "src") and value:
                        value = urljoin(base_url, value)
                    row[name] = value

            # Only keep rows that contain at least one non-empty value
            if any(v for v in row.values()):
                results.append(row)

        return results
