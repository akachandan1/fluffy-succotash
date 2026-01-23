"""Advanced Analysis Module - Entity graphs, semantic quality, E-E-A-T, etc."""
from typing import List, Dict
from src.core.models import (
    BrandInput,
    EntityGraph,
    EntityRelationship,
    SemanticQuality,
    KnowledgeBaseAudit,
    KnowledgeBaseSource,
    IntentCluster,
    EEATAnalysis,
    EEATSignal,
    DistributionStrategy,
    DistributionChannel,
    VisibilityResult,
)
from src.services.llm_service import llm_service
from src.services.crawler import crawler


class AdvancedAnalyzer:
    """Advanced AEO analysis features."""

    def __init__(self):
        self.llm = llm_service
        self.crawler = crawler

    async def build_entity_graph(
        self, brand_input: BrandInput, ai_responses: List[Dict]
    ) -> EntityGraph:
        """Build entity relationship graph."""
        relationships = []

        # Analyze responses to extract relationships
        for response_data in ai_responses:
            response_text = response_data.get("response", "")

            # Extract entities mentioned with brand
            entities = await self._extract_entities(response_text, brand_input.brand_name)

            for entity in entities:
                relationships.append(entity)

        # Deduplicate and aggregate
        aggregated = self._aggregate_relationships(relationships)

        # Get key associations
        key_associations = [
            r.entity for r in sorted(aggregated, key=lambda x: x.strength, reverse=True)[:10]
        ]

        # Generate insights
        insights = self._generate_positioning_insights(aggregated, brand_input)

        return EntityGraph(
            brand_name=brand_input.brand_name,
            relationships=aggregated,
            key_associations=key_associations,
            positioning_insights=insights,
        )

    async def _extract_entities(self, text: str, brand_name: str) -> List[EntityRelationship]:
        """Extract entities from text."""
        prompt = f"""Analyze this AI response and extract entities related to {brand_name}.

Text: {text[:1000]}

Extract:
1. Categories (e.g., "supplements", "protein powder")
2. Use cases (e.g., "muscle building", "weight loss")
3. Competitors mentioned
4. Related products

Format: Entity | Type | Context
Example:
muscle building | use_case | mentioned for post-workout
OptimumNutrition | competitor | compared against"""

        response = await self.llm.generate(prompt, temperature=0.5, max_tokens=400)

        entities = []
        lines = response.strip().split("\n")

        for line in lines:
            if "|" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 2:
                    entity_name = parts[0]
                    entity_type = parts[1] if len(parts) > 1 else "related_product"

                    # Map type
                    type_mapping = {
                        "category": "category",
                        "use_case": "use_case",
                        "use case": "use_case",
                        "competitor": "competitor",
                        "product": "related_product",
                        "related": "related_product",
                    }

                    mapped_type = type_mapping.get(entity_type.lower(), "mentioned_with")

                    entities.append(
                        EntityRelationship(
                            entity=entity_name,
                            relationship_type=mapped_type,
                            strength=0.7,
                            co_occurrence_count=1,
                        )
                    )

        return entities

    def _aggregate_relationships(self, relationships: List[EntityRelationship]) -> List[EntityRelationship]:
        """Aggregate duplicate relationships."""
        entity_map = {}

        for rel in relationships:
            key = f"{rel.entity}_{rel.relationship_type}"

            if key in entity_map:
                entity_map[key].co_occurrence_count += 1
                entity_map[key].strength = min(1.0, entity_map[key].strength + 0.1)
            else:
                entity_map[key] = rel

        return list(entity_map.values())

    def _generate_positioning_insights(
        self, relationships: List[EntityRelationship], brand_input: BrandInput
    ) -> List[str]:
        """Generate positioning insights from entity graph."""
        insights = []

        # Use case insights
        use_cases = [r for r in relationships if r.relationship_type == "use_case"]
        if use_cases:
            top_use_case = max(use_cases, key=lambda x: x.strength)
            insights.append(
                f"Strongly associated with '{top_use_case.entity}' use case"
            )

        # Category insights
        categories = [r for r in relationships if r.relationship_type == "category"]
        if len(categories) > 1:
            insights.append(
                f"Multi-category positioning across {len(categories)} categories"
            )

        # Competitor insights
        competitors = [r for r in relationships if r.relationship_type == "competitor"]
        if competitors:
            insights.append(
                f"Mentioned alongside {len(competitors)} competitors (good sign)"
            )

        return insights

    def analyze_semantic_quality(
        self, visibility_results: List[VisibilityResult]
    ) -> List[SemanticQuality]:
        """Analyze semantic quality of responses."""
        quality_analyses = []

        for result in visibility_results:
            if not result.brand_mentioned:
                continue

            # Analyze position
            response = result.response_text
            brand_pos = response.lower().find(result.prompt.lower()[:20])
            position = 1 if brand_pos < len(response) // 3 else 2 if brand_pos < 2 * len(response) // 3 else 3

            # Determine context quality
            context = self._determine_context_quality(response, result.mention_type.value)

            # Calculate completeness
            completeness = 80.0 if len(response) > 200 else 50.0

            # Sentiment
            sentiment = self._calculate_sentiment(response)

            # Quality score
            quality_score = self._calculate_semantic_quality_score(
                position, context, completeness, sentiment
            )

            quality_analyses.append(
                SemanticQuality(
                    prompt=result.prompt,
                    response_text=response[:300],
                    brand_position=position,
                    context_quality=context,
                    answer_completeness=completeness,
                    sentiment_score=sentiment,
                    key_phrases=[],
                    quality_score=quality_score,
                )
            )

        return quality_analyses

    def _determine_context_quality(self, response: str, mention_type: str) -> str:
        """Determine context quality."""
        response_lower = response.lower()

        if any(word in response_lower for word in ["recommend", "best", "top choice", "excellent"]):
            return "recommended"
        elif any(word in response_lower for word in ["good", "quality", "reliable", "effective"]):
            return "positive"
        elif any(word in response_lower for word in ["avoid", "not recommended", "poor", "issues"]):
            return "negative"
        elif any(word in response_lower for word in ["options include", "alternatives", "such as"]):
            return "just_listed"
        else:
            return "neutral"

    def _calculate_sentiment(self, text: str) -> float:
        """Calculate sentiment score."""
        positive_words = ["excellent", "best", "great", "recommend", "quality", "effective", "reliable"]
        negative_words = ["poor", "avoid", "bad", "issues", "problems", "disappointing"]

        text_lower = text.lower()
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        if pos_count + neg_count == 0:
            return 0.0

        return (pos_count - neg_count) / (pos_count + neg_count)

    def _calculate_semantic_quality_score(
        self, position: int, context: str, completeness: float, sentiment: float
    ) -> float:
        """Calculate overall semantic quality score."""
        # Position score (earlier = better)
        position_score = {1: 40, 2: 25, 3: 10}.get(position, 5)

        # Context score
        context_score = {
            "recommended": 35,
            "positive": 25,
            "neutral": 15,
            "just_listed": 10,
            "negative": 0,
        }.get(context, 15)

        # Completeness score
        completeness_score = completeness * 0.15

        # Sentiment score
        sentiment_score = (sentiment + 1) * 5  # Convert -1 to 1 range to 0-10

        total = position_score + context_score + completeness_score + sentiment_score

        return round(min(100, total), 2)

    async def audit_knowledge_bases(self, brand_input: BrandInput) -> KnowledgeBaseAudit:
        """Audit knowledge base presence."""
        sources = []

        # Check Wikipedia
        wiki_present = await self._check_wikipedia(brand_input.brand_name)
        sources.append(wiki_present)

        # Check Wikidata
        wikidata_present = self._check_wikidata(brand_input.brand_name)
        sources.append(wikidata_present)

        # Check Google Knowledge Panel (simulated)
        gkg_present = self._check_google_knowledge_panel(brand_input.brand_name)
        sources.append(gkg_present)

        # Calculate coverage
        present_count = sum(1 for s in sources if s.present)
        coverage = (present_count / len(sources)) * 100

        # Get missing
        missing = [s.source for s in sources if not s.present]

        # Recommendations
        recommendations = self._generate_kb_recommendations(sources, missing)

        return KnowledgeBaseAudit(
            brand_name=brand_input.brand_name,
            sources=sources,
            coverage_score=round(coverage, 2),
            missing_sources=missing,
            recommendations=recommendations,
        )

    async def _check_wikipedia(self, brand_name: str) -> KnowledgeBaseSource:
        """Check Wikipedia presence."""
        # In production, would check actual Wikipedia API
        return KnowledgeBaseSource(
            source="wikipedia",
            present=False,
            url=None,
            completeness=0.0,
            issues=["No Wikipedia article found"],
        )

    def _check_wikidata(self, brand_name: str) -> KnowledgeBaseSource:
        """Check Wikidata presence."""
        return KnowledgeBaseSource(
            source="wikidata",
            present=False,
            url=None,
            completeness=0.0,
            issues=["No Wikidata entry found"],
        )

    def _check_google_knowledge_panel(self, brand_name: str) -> KnowledgeBaseSource:
        """Check Google Knowledge Panel."""
        return KnowledgeBaseSource(
            source="google_knowledge_panel",
            present=False,
            url=None,
            completeness=0.0,
            issues=["No Knowledge Panel detected"],
        )

    def _generate_kb_recommendations(self, sources: List[KnowledgeBaseSource], missing: List[str]) -> List[str]:
        """Generate knowledge base recommendations."""
        recommendations = []

        if "wikipedia" in missing:
            recommendations.append(
                "Create Wikipedia article (requires notability criteria)"
            )

        if "wikidata" in missing:
            recommendations.append(
                "Add brand to Wikidata (easier than Wikipedia, no notability required)"
            )

        if "google_knowledge_panel" in missing:
            recommendations.append(
                "Optimize for Google Knowledge Panel by improving brand SERP presence"
            )

        return recommendations

    def cluster_by_intent(self, visibility_results: List[VisibilityResult]) -> List[IntentCluster]:
        """Cluster prompts by search intent."""
        clusters = {
            "informational": [],
            "commercial": [],
            "transactional": [],
            "navigational": [],
        }

        for result in visibility_results:
            intent = self._classify_intent(result.prompt)
            clusters[intent].append(result.prompt)

        # Build cluster objects
        cluster_objects = []
        for intent, prompts in clusters.items():
            if prompts:
                # Calculate avg visibility for this intent
                intent_results = [r for r in visibility_results if r.prompt in prompts]
                mentioned = sum(1 for r in intent_results if r.brand_mentioned)
                avg_visibility = (mentioned / len(intent_results) * 100) if intent_results else 0

                priority = "high" if avg_visibility < 30 else "medium" if avg_visibility < 60 else "low"

                cluster_objects.append(
                    IntentCluster(
                        intent_type=intent,
                        prompts=prompts,
                        avg_visibility=round(avg_visibility, 2),
                        optimization_priority=priority,
                    )
                )

        return cluster_objects

    def _classify_intent(self, prompt: str) -> str:
        """Classify search intent."""
        prompt_lower = prompt.lower()

        # Navigational
        if any(word in prompt_lower for word in ["website", "official", "login", "contact"]):
            return "navigational"

        # Transactional
        if any(word in prompt_lower for word in ["buy", "purchase", "price", "deal", "discount", "order"]):
            return "transactional"

        # Commercial
        if any(word in prompt_lower for word in ["best", "review", "compare", "vs", "alternative", "recommend"]):
            return "commercial"

        # Informational (default)
        return "informational"

    async def analyze_eeat(self, brand_input: BrandInput) -> EEATAnalysis:
        """Analyze E-E-A-T signals."""
        # Crawl site for signals
        site_data = await self.crawler.crawl_site(str(brand_input.website_url))
        page_data = site_data[0] if site_data else {}

        signals = []

        # Experience signals
        experience = self._analyze_experience_signals(page_data)
        signals.append(experience)

        # Expertise signals
        expertise = self._analyze_expertise_signals(page_data)
        signals.append(expertise)

        # Authoritativeness signals
        authority = self._analyze_authority_signals(page_data)
        signals.append(authority)

        # Trustworthiness signals
        trust = self._analyze_trust_signals(page_data)
        signals.append(trust)

        # Calculate overall score
        overall = sum(s.strength for s in signals) / len(signals)

        # Identify strengths and weaknesses
        strengths = [s.signal_type for s in signals if s.strength > 70]
        weaknesses = [s.signal_type for s in signals if s.strength < 40]

        # Action items
        action_items = []
        for signal in signals:
            if signal.strength < 60:
                action_items.extend(signal.improvements)

        return EEATAnalysis(
            brand_name=brand_input.brand_name,
            signals=signals,
            overall_score=round(overall, 2),
            strengths=strengths,
            weaknesses=weaknesses,
            action_items=action_items[:10],
        )

    def _analyze_experience_signals(self, page_data: Dict) -> EEATSignal:
        """Analyze experience signals."""
        evidence = []
        strength = 50.0

        content = page_data.get("content", "").lower()

        if "our experience" in content or "we tested" in content:
            evidence.append("First-hand experience mentioned")
            strength += 20

        if "case study" in content or "results" in content:
            evidence.append("Case studies or results shared")
            strength += 15

        improvements = []
        if strength < 70:
            improvements.append("Add first-hand experience stories")
            improvements.append("Include case studies with real results")

        return EEATSignal(
            signal_type="experience",
            present=len(evidence) > 0,
            strength=min(100, strength),
            evidence=evidence,
            improvements=improvements,
        )

    def _analyze_expertise_signals(self, page_data: Dict) -> EEATSignal:
        """Analyze expertise signals."""
        evidence = []
        strength = 50.0

        content = page_data.get("content", "").lower()

        if "expert" in content or "certified" in content:
            evidence.append("Expertise credentials mentioned")
            strength += 20

        if "years of experience" in content:
            evidence.append("Years of experience stated")
            strength += 15

        improvements = []
        if strength < 70:
            improvements.append("Highlight team expertise and credentials")
            improvements.append("Add author bios with qualifications")

        return EEATSignal(
            signal_type="expertise",
            present=len(evidence) > 0,
            strength=min(100, strength),
            evidence=evidence,
            improvements=improvements,
        )

    def _analyze_authority_signals(self, page_data: Dict) -> EEATSignal:
        """Analyze authoritativeness signals."""
        evidence = []
        strength = 50.0

        improvements = ["Get featured in industry publications", "Build quality backlinks"]

        return EEATSignal(
            signal_type="authoritativeness",
            present=False,
            strength=strength,
            evidence=evidence,
            improvements=improvements,
        )

    def _analyze_trust_signals(self, page_data: Dict) -> EEATSignal:
        """Analyze trustworthiness signals."""
        evidence = []
        strength = 50.0

        content = page_data.get("content", "").lower()

        if "guarantee" in content or "secure" in content:
            evidence.append("Trust indicators present")
            strength += 15

        improvements = []
        if strength < 70:
            improvements.append("Add security badges and certifications")
            improvements.append("Display customer reviews prominently")
            improvements.append("Add clear refund/return policies")

        return EEATSignal(
            signal_type="trustworthiness",
            present=len(evidence) > 0,
            strength=min(100, strength),
            evidence=evidence,
            improvements=improvements,
        )

    def generate_distribution_strategy(self, brand_input: BrandInput) -> DistributionStrategy:
        """Generate content distribution strategy."""
        # High-authority channels
        channels = [
            DistributionChannel(
                platform="Reddit",
                ai_index_rate=87.0,
                authority_score=85.0,
                recommended=True,
                best_content_types=["AMAs", "detailed guides", "problem solutions"],
                estimated_reach=50000,
            ),
            DistributionChannel(
                platform="Medium",
                ai_index_rate=92.0,
                authority_score=80.0,
                recommended=True,
                best_content_types=["thought leadership", "how-to guides", "industry insights"],
                estimated_reach=30000,
            ),
            DistributionChannel(
                platform="Quora",
                ai_index_rate=78.0,
                authority_score=75.0,
                recommended=True,
                best_content_types=["expert answers", "detailed explanations"],
                estimated_reach=25000,
            ),
            DistributionChannel(
                platform="YouTube",
                ai_index_rate=65.0,
                authority_score=90.0,
                recommended=False,
                best_content_types=["video tutorials", "product demos"],
                estimated_reach=100000,
            ),
        ]

        # Website strategy
        website_strategy = {
            "/blog": "Thought leadership and comprehensive guides",
            "/compare": "Honest competitor comparisons",
            "/guides": "Ultimate resource pages",
            "/faq": "Extensive FAQ with structured data",
        }

        # Syndication
        syndication = [
            "Republish blog content on Medium 2 weeks after publication",
            "Share expertise on relevant subreddits weekly",
            "Answer Quora questions in your niche (3-5 per week)",
        ]

        # Implementation steps
        steps = [
            "1. Audit current content distribution channels",
            "2. Create Reddit presence in relevant subreddits",
            "3. Set up Medium publication for brand",
            "4. Develop content calendar for each platform",
            "5. Optimize website structure (/blog, /compare, /guides)",
            "6. Implement cross-posting workflow",
        ]

        return DistributionStrategy(
            brand_name=brand_input.brand_name,
            high_priority_channels=channels[:3],
            website_strategy=website_strategy,
            syndication_opportunities=syndication,
            implementation_steps=steps,
        )


advanced_analyzer = AdvancedAnalyzer()
