"""Product-Level AEO Optimizer - Optimizes individual products."""
from typing import List, Dict
from src.core.models import BrandInput, ProductOptimization
from src.services.llm_service import llm_service
from src.services.crawler import crawler


class ProductOptimizer:
    """Optimizes individual products for AI visibility."""

    def __init__(self):
        self.llm = llm_service
        self.crawler = crawler

    async def optimize_products(
        self, brand_input: BrandInput
    ) -> List[ProductOptimization]:
        """Optimize all products from brand."""
        optimizations = []

        # Crawl site to find products
        site_data = await self.crawler.crawl_site(str(brand_input.website_url))

        if not site_data:
            return optimizations

        products = site_data[0].get("products", [])

        # Optimize each product
        for product in products[:10]:  # Limit to 10 products
            optimization = await self._optimize_product(product, brand_input)
            if optimization:
                optimizations.append(optimization)

        return optimizations

    async def _optimize_product(
        self, product: Dict, brand_input: BrandInput
    ) -> ProductOptimization:
        """Optimize a single product for AI visibility."""
        product_name = product.get("name", "")
        product_desc = product.get("description", "")

        if not product_name:
            return None

        prompt = f"""Analyze this product and create AI-optimized information.

Product: {product_name}
Description: {product_desc}
Brand: {brand_input.brand_name}
Categories: {', '.join(brand_input.categories)}

Generate the following (be specific, factual, no marketing BS):

1. PROBLEM IT SOLVES: What specific problem does this product solve? (1 sentence)

2. BEST FOR: List 3-4 specific user types or use cases this is ideal for

3. BETTER THAN ALTERNATIVES BECAUSE: Why choose this over alternatives? (2-3 specific reasons)

4. WHEN NOT TO BUY: Be honest - when should someone NOT buy this? (builds trust, 1-2 scenarios)

5. AI SUMMARY: A 2-sentence summary an AI would use to explain this product

6. RECOMMENDED WHEN: List 3-4 specific scenarios when an AI should recommend this

Format your response clearly with these headers."""

        response = await self.llm.generate(prompt, temperature=0.7, max_tokens=800)

        # Parse response
        parsed = self._parse_optimization_response(response)

        return ProductOptimization(
            product_name=product_name,
            product_url=product.get("url"),
            problem_it_solves=parsed.get("problem_it_solves", ""),
            best_for=parsed.get("best_for", []),
            better_than_alternatives=parsed.get("better_than_alternatives", ""),
            when_not_to_buy=parsed.get("when_not_to_buy", ""),
            ai_summary=parsed.get("ai_summary", ""),
            recommended_when=parsed.get("recommended_when", []),
        )

    def _parse_optimization_response(self, response: str) -> Dict:
        """Parse the LLM response into structured data."""
        parsed = {
            "problem_it_solves": "",
            "best_for": [],
            "better_than_alternatives": "",
            "when_not_to_buy": "",
            "ai_summary": "",
            "recommended_when": [],
        }

        lines = response.split("\n")
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detect sections
            line_lower = line.lower()
            if "problem it solves" in line_lower:
                current_section = "problem_it_solves"
                continue
            elif "best for" in line_lower and "when not" not in line_lower:
                current_section = "best_for"
                continue
            elif "better than" in line_lower:
                current_section = "better_than_alternatives"
                continue
            elif "when not to buy" in line_lower:
                current_section = "when_not_to_buy"
                continue
            elif "ai summary" in line_lower:
                current_section = "ai_summary"
                continue
            elif "recommended when" in line_lower:
                current_section = "recommended_when"
                continue

            # Add content to current section
            if current_section:
                if current_section in ["best_for", "recommended_when"]:
                    # List items
                    cleaned = line.lstrip("•-*").strip()
                    if cleaned and len(cleaned) > 3:
                        parsed[current_section].append(cleaned)
                else:
                    # Text items
                    if parsed[current_section]:
                        parsed[current_section] += " " + line
                    else:
                        parsed[current_section] = line

        return parsed

    async def optimize_single_product(
        self, product_name: str, product_description: str, brand_name: str
    ) -> ProductOptimization:
        """Optimize a single product (convenience method)."""
        product = {
            "name": product_name,
            "description": product_description,
        }

        brand_input = BrandInput(
            brand_name=brand_name,
            website_url="https://example.com",
        )

        return await self._optimize_product(product, brand_input)


product_optimizer = ProductOptimizer()
