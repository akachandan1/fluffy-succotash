"""AEO Gap Analyzer - Identifies why brands are invisible in AI."""
from typing import List, Dict
from src.core.models import (
    BrandInput,
    AEOGap,
    AEOGapReport,
    VisibilityScore,
)
from src.services.crawler import crawler
from src.services.llm_service import llm_service


class GapAnalyzer:
    """Analyzes gaps in brand's AEO optimization."""

    def __init__(self):
        self.crawler = crawler
        self.llm = llm_service

    async def analyze_gaps(
        self, brand_input: BrandInput, visibility_score: VisibilityScore
    ) -> AEOGapReport:
        """Analyze gaps in AEO optimization."""
        gaps = []

        # Crawl brand website
        site_data = await self.crawler.crawl_site(str(brand_input.website_url))

        if site_data:
            brand_data = site_data[0]

            # Check for positioning gap
            positioning_gap = await self._check_positioning_gap(brand_data, brand_input)
            if positioning_gap:
                gaps.append(positioning_gap)

            # Check for FAQ gap
            faq_gap = self._check_faq_gap(brand_data)
            if faq_gap:
                gaps.append(faq_gap)

            # Check for comparison content gap
            comparison_gap = self._check_comparison_gap(brand_data)
            if comparison_gap:
                gaps.append(comparison_gap)

            # Check for trust signals gap
            trust_gap = self._check_trust_signals(brand_data)
            if trust_gap:
                gaps.append(trust_gap)

            # Check for structured data gap
            structure_gap = self._check_structured_data(brand_data)
            if structure_gap:
                gaps.append(structure_gap)

        # Check for visibility-based gaps
        if visibility_score.overall_score < 30:
            gaps.append(
                AEOGap(
                    gap_type="critical_invisibility",
                    severity="high",
                    description="Brand is nearly invisible in AI responses",
                    impact_score=95.0,
                    fix_recommendation="Implement all fundamental AEO fixes immediately",
                    affected_prompts=visibility_score.missed_questions,
                )
            )

        # Sort gaps by impact score
        gaps.sort(key=lambda x: x.impact_score, reverse=True)

        # Generate priority fixes
        priority_fixes = [gap.fix_recommendation for gap in gaps[:5]]

        return AEOGapReport(
            brand_name=brand_input.brand_name,
            gaps=gaps,
            priority_fixes=priority_fixes,
        )

    async def _check_positioning_gap(
        self, site_data: Dict, brand_input: BrandInput
    ) -> AEOGap:
        """Check if brand has clear positioning."""
        content = site_data.get("content", "")
        title = site_data.get("title", "")

        # Use LLM to analyze positioning
        prompt = f"""Analyze this brand's website content for clear positioning.

Brand: {brand_input.brand_name}
Title: {title}
Content sample: {content[:1000]}

Does this brand have clear "best for" positioning? (e.g., "best for beginners", "best for athletes")
Is the unique value proposition clear?

Answer YES or NO, then explain briefly."""

        response = await self.llm.generate(prompt, temperature=0.3, max_tokens=200)

        if "NO" in response.upper()[:100]:
            return AEOGap(
                gap_type="weak_positioning",
                severity="high",
                description="No clear 'best for' positioning or unique value proposition",
                impact_score=85.0,
                fix_recommendation="Add clear positioning statements: 'Best for [audience]' and unique differentiators",
                affected_prompts=[
                    f"Best products for [use case]",
                    f"What makes {brand_input.brand_name} different",
                ],
            )

        return None

    def _check_faq_gap(self, site_data: Dict) -> AEOGap:
        """Check if site has comprehensive FAQs."""
        faqs = site_data.get("faqs", [])

        if len(faqs) < 5:
            return AEOGap(
                gap_type="insufficient_faqs",
                severity="high",
                description=f"Only {len(faqs)} FAQs found. AI engines rely heavily on Q&A content",
                impact_score=80.0,
                fix_recommendation="Create 15-20 FAQs covering: product questions, comparison questions, trust questions",
                affected_prompts=[
                    "Common questions about the brand",
                    "Is [brand] worth it?",
                    "What do people ask about [brand]",
                ],
            )

        return None

    def _check_comparison_gap(self, site_data: Dict) -> AEOGap:
        """Check for comparison content."""
        content = site_data.get("content", "").lower()
        headings = " ".join(site_data.get("headings", [])).lower()

        comparison_keywords = [
            "vs",
            "compared to",
            "alternative",
            "better than",
            "difference between",
        ]

        has_comparison = any(kw in content or kw in headings for kw in comparison_keywords)

        if not has_comparison:
            return AEOGap(
                gap_type="no_comparison_content",
                severity="medium",
                description="No comparison or alternative content found",
                impact_score=70.0,
                fix_recommendation="Create comparison content: '[Brand] vs alternatives', 'When to choose [Brand]'",
                affected_prompts=[
                    "Compare [brand] to alternatives",
                    "What's better than [brand]?",
                ],
            )

        return None

    def _check_trust_signals(self, site_data: Dict) -> AEOGap:
        """Check for trust signals."""
        content = site_data.get("content", "").lower()

        trust_signals = ["review", "rating", "testimonial", "customer", "trusted"]

        trust_count = sum(1 for signal in trust_signals if signal in content)

        if trust_count < 2:
            return AEOGap(
                gap_type="weak_trust_signals",
                severity="medium",
                description="Insufficient trust signals (reviews, ratings, testimonials)",
                impact_score=65.0,
                fix_recommendation="Add visible customer reviews, ratings, and trust badges",
                affected_prompts=[
                    "Is [brand] legit?",
                    "What do customers say about [brand]?",
                ],
            )

        return None

    def _check_structured_data(self, site_data: Dict) -> AEOGap:
        """Check for structured data."""
        products = site_data.get("products", [])
        faqs = site_data.get("faqs", [])

        has_product_schema = len(products) > 0
        has_faq_schema = len(faqs) > 0

        if not has_product_schema or not has_faq_schema:
            return AEOGap(
                gap_type="missing_structured_data",
                severity="medium",
                description="Missing or incomplete Schema.org markup",
                impact_score=60.0,
                fix_recommendation="Implement Product and FAQPage schema markup for better AI parsing",
                affected_prompts=["All product and FAQ related queries"],
            )

        return None


gap_analyzer = GapAnalyzer()
