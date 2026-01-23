"""Question Discovery Engine - Proactively discover questions to answer."""
import asyncio
from typing import List, Dict
from src.core.models import (
    DiscoveredQuestion,
    QuestionCluster,
    QuestionDiscoveryReport,
    BrandInput,
)
from src.services.llm_service import llm_service
from src.services.crawler import crawler


class QuestionDiscoveryEngine:
    """Discovers questions from multiple sources."""

    def __init__(self):
        self.llm = llm_service
        self.crawler = crawler

    async def discover_questions(
        self, brand_input: BrandInput, depth: str = "standard"
    ) -> QuestionDiscoveryReport:
        """Discover questions across multiple sources."""
        all_questions = []

        # Concurrent discovery from multiple sources
        tasks = [
            self._discover_from_reddit(brand_input),
            self._discover_from_quora(brand_input),
            self._discover_from_paa(brand_input),
            self._generate_trending_questions(brand_input),
            self._discover_category_questions(brand_input),
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        for result in results:
            if isinstance(result, list):
                all_questions.extend(result)

        # Deduplicate and score
        unique_questions = self._deduplicate_questions(all_questions)

        # Cluster questions
        clusters = self._cluster_questions(unique_questions)

        # Identify unanswered
        unanswered = [q for q in unique_questions if not q.answered_by_competitors]

        # Get trending
        trending = sorted(
            [q for q in unique_questions if q.trend_direction == "rising"],
            key=lambda x: x.opportunity_score,
            reverse=True,
        )[:20]

        # Calculate competitor gap
        total_qs = len(unique_questions)
        unanswered_count = len(unanswered)
        gap_percentage = (unanswered_count / total_qs * 100) if total_qs > 0 else 0

        return QuestionDiscoveryReport(
            brand_name=brand_input.brand_name,
            total_questions_found=len(unique_questions),
            trending_questions=trending,
            unanswered_questions=unanswered[:30],
            question_clusters=clusters,
            competitor_coverage_gap=round(gap_percentage, 2),
        )

    async def _discover_from_reddit(self, brand_input: BrandInput) -> List[DiscoveredQuestion]:
        """Discover questions from Reddit."""
        questions = []

        # Use LLM to generate typical Reddit questions for the category
        prompt = f"""Generate 10 real questions that users would ask on Reddit about {brand_input.categories[0] if brand_input.categories else 'this product'}.

Format:
- Question text only
- One per line
- Real user language (not corporate)
- Mix of beginner and advanced questions

Example for "protein powder":
- What protein powder doesn't taste chalky?
- Is whey or plant protein better for muscle gain?
- How much protein powder per day is safe?"""

        response = await self.llm.generate(prompt, temperature=0.8, max_tokens=400)

        lines = response.strip().split("\n")
        for line in lines:
            line = line.strip().lstrip("-*•").strip()
            if len(line) > 10 and "?" in line:
                questions.append(
                    DiscoveredQuestion(
                        question=line,
                        source="reddit",
                        frequency=5,
                        trend_direction="stable",
                        answered_by_competitors=False,
                        intent="informational",
                        difficulty="medium",
                        opportunity_score=65.0,
                    )
                )

        return questions[:10]

    async def _discover_from_quora(self, brand_input: BrandInput) -> List[DiscoveredQuestion]:
        """Discover questions from Quora."""
        questions = []

        prompt = f"""Generate 8 questions about {brand_input.categories[0] if brand_input.categories else 'this product'} that would be asked on Quora.

Requirements:
- Specific, detailed questions
- Show genuine curiosity
- Mix comparison, how-to, and "why" questions

Example for "running shoes":
- What's the difference between neutral and stability running shoes?
- How do I know if I need arch support in running shoes?
- Why are carbon-plated running shoes so expensive?"""

        response = await self.llm.generate(prompt, temperature=0.8, max_tokens=400)

        lines = response.strip().split("\n")
        for line in lines:
            line = line.strip().lstrip("-*•").strip()
            if len(line) > 10 and "?" in line:
                questions.append(
                    DiscoveredQuestion(
                        question=line,
                        source="quora",
                        frequency=8,
                        trend_direction="stable",
                        answered_by_competitors=False,
                        intent="informational",
                        difficulty="medium",
                        opportunity_score=70.0,
                    )
                )

        return questions[:8]

    async def _discover_from_paa(self, brand_input: BrandInput) -> List[DiscoveredQuestion]:
        """Discover from People Also Ask."""
        questions = []

        # Simulate PAA questions (in production, would scrape Google SERP)
        prompt = f"""Generate 8 "People Also Ask" style questions for {brand_input.brand_name or brand_input.categories[0]}.

These should be:
- Common follow-up questions
- Natural language
- Mix of different question types (what, how, why, when)

Example for "Headphones":
- What headphones are best for gaming?
- How do I connect Bluetooth headphones to my TV?
- Why do my headphones keep disconnecting?"""

        response = await self.llm.generate(prompt, temperature=0.7, max_tokens=400)

        lines = response.strip().split("\n")
        for line in lines:
            line = line.strip().lstrip("-*•").strip()
            if len(line) > 10 and "?" in line:
                questions.append(
                    DiscoveredQuestion(
                        question=line,
                        source="paa",
                        frequency=12,
                        trend_direction="stable",
                        answered_by_competitors=True,
                        search_volume=450,
                        intent="informational",
                        difficulty="easy",
                        opportunity_score=55.0,
                    )
                )

        return questions[:8]

    async def _generate_trending_questions(self, brand_input: BrandInput) -> List[DiscoveredQuestion]:
        """Generate trending questions."""
        questions = []

        prompt = f"""Generate 5 trending questions for {brand_input.categories[0] if brand_input.categories else 'this category'} that people are asking RIGHT NOW in 2024.

Focus on:
- New developments
- Recent controversies
- Emerging trends
- Latest innovations

Example for "Electric Cars":
- How much does it cost to charge a Tesla in 2024?
- Are solid-state batteries coming to EVs soon?
- Which electric SUV has the longest range?"""

        response = await self.llm.generate(prompt, temperature=0.9, max_tokens=300)

        lines = response.strip().split("\n")
        for line in lines:
            line = line.strip().lstrip("-*•").strip()
            if len(line) > 10 and "?" in line:
                questions.append(
                    DiscoveredQuestion(
                        question=line,
                        source="trending",
                        frequency=20,
                        trend_direction="rising",
                        answered_by_competitors=False,
                        search_volume=1200,
                        intent="commercial",
                        difficulty="medium",
                        opportunity_score=85.0,
                    )
                )

        return questions[:5]

    async def _discover_category_questions(self, brand_input: BrandInput) -> List[DiscoveredQuestion]:
        """Discover category-specific questions."""
        questions = []

        for category in brand_input.categories[:2]:
            prompt = f"""Generate 6 specific questions about choosing, using, or comparing {category}.

Include:
- Buying decision questions
- Usage/troubleshooting questions
- Comparison questions

Example for "Coffee Makers":
- What's the difference between drip and pour-over coffee?
- How often should I clean my coffee maker?
- Which coffee maker makes the hottest coffee?"""

            response = await self.llm.generate(prompt, temperature=0.8, max_tokens=350)

            lines = response.strip().split("\n")
            for line in lines:
                line = line.strip().lstrip("-*•").strip()
                if len(line) > 10 and "?" in line:
                    questions.append(
                        DiscoveredQuestion(
                            question=line,
                            source="forum",
                            frequency=7,
                            trend_direction="stable",
                            answered_by_competitors=False,
                            intent="commercial",
                            difficulty="medium",
                            opportunity_score=72.0,
                        )
                    )

        return questions[:12]

    def _deduplicate_questions(self, questions: List[DiscoveredQuestion]) -> List[DiscoveredQuestion]:
        """Remove duplicate or very similar questions."""
        unique = []
        seen_questions = set()

        for q in questions:
            # Normalize question text
            normalized = q.question.lower().strip().rstrip("?")

            # Check if similar question exists
            if normalized not in seen_questions:
                unique.append(q)
                seen_questions.add(normalized)

        return unique

    def _cluster_questions(self, questions: List[DiscoveredQuestion]) -> List[QuestionCluster]:
        """Cluster questions by theme."""
        # Simple keyword-based clustering
        clusters = {
            "Buying & Selection": [],
            "Usage & How-To": [],
            "Comparisons": [],
            "Problems & Troubleshooting": [],
            "Benefits & Features": [],
            "Other": [],
        }

        for q in questions:
            q_lower = q.question.lower()

            if any(word in q_lower for word in ["best", "choose", "which", "should i buy", "recommend"]):
                clusters["Buying & Selection"].append(q)
            elif any(word in q_lower for word in ["how", "use", "setup", "install", "configure"]):
                clusters["Usage & How-To"].append(q)
            elif any(word in q_lower for word in ["vs", "versus", "compare", "difference", "better than"]):
                clusters["Comparisons"].append(q)
            elif any(word in q_lower for word in ["problem", "issue", "fix", "troubleshoot", "not working"]):
                clusters["Problems & Troubleshooting"].append(q)
            elif any(word in q_lower for word in ["benefit", "advantage", "why", "what does"]):
                clusters["Benefits & Features"].append(q)
            else:
                clusters["Other"].append(q)

        # Build cluster objects
        cluster_objects = []
        for theme, qs in clusters.items():
            if qs:
                total_vol = sum(q.search_volume or 0 for q in qs)
                avg_score = sum(q.opportunity_score for q in qs) / len(qs)

                priority = "high" if avg_score > 75 else "medium" if avg_score > 50 else "low"

                cluster_objects.append(
                    QuestionCluster(
                        theme=theme,
                        questions=qs,
                        total_volume=total_vol,
                        priority=priority,
                    )
                )

        return cluster_objects


question_discovery_engine = QuestionDiscoveryEngine()
