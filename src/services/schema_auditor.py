"""Schema Auditor - Audit and generate structured data markup."""
import json
from typing import List, Dict
from bs4 import BeautifulSoup
from src.core.models import SchemaMarkup, SchemaAuditResult, BrandInput
from src.services.crawler import crawler


class SchemaAuditor:
    """Audits schema.org markup and generates missing schemas."""

    def __init__(self):
        self.crawler = crawler

    async def audit_site(self, brand_input: BrandInput) -> SchemaAuditResult:
        """Audit website for schema markup."""
        # Crawl the website
        site_data = await self.crawler.crawl_site(str(brand_input.website_url))

        if not site_data:
            return self._empty_audit_result(str(brand_input.website_url))

        page_data = site_data[0]

        # Extract existing schemas
        found_schemas = await self._extract_schemas(str(brand_input.website_url))

        # Identify missing schemas
        missing_schemas = self._identify_missing_schemas(found_schemas, brand_input)

        # Calculate score
        score = self._calculate_schema_score(found_schemas, missing_schemas)

        # Generate schemas
        generated_schemas = self._generate_missing_schemas(brand_input, page_data, missing_schemas)

        # Get recommendations
        recommendations = self._generate_recommendations(found_schemas, missing_schemas)

        # Rich snippet opportunities
        opportunities = self._identify_rich_snippet_opportunities(found_schemas, missing_schemas)

        return SchemaAuditResult(
            url=str(brand_input.website_url),
            found_schemas=found_schemas,
            missing_schemas=missing_schemas,
            rich_snippet_opportunities=opportunities,
            overall_score=score,
            generated_schemas=generated_schemas,
            recommendations=recommendations,
        )

    async def _extract_schemas(self, url: str) -> List[SchemaMarkup]:
        """Extract schema markup from page."""
        found_schemas = []

        try:
            html = await self.crawler.fetch_page(url)
            soup = BeautifulSoup(html, 'lxml')

            # Find all JSON-LD schema tags
            scripts = soup.find_all('script', type='application/ld+json')

            for script in scripts:
                try:
                    schema_data = json.loads(script.string)

                    # Handle both single schema and array
                    if isinstance(schema_data, list):
                        schemas = schema_data
                    else:
                        schemas = [schema_data]

                    for schema in schemas:
                        schema_type = schema.get('@type', 'Unknown')

                        # Validate schema
                        is_valid, errors = self._validate_schema(schema, schema_type)

                        completeness = self._calculate_completeness(schema, schema_type)

                        found_schemas.append(
                            SchemaMarkup(
                                schema_type=schema_type,
                                is_valid=is_valid,
                                errors=errors,
                                completeness=completeness,
                                json_ld=schema,
                            )
                        )

                except json.JSONDecodeError:
                    continue

        except Exception as e:
            print(f"Error extracting schemas: {e}")

        return found_schemas

    def _validate_schema(self, schema: Dict, schema_type: str) -> tuple:
        """Validate schema markup."""
        errors = []

        # Check required fields based on type
        required_fields = {
            "Organization": ["@context", "@type", "name", "url"],
            "Product": ["@context", "@type", "name", "description", "offers"],
            "FAQPage": ["@context", "@type", "mainEntity"],
            "Article": ["@context", "@type", "headline", "datePublished"],
            "BreadcrumbList": ["@context", "@type", "itemListElement"],
            "Review": ["@context", "@type", "itemReviewed", "reviewRating", "author"],
        }

        if schema_type in required_fields:
            for field in required_fields[schema_type]:
                if field not in schema:
                    errors.append(f"Missing required field: {field}")

        is_valid = len(errors) == 0

        return is_valid, errors

    def _calculate_completeness(self, schema: Dict, schema_type: str) -> float:
        """Calculate how complete the schema is."""
        # Define optional but recommended fields
        recommended_fields = {
            "Organization": ["logo", "sameAs", "contactPoint", "address"],
            "Product": ["image", "brand", "aggregateRating", "review"],
            "FAQPage": [],  # mainEntity questions
            "Article": ["author", "image", "publisher"],
            "BreadcrumbList": [],
            "Review": ["datePublished", "reviewBody"],
        }

        if schema_type not in recommended_fields:
            return 50.0

        total_recommended = len(recommended_fields[schema_type])
        if total_recommended == 0:
            return 100.0

        present_count = sum(1 for field in recommended_fields[schema_type] if field in schema)

        completeness = (present_count / total_recommended) * 100

        return round(completeness, 2)

    def _identify_missing_schemas(self, found_schemas: List[SchemaMarkup], brand_input: BrandInput) -> List[str]:
        """Identify which schemas are missing."""
        found_types = {s.schema_type for s in found_schemas}

        # Essential schemas for eCommerce
        essential_schemas = [
            "Organization",
            "Product",
            "FAQPage",
            "BreadcrumbList",
            "WebSite",
        ]

        missing = [s for s in essential_schemas if s not in found_types]

        return missing

    def _calculate_schema_score(self, found_schemas: List[SchemaMarkup], missing_schemas: List[str]) -> float:
        """Calculate overall schema score."""
        # Base score from found schemas
        found_score = len(found_schemas) * 15
        found_score = min(found_score, 60)

        # Penalty for missing essential schemas
        missing_penalty = len(missing_schemas) * 8

        # Bonus for valid schemas
        valid_bonus = sum(5 for s in found_schemas if s.is_valid)

        # Completeness bonus
        completeness_avg = sum(s.completeness for s in found_schemas) / len(found_schemas) if found_schemas else 0
        completeness_bonus = completeness_avg * 0.2

        score = found_score - missing_penalty + valid_bonus + completeness_bonus

        return round(max(0, min(100, score)), 2)

    def _generate_missing_schemas(
        self, brand_input: BrandInput, page_data: Dict, missing_schemas: List[str]
    ) -> Dict[str, Dict]:
        """Generate missing schema markup."""
        generated = {}

        for schema_type in missing_schemas:
            if schema_type == "Organization":
                generated["Organization"] = self._generate_organization_schema(brand_input)
            elif schema_type == "Product":
                generated["Product"] = self._generate_product_schema(brand_input, page_data)
            elif schema_type == "FAQPage":
                generated["FAQPage"] = self._generate_faq_schema(page_data)
            elif schema_type == "BreadcrumbList":
                generated["BreadcrumbList"] = self._generate_breadcrumb_schema(brand_input)
            elif schema_type == "WebSite":
                generated["WebSite"] = self._generate_website_schema(brand_input)

        return generated

    def _generate_organization_schema(self, brand_input: BrandInput) -> Dict:
        """Generate Organization schema."""
        return {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": brand_input.brand_name,
            "url": str(brand_input.website_url),
            "logo": f"{brand_input.website_url}/logo.png",
            "sameAs": [],
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "customer service",
                "url": f"{brand_input.website_url}/contact"
            }
        }

    def _generate_product_schema(self, brand_input: BrandInput, page_data: Dict) -> Dict:
        """Generate Product schema."""
        products = page_data.get("products", [])
        if products:
            product = products[0]
            return {
                "@context": "https://schema.org",
                "@type": "Product",
                "name": product.get("name", "Product Name"),
                "description": product.get("description", "Product description"),
                "brand": {
                    "@type": "Brand",
                    "name": brand_input.brand_name
                },
                "offers": {
                    "@type": "Offer",
                    "price": product.get("price", "0.00"),
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": str(brand_input.website_url)
                }
            }
        else:
            return {
                "@context": "https://schema.org",
                "@type": "Product",
                "name": "Your Product Name",
                "description": "Your product description",
                "brand": {
                    "@type": "Brand",
                    "name": brand_input.brand_name
                }
            }

    def _generate_faq_schema(self, page_data: Dict) -> Dict:
        """Generate FAQPage schema."""
        faqs = page_data.get("faqs", [])
        main_entity = []

        for faq in faqs[:10]:
            main_entity.append({
                "@type": "Question",
                "name": faq.get("question", ""),
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": faq.get("answer", "")
                }
            })

        if not main_entity:
            # Default FAQ
            main_entity = [
                {
                    "@type": "Question",
                    "name": "Sample Question",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Sample answer"
                    }
                }
            ]

        return {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": main_entity
        }

    def _generate_breadcrumb_schema(self, brand_input: BrandInput) -> Dict:
        """Generate BreadcrumbList schema."""
        return {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Home",
                    "item": str(brand_input.website_url)
                }
            ]
        }

    def _generate_website_schema(self, brand_input: BrandInput) -> Dict:
        """Generate WebSite schema."""
        return {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": brand_input.brand_name,
            "url": str(brand_input.website_url),
            "potentialAction": {
                "@type": "SearchAction",
                "target": f"{brand_input.website_url}/search?q={{search_term_string}}",
                "query-input": "required name=search_term_string"
            }
        }

    def _identify_rich_snippet_opportunities(self, found_schemas: List[SchemaMarkup], missing_schemas: List[str]) -> List[str]:
        """Identify rich snippet opportunities."""
        opportunities = []

        if "Product" in missing_schemas:
            opportunities.append("Product rich snippets (price, availability, ratings)")

        if "FAQPage" in missing_schemas:
            opportunities.append("FAQ rich snippets (expandable Q&A in search)")

        if "Review" not in [s.schema_type for s in found_schemas]:
            opportunities.append("Review rich snippets (star ratings in search)")

        if "HowTo" not in [s.schema_type for s in found_schemas]:
            opportunities.append("HowTo rich snippets (step-by-step guides)")

        if "Recipe" not in [s.schema_type for s in found_schemas]:
            opportunities.append("Recipe rich snippets (cooking time, ratings)")

        return opportunities[:5]

    def _generate_recommendations(self, found_schemas: List[SchemaMarkup], missing_schemas: List[str]) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        if missing_schemas:
            recommendations.append(
                f"Add {len(missing_schemas)} missing schema types: {', '.join(missing_schemas[:3])}"
            )

        invalid_schemas = [s for s in found_schemas if not s.is_valid]
        if invalid_schemas:
            recommendations.append(
                f"Fix {len(invalid_schemas)} invalid schemas to improve AI parsing"
            )

        incomplete_schemas = [s for s in found_schemas if s.completeness < 80]
        if incomplete_schemas:
            recommendations.append(
                f"Complete {len(incomplete_schemas)} schemas by adding optional fields"
            )

        if "Organization" in missing_schemas:
            recommendations.append(
                "Add Organization schema to establish brand identity for AI engines"
            )

        if "Product" in missing_schemas:
            recommendations.append(
                "Add Product schema to all product pages for better AI product understanding"
            )

        return recommendations

    def _empty_audit_result(self, url: str) -> SchemaAuditResult:
        """Return empty audit result."""
        return SchemaAuditResult(
            url=url,
            found_schemas=[],
            missing_schemas=["Organization", "Product", "FAQPage", "BreadcrumbList", "WebSite"],
            rich_snippet_opportunities=[],
            overall_score=0.0,
            generated_schemas={},
            recommendations=["Unable to audit site. Check URL accessibility."],
        )


schema_auditor = SchemaAuditor()
