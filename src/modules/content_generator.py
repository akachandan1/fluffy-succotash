"""Answer Engine Content Generator - Creates AI-optimized content."""
from typing import List, Dict
from src.core.models import (
    BrandInput,
    GeneratedContent,
    AEOGapReport,
    VisibilityScore,
)
from src.services.llm_service import llm_service
from src.services.crawler import crawler


class ContentGenerator:
    """Generates AI-optimized content for brands."""

    def __init__(self):
        self.llm = llm_service
        self.crawler = crawler

    async def generate_content(
        self,
        brand_input: BrandInput,
        gap_report: AEOGapReport,
        visibility_score: VisibilityScore,
    ) -> List[GeneratedContent]:
        """Generate all necessary AEO content."""
        generated_content = []

        # Crawl site for context
        site_data = await self.crawler.crawl_site(str(brand_input.website_url))
        context = site_data[0] if site_data else {}

        # Generate FAQ content
        faq_content = await self._generate_faq_content(brand_input, context)
        if faq_content:
            generated_content.append(faq_content)

        # Generate comparison content
        comparison_content = await self._generate_comparison_content(brand_input, context)
        if comparison_content:
            generated_content.append(comparison_content)

        # Generate "best for" positioning
        best_for_content = await self._generate_best_for_content(brand_input, context)
        if best_for_content:
            generated_content.append(best_for_content)

        # Generate credibility content
        credibility_content = await self._generate_credibility_content(brand_input, context)
        if credibility_content:
            generated_content.append(credibility_content)

        # Generate product explainers
        if context.get("products"):
            for product in context["products"][:3]:
                product_content = await self._generate_product_explainer(
                    brand_input, product, context
                )
                if product_content:
                    generated_content.append(product_content)

        return generated_content

    async def _generate_faq_content(
        self, brand_input: BrandInput, context: Dict
    ) -> GeneratedContent:
        """Generate FAQ content optimized for AI."""
        prompt = f"""Generate 10 FAQ questions and answers for {brand_input.brand_name}.

Context:
- Brand: {brand_input.brand_name}
- Categories: {', '.join(brand_input.categories)}
- Website info: {context.get('title', '')}

Requirements:
- Write in plain English, neutral tone
- No marketing fluff
- Answer like you're explaining to a friend
- Cover: product questions, trust questions, comparison questions
- Keep answers 2-3 sentences max

Format:
Q: [Question]
A: [Answer]"""

        response = await self.llm.generate(prompt, temperature=0.7, max_tokens=1500)

        # Generate schema markup
        schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [],
        }

        return GeneratedContent(
            content_type="faq",
            title=f"{brand_input.brand_name} - Frequently Asked Questions",
            content=response,
            target_prompts=[
                f"Is {brand_input.brand_name} legit?",
                f"What do people think about {brand_input.brand_name}?",
                f"Common questions about {brand_input.brand_name}",
            ],
            schema_markup=schema,
            placement_suggestion="Create /faq page or add to homepage",
        )

    async def _generate_comparison_content(
        self, brand_input: BrandInput, context: Dict
    ) -> GeneratedContent:
        """Generate comparison content."""
        prompt = f"""Create comparison content for {brand_input.brand_name}.

Context:
- Brand: {brand_input.brand_name}
- Categories: {', '.join(brand_input.categories)}

Generate:
1. How {brand_input.brand_name} compares to alternatives (without naming specific competitors)
2. When to choose {brand_input.brand_name}
3. When NOT to choose {brand_input.brand_name} (builds trust)
4. Key differentiators

Requirements:
- Factual, neutral tone
- No aggressive marketing
- Be honest about limitations
- 300-400 words"""

        response = await self.llm.generate(prompt, temperature=0.7, max_tokens=800)

        return GeneratedContent(
            content_type="comparison",
            title=f"How {brand_input.brand_name} Compares to Alternatives",
            content=response,
            target_prompts=[
                f"Compare {brand_input.brand_name} to alternatives",
                f"What's better than {brand_input.brand_name}?",
                f"{brand_input.brand_name} vs competitors",
            ],
            schema_markup=None,
            placement_suggestion="Create comparison page or add to product pages",
        )

    async def _generate_best_for_content(
        self, brand_input: BrandInput, context: Dict
    ) -> GeneratedContent:
        """Generate 'best for' positioning content."""
        prompt = f"""Create clear positioning for {brand_input.brand_name}.

Categories: {', '.join(brand_input.categories)}
Context: {context.get('content', '')[:500]}

Generate:
- 3-5 specific "Best for [audience/use case]" statements
- Why these audiences/use cases?
- Unique value proposition in plain English

Requirements:
- Specific, not generic
- Based on actual strengths
- 200-300 words"""

        response = await self.llm.generate(prompt, temperature=0.7, max_tokens=600)

        return GeneratedContent(
            content_type="best_for",
            title=f"Who Should Choose {brand_input.brand_name}",
            content=response,
            target_prompts=[
                f"Best {brand_input.categories[0]} for [use case]",
                f"Who is {brand_input.brand_name} for?",
            ],
            schema_markup=None,
            placement_suggestion="Add to homepage hero section and product pages",
        )

    async def _generate_credibility_content(
        self, brand_input: BrandInput, context: Dict
    ) -> GeneratedContent:
        """Generate credibility/trust content."""
        prompt = f"""Create a credibility summary for {brand_input.brand_name}.

Based on available info:
{context.get('content', '')[:800]}

Include:
- What the brand does (in simple terms)
- Key facts (if available: years in business, customers served, certifications)
- Trust indicators
- No fluff, just facts

200-250 words, neutral tone."""

        response = await self.llm.generate(prompt, temperature=0.6, max_tokens=500)

        schema = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": brand_input.brand_name,
            "url": str(brand_input.website_url),
        }

        return GeneratedContent(
            content_type="credibility",
            title=f"About {brand_input.brand_name}",
            content=response,
            target_prompts=[
                f"Tell me about {brand_input.brand_name}",
                f"Is {brand_input.brand_name} trustworthy?",
            ],
            schema_markup=schema,
            placement_suggestion="Add to About page and homepage",
        )

    async def _generate_product_explainer(
        self, brand_input: BrandInput, product: Dict, context: Dict
    ) -> GeneratedContent:
        """Generate product explainer content."""
        product_name = product.get("name", "Product")

        prompt = f"""Create a product explainer for: {product_name}

Product info: {product.get('description', '')}
Brand: {brand_input.brand_name}

Generate:
- What it is (plain English)
- Who it's for
- Key benefits (3-4 points, no fluff)
- When NOT to buy (builds trust)

150-200 words, factual tone."""

        response = await self.llm.generate(prompt, temperature=0.7, max_tokens=400)

        return GeneratedContent(
            content_type="product_explainer",
            title=f"{product_name} - Product Overview",
            content=response,
            target_prompts=[
                f"What is {product_name}?",
                f"Tell me about {product_name}",
            ],
            schema_markup=None,
            placement_suggestion=f"Add to {product_name} product page",
        )


content_generator = ContentGenerator()
