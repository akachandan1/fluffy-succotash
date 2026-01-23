"""Citation Tracking Service - Track AI source citations."""
import re
from typing import List, Dict
from src.core.models import (
    CitationSource,
    CitationAnalysis,
    BrandInput,
)
from src.services.llm_service import llm_service
from src.services.crawler import crawler


class CitationTracker:
    """Tracks citations and source attributions in AI responses."""

    def __init__(self):
        self.llm = llm_service
        self.crawler = crawler

    async def analyze_citations(
        self, brand_input: BrandInput, ai_responses: List[Dict]
    ) -> CitationAnalysis:
        """Analyze citations across AI responses."""
        all_citations = []
        cited_urls = set()

        for response_data in ai_responses:
            response_text = response_data.get("response", "")
            citations = self._extract_citations(response_text)

            for citation in citations:
                # Check if citation matches brand domain
                if self._is_brand_url(citation["url"], str(brand_input.website_url)):
                    all_citations.append(citation)
                    cited_urls.add(citation["url"])

        # Get all brand pages
        site_pages = await self._get_site_pages(str(brand_input.website_url))
        uncited_pages = [p for p in site_pages if p not in cited_urls]

        # Calculate quality score
        quality_score = self._calculate_citation_quality(all_citations)

        # Get recommendations
        recommendations = self._generate_recommendations(
            all_citations, uncited_pages, brand_input
        )

        # Build citation sources
        citation_sources = []
        for i, cit in enumerate(all_citations, 1):
            citation_sources.append(
                CitationSource(
                    url=cit["url"],
                    position=i,
                    context=cit["context"],
                    is_primary=cit.get("is_primary", False),
                    sentiment=cit.get("sentiment", "neutral"),
                    page_title=cit.get("page_title"),
                )
            )

        return CitationAnalysis(
            brand_name=brand_input.brand_name,
            total_citations=len(all_citations),
            cited_urls=citation_sources,
            uncited_pages=uncited_pages[:10],
            citation_quality_score=quality_score,
            competitor_comparison={},
            recommendations=recommendations,
        )

    def _extract_citations(self, response_text: str) -> List[Dict]:
        """Extract citations from AI response text."""
        citations = []

        # Pattern 1: Markdown style [text](url)
        markdown_pattern = r'\[([^\]]+)\]\((https?://[^\)]+)\)'
        markdown_matches = re.finditer(markdown_pattern, response_text)
        for match in markdown_matches:
            text, url = match.groups()
            context = self._get_context(response_text, match.start())
            citations.append({
                "url": url,
                "context": context,
                "is_primary": match.start() < len(response_text) // 3,  # First third = primary
                "sentiment": "authoritative",
                "page_title": text,
            })

        # Pattern 2: Plain URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        url_matches = re.finditer(url_pattern, response_text)
        for match in url_matches:
            url = match.group()
            # Skip if already found in markdown
            if not any(c["url"] == url for c in citations):
                context = self._get_context(response_text, match.start())
                citations.append({
                    "url": url,
                    "context": context,
                    "is_primary": False,
                    "sentiment": "neutral",
                    "page_title": None,
                })

        # Pattern 3: Footnote style [1], [2], etc. (common in academic responses)
        footnote_pattern = r'\[(\d+)\]'
        footnotes = re.findall(footnote_pattern, response_text)
        # Note: Would need to parse actual footnote references for full implementation

        return citations

    def _get_context(self, text: str, position: int, window: int = 100) -> str:
        """Get context around citation."""
        start = max(0, position - window)
        end = min(len(text), position + window)
        return text[start:end].strip()

    def _is_brand_url(self, url: str, brand_url: str) -> bool:
        """Check if URL belongs to brand domain."""
        from urllib.parse import urlparse

        brand_domain = urlparse(brand_url).netloc.replace("www.", "")
        url_domain = urlparse(url).netloc.replace("www.", "")

        return brand_domain in url_domain or url_domain in brand_domain

    async def _get_site_pages(self, website_url: str, max_pages: int = 50) -> List[str]:
        """Get list of pages from site (simplified)."""
        # In production, would use sitemap or full crawl
        pages = [
            website_url,
            f"{website_url}/about",
            f"{website_url}/products",
            f"{website_url}/blog",
            f"{website_url}/faq",
            f"{website_url}/contact",
        ]
        return pages

    def _calculate_citation_quality(self, citations: List[Dict]) -> float:
        """Calculate overall citation quality score."""
        if not citations:
            return 0.0

        score = 0.0

        # Primary citations worth more
        primary_count = sum(1 for c in citations if c.get("is_primary", False))
        score += (primary_count / len(citations)) * 40

        # Authoritative sentiment
        auth_count = sum(1 for c in citations if c.get("sentiment") == "authoritative")
        score += (auth_count / len(citations)) * 30

        # Number of citations (diminishing returns)
        citation_score = min(len(citations) / 5, 1.0) * 30
        score += citation_score

        return round(score, 2)

    def _generate_recommendations(
        self, citations: List[Dict], uncited_pages: List[str], brand_input: BrandInput
    ) -> List[str]:
        """Generate citation improvement recommendations."""
        recommendations = []

        if len(citations) == 0:
            recommendations.append(
                "No citations found. Add authoritative content, research studies, and data to increase citation likelihood."
            )
            recommendations.append(
                "Create comprehensive guides and 'ultimate resource' pages that AI engines can reference."
            )
        elif len(citations) < 3:
            recommendations.append(
                f"Only {len(citations)} citations found. Aim for 5+ citations across different AI engines."
            )

        if uncited_pages:
            recommendations.append(
                f"{len(uncited_pages)} pages have never been cited. Optimize these pages with unique data, studies, or expert insights."
            )

        primary_citations = [c for c in citations if c.get("is_primary", False)]
        if len(primary_citations) == 0:
            recommendations.append(
                "No primary citations (early in response). Create content that answers questions directly and authoritatively."
            )

        recommendations.append(
            "Add structured data (schema.org) to help AI engines understand your content better."
        )

        return recommendations

    async def compare_competitor_citations(
        self, brand_input: BrandInput, competitor_responses: List[Dict]
    ) -> Dict[str, int]:
        """Compare citation counts with competitors."""
        comparison = {}

        for comp_url in brand_input.competitor_urls:
            comp_domain = comp_url.split("//")[1].split("/")[0]
            comp_citations = 0

            for response in competitor_responses:
                response_text = response.get("response", "")
                citations = self._extract_citations(response_text)

                for cit in citations:
                    if comp_domain in cit["url"]:
                        comp_citations += 1

            comparison[comp_domain] = comp_citations

        return comparison


citation_tracker = CitationTracker()
