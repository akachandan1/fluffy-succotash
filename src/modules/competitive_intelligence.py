"""Competitive AEO Intelligence - Analyzes competitor visibility."""
from typing import List, Dict
from src.core.models import (
    BrandInput,
    CompetitorAnalysis,
    AIEngine,
)
from src.services.prompt_simulator import prompt_simulator
from src.services.crawler import crawler
from src.services.llm_service import llm_service


class CompetitiveIntelligence:
    """Analyzes competitor visibility in AI responses."""

    def __init__(self):
        self.simulator = prompt_simulator
        self.crawler = crawler
        self.llm = llm_service

    async def analyze_competitors(
        self, brand_input: BrandInput, ai_engines: List[AIEngine] = None
    ) -> List[CompetitorAnalysis]:
        """Analyze competitors' AEO performance."""
        if not brand_input.competitor_urls:
            return []

        if ai_engines is None:
            ai_engines = [AIEngine.CHATGPT, AIEngine.PERPLEXITY]

        analyses = []

        for competitor_url in brand_input.competitor_urls[:5]:  # Limit to 5
            analysis = await self._analyze_competitor(
                competitor_url, brand_input, ai_engines
            )
            if analysis:
                analyses.append(analysis)

        return analyses

    async def _analyze_competitor(
        self, competitor_url: str, brand_input: BrandInput, ai_engines: List[AIEngine]
    ) -> CompetitorAnalysis:
        """Analyze a single competitor."""
        # Crawl competitor site
        competitor_data = await self.crawler.crawl_site(competitor_url)

        if not competitor_data:
            return None

        competitor_site = competitor_data[0]
        competitor_brand = competitor_site.get("title", "").split("|")[0].strip()

        if not competitor_brand:
            competitor_brand = "Competitor"

        # Test competitor visibility
        prompts = self.simulator.generate_test_prompts(
            BrandInput(
                brand_name=competitor_brand,
                website_url=competitor_url,
                categories=brand_input.categories,
            )
        )

        # Run simulations
        results = await self.simulator.batch_simulate(
            prompts[:5], ai_engines, competitor_brand
        )

        # Calculate visibility
        mentioned = sum(1 for r in results if r["brand_mentioned"])
        visibility_score = (mentioned / len(results)) * 100 if results else 0

        # Extract their strategies
        strategies = await self._extract_competitor_strategies(
            competitor_site, competitor_brand
        )

        return CompetitorAnalysis(
            competitor_brand=competitor_brand,
            visibility_score=round(visibility_score, 2),
            mention_frequency=mentioned,
            language_patterns=strategies.get("language_patterns", []),
            content_formats=strategies.get("content_formats", []),
            authority_signals=strategies.get("authority_signals", []),
            replication_plan=strategies.get("replication_plan", []),
        )

    async def _extract_competitor_strategies(
        self, competitor_site: Dict, competitor_brand: str
    ) -> Dict:
        """Extract competitor's AEO strategies."""
        content = competitor_site.get("content", "")[:2000]
        headings = competitor_site.get("headings", [])
        faqs = competitor_site.get("faqs", [])

        prompt = f"""Analyze this competitor's website for AEO strategies.

Competitor: {competitor_brand}
Headings: {', '.join(headings[:10])}
FAQs: {len(faqs)} found
Content sample: {content}

Identify:
1. LANGUAGE PATTERNS: What phrases/positioning do they use? (3-4 examples)
2. CONTENT FORMATS: What formats are they using? (e.g., FAQs, comparisons, guides)
3. AUTHORITY SIGNALS: What trust signals do they display? (reviews, certifications, etc.)
4. REPLICATION PLAN: Top 3 things we should replicate (be specific)

Be concise and actionable."""

        response = await self.llm.generate(prompt, temperature=0.6, max_tokens=800)

        # Parse response
        parsed = self._parse_strategy_response(response)

        return parsed

    def _parse_strategy_response(self, response: str) -> Dict:
        """Parse strategy analysis response."""
        strategies = {
            "language_patterns": [],
            "content_formats": [],
            "authority_signals": [],
            "replication_plan": [],
        }

        lines = response.split("\n")
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            line_lower = line.lower()

            # Detect sections
            if "language pattern" in line_lower:
                current_section = "language_patterns"
                continue
            elif "content format" in line_lower:
                current_section = "content_formats"
                continue
            elif "authority signal" in line_lower:
                current_section = "authority_signals"
                continue
            elif "replication plan" in line_lower:
                current_section = "replication_plan"
                continue

            # Add content
            if current_section and line:
                cleaned = line.lstrip("•-*1234567890.").strip()
                if cleaned and len(cleaned) > 5:
                    strategies[current_section].append(cleaned)

        return strategies

    async def compare_brand_vs_competitors(
        self, brand_input: BrandInput, competitor_analyses: List[CompetitorAnalysis]
    ) -> Dict:
        """Compare brand against competitors."""
        if not competitor_analyses:
            return {
                "summary": "No competitor data available",
                "advantages": [],
                "gaps": [],
            }

        avg_competitor_score = sum(
            c.visibility_score for c in competitor_analyses
        ) / len(competitor_analyses)

        # Aggregate competitor strategies
        all_patterns = []
        all_formats = []
        all_signals = []

        for comp in competitor_analyses:
            all_patterns.extend(comp.language_patterns)
            all_formats.extend(comp.content_formats)
            all_signals.extend(comp.authority_signals)

        return {
            "avg_competitor_visibility": round(avg_competitor_score, 2),
            "top_competitor": max(
                competitor_analyses, key=lambda x: x.visibility_score
            ).competitor_brand,
            "common_patterns": list(set(all_patterns))[:5],
            "common_formats": list(set(all_formats))[:5],
            "common_signals": list(set(all_signals))[:5],
            "summary": f"Competitors average {avg_competitor_score:.0f}% visibility. Focus on replicating their winning strategies.",
        }


competitive_intelligence = CompetitiveIntelligence()
