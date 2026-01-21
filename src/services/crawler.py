"""Web crawler service."""
import httpx
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
from src.core.config import settings
from tenacity import retry, stop_after_attempt, wait_exponential


class WebCrawler:
    """Service for crawling and parsing web content."""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=settings.request_timeout,
            follow_redirects=True,
            headers={"User-Agent": settings.user_agent},
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def fetch_page(self, url: str) -> str:
        """Fetch HTML content from a URL."""
        response = await self.client.get(url)
        response.raise_for_status()
        return response.text

    async def parse_page(self, html: str) -> Dict[str, any]:
        """Parse HTML and extract useful content."""
        soup = BeautifulSoup(html, "lxml")

        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer"]):
            script.decompose()

        # Extract metadata
        title = soup.find("title").text if soup.find("title") else ""
        meta_desc = ""
        meta_tag = soup.find("meta", attrs={"name": "description"})
        if meta_tag and meta_tag.get("content"):
            meta_desc = meta_tag["content"]

        # Extract main content
        main_content = ""
        main = soup.find("main") or soup.find("article") or soup.find("body")
        if main:
            main_content = main.get_text(separator="\n", strip=True)

        # Extract headings
        headings = [h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3"])]

        # Extract FAQs
        faqs = self._extract_faqs(soup)

        # Extract product info
        products = self._extract_products(soup)

        return {
            "title": title,
            "meta_description": meta_desc,
            "headings": headings,
            "content": main_content[:5000],  # Limit content
            "faqs": faqs,
            "products": products,
        }

    def _extract_faqs(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract FAQ sections."""
        faqs = []

        # Look for schema.org FAQPage markup
        faq_schema = soup.find("script", type="application/ld+json")
        if faq_schema:
            try:
                import json
                data = json.loads(faq_schema.string)
                if isinstance(data, dict) and data.get("@type") == "FAQPage":
                    for item in data.get("mainEntity", []):
                        faqs.append({
                            "question": item.get("name", ""),
                            "answer": item.get("acceptedAnswer", {}).get("text", "")
                        })
            except:
                pass

        # Look for common FAQ patterns
        faq_sections = soup.find_all(["div", "section"], class_=lambda x: x and "faq" in x.lower())
        for section in faq_sections:
            questions = section.find_all(["dt", "h3", "h4"])
            for q in questions:
                answer = q.find_next_sibling()
                if answer:
                    faqs.append({
                        "question": q.get_text(strip=True),
                        "answer": answer.get_text(strip=True)[:500]
                    })

        return faqs[:10]

    def _extract_products(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract product information."""
        products = []

        # Look for schema.org Product markup
        product_schemas = soup.find_all("script", type="application/ld+json")
        for schema in product_schemas:
            try:
                import json
                data = json.loads(schema.string)
                if isinstance(data, dict) and data.get("@type") == "Product":
                    products.append({
                        "name": data.get("name", ""),
                        "description": data.get("description", ""),
                        "price": str(data.get("offers", {}).get("price", "")),
                        "rating": str(data.get("aggregateRating", {}).get("ratingValue", ""))
                    })
            except:
                pass

        # Look for common product patterns
        product_items = soup.find_all(["div", "article"], class_=lambda x: x and "product" in x.lower())
        for item in product_items[:10]:
            name_tag = item.find(["h2", "h3", "a"])
            desc_tag = item.find(["p", "div"], class_=lambda x: x and "desc" in x.lower())

            if name_tag:
                products.append({
                    "name": name_tag.get_text(strip=True),
                    "description": desc_tag.get_text(strip=True)[:300] if desc_tag else "",
                    "price": "",
                    "rating": ""
                })

        return products[:20]

    async def crawl_site(self, base_url: str, max_pages: int = 10) -> List[Dict]:
        """Crawl multiple pages from a site."""
        crawled_data = []

        try:
            html = await self.fetch_page(base_url)
            data = await self.parse_page(html)
            data["url"] = base_url
            crawled_data.append(data)
        except Exception as e:
            print(f"Error crawling {base_url}: {e}")

        return crawled_data

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


crawler = WebCrawler()
