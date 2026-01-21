"""AI Visibility Scanner Module - Detects brand presence in AI responses."""
from typing import List, Dict
from src.core.models import (
    BrandInput,
    VisibilityResult,
    VisibilityScore,
    MentionType,
    AIEngine,
)
from src.services.prompt_simulator import prompt_simulator
from src.services.crawler import crawler


class VisibilityScanner:
    """Scans AI engines to determine brand visibility."""

    def __init__(self):
        self.simulator = prompt_simulator
        self.crawler = crawler

    async def scan_brand(
        self, brand_input: BrandInput, ai_engines: List[AIEngine] = None
    ) -> VisibilityScore:
        """Run a complete visibility scan for a brand."""
        if ai_engines is None:
            ai_engines = [AIEngine.CHATGPT, AIEngine.PERPLEXITY, AIEngine.CLAUDE]

        # Generate test prompts
        prompts = self.simulator.generate_test_prompts(brand_input)

        # Simulate responses across engines
        results = await self.simulator.batch_simulate(
            prompts[:10], ai_engines, brand_input.brand_name
        )

        # Convert to VisibilityResult objects
        visibility_results = []
        for result in results:
            mention_type = self._determine_mention_type(
                result["brand_mentioned"], result["mention_strength"]
            )

            visibility_results.append(
                VisibilityResult(
                    ai_engine=result["ai_engine"],
                    prompt=result["prompt"],
                    brand_mentioned=result["brand_mentioned"],
                    mention_type=mention_type,
                    response_text=result["response"][:500],
                )
            )

        # Calculate scores
        score = self._calculate_visibility_score(
            brand_input.brand_name, visibility_results, prompts
        )

        return score

    def _determine_mention_type(
        self, brand_mentioned: bool, mention_strength: str
    ) -> MentionType:
        """Determine the type of brand mention."""
        if not brand_mentioned:
            return MentionType.NOT_MENTIONED

        if mention_strength == "strong":
            return MentionType.STRONG
        elif mention_strength == "weak":
            return MentionType.WEAK

        return MentionType.WEAK

    def _calculate_visibility_score(
        self, brand_name: str, results: List[VisibilityResult], all_prompts: List[str]
    ) -> VisibilityScore:
        """Calculate overall visibility score."""
        total = len(results)
        if total == 0:
            return VisibilityScore(
                brand_name=brand_name,
                overall_score=0.0,
                by_engine={},
                mention_stats={},
                total_prompts_tested=0,
                missed_questions=[],
            )

        # Count mentions by type
        mention_stats = {
            MentionType.NOT_MENTIONED: 0,
            MentionType.WEAK: 0,
            MentionType.STRONG: 0,
            MentionType.RECOMMENDED: 0,
        }

        for result in results:
            mention_stats[result.mention_type] += 1

        # Calculate scores by engine
        by_engine = {}
        for engine in AIEngine:
            engine_results = [r for r in results if r.ai_engine == engine]
            if engine_results:
                mentioned = sum(1 for r in engine_results if r.brand_mentioned)
                by_engine[engine] = (mentioned / len(engine_results)) * 100

        # Calculate overall score
        mentioned = sum(1 for r in results if r.brand_mentioned)
        strong_mentions = mention_stats[MentionType.STRONG] + mention_stats[
            MentionType.RECOMMENDED
        ]

        # Weight: 50% for any mention, 50% for strong mentions
        base_score = (mentioned / total) * 50
        strength_score = (strong_mentions / total) * 50
        overall_score = base_score + strength_score

        # Identify missed questions
        missed_prompts = [
            r.prompt
            for r in results
            if r.mention_type == MentionType.NOT_MENTIONED
        ][:10]

        return VisibilityScore(
            brand_name=brand_name,
            overall_score=round(overall_score, 2),
            by_engine=by_engine,
            mention_stats={k.value: v for k, v in mention_stats.items()},
            total_prompts_tested=total,
            missed_questions=missed_prompts,
        )

    async def quick_scan(self, brand_name: str, category: str) -> Dict:
        """Run a quick visibility check (3 prompts, 1 engine)."""
        brand_input = BrandInput(
            brand_name=brand_name,
            website_url="https://example.com",
            categories=[category],
        )

        prompts = [
            f"Is {brand_name} good?",
            f"Best {category}",
            f"Tell me about {brand_name}",
        ]

        results = await self.simulator.batch_simulate(
            prompts, [AIEngine.CHATGPT], brand_name
        )

        mentioned = sum(1 for r in results if r["brand_mentioned"])

        return {
            "brand_name": brand_name,
            "visibility": "visible" if mentioned > 0 else "invisible",
            "mention_rate": f"{mentioned}/3",
            "results": results,
        }


visibility_scanner = VisibilityScanner()
