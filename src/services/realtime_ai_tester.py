"""Real-time AI API Testing - Test actual AI engines in real-time."""
import time
import asyncio
from typing import List, Dict
import openai
import anthropic
from src.core.models import AIEngine, RealTimeAPITest, CitationSource
from src.core.config import settings


class RealtimeAITester:
    """Tests actual AI APIs in real-time for accurate results."""

    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        self._init_clients()

    def _init_clients(self):
        """Initialize AI API clients."""
        if settings.openai_api_key:
            self.openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)

        if settings.anthropic_api_key:
            self.anthropic_client = anthropic.AsyncAnthropic(
                api_key=settings.anthropic_api_key
            )

    async def test_all_engines(
        self, prompts: List[str], brand_name: str
    ) -> List[RealTimeAPITest]:
        """Test prompts across all available AI engines."""
        results = []

        # Test each prompt on each engine
        for prompt in prompts:
            # ChatGPT
            if self.openai_client:
                gpt4_result = await self._test_chatgpt(prompt, brand_name, "gpt-4-turbo-preview")
                if gpt4_result:
                    results.append(gpt4_result)

                gpt4o_result = await self._test_chatgpt(prompt, brand_name, "gpt-4o")
                if gpt4o_result:
                    results.append(gpt4o_result)

            # Claude
            if self.anthropic_client:
                claude_result = await self._test_claude(prompt, brand_name, "claude-3-5-sonnet-20241022")
                if claude_result:
                    results.append(claude_result)

            # Small delay to avoid rate limits
            await asyncio.sleep(0.5)

        return results

    async def _test_chatgpt(
        self, prompt: str, brand_name: str, model: str
    ) -> RealTimeAPITest:
        """Test ChatGPT API."""
        try:
            start_time = time.time()

            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500,
            )

            latency = (time.time() - start_time) * 1000  # ms

            response_text = response.choices[0].message.content
            tokens_used = response.usage.total_tokens

            # Calculate cost
            cost = self._calculate_openai_cost(model, tokens_used)

            # Check if brand mentioned
            brand_mentioned = brand_name.lower() in response_text.lower()

            # Extract citations
            citations = self._extract_citations_from_response(response_text)

            return RealTimeAPITest(
                ai_engine=AIEngine.CHATGPT,
                model=model,
                prompt=prompt,
                response=response_text,
                brand_mentioned=brand_mentioned,
                citations=citations,
                latency_ms=round(latency, 2),
                tokens_used=tokens_used,
                cost_usd=cost,
            )

        except Exception as e:
            print(f"ChatGPT API error: {e}")
            return None

    async def _test_claude(
        self, prompt: str, brand_name: str, model: str
    ) -> RealTimeAPITest:
        """Test Claude API."""
        try:
            start_time = time.time()

            response = await self.anthropic_client.messages.create(
                model=model,
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )

            latency = (time.time() - start_time) * 1000  # ms

            response_text = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens

            # Calculate cost
            cost = self._calculate_anthropic_cost(model, response.usage.input_tokens, response.usage.output_tokens)

            # Check if brand mentioned
            brand_mentioned = brand_name.lower() in response_text.lower()

            # Extract citations
            citations = self._extract_citations_from_response(response_text)

            return RealTimeAPITest(
                ai_engine=AIEngine.CLAUDE,
                model=model,
                prompt=prompt,
                response=response_text,
                brand_mentioned=brand_mentioned,
                citations=citations,
                latency_ms=round(latency, 2),
                tokens_used=tokens_used,
                cost_usd=cost,
            )

        except Exception as e:
            print(f"Claude API error: {e}")
            return None

    def _extract_citations_from_response(self, response_text: str) -> List[CitationSource]:
        """Extract citations from response."""
        import re

        citations = []

        # Look for URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, response_text)

        for i, url in enumerate(urls, 1):
            # Get context around URL
            url_pos = response_text.find(url)
            context_start = max(0, url_pos - 50)
            context_end = min(len(response_text), url_pos + 50)
            context = response_text[context_start:context_end]

            citations.append(
                CitationSource(
                    url=url,
                    position=i,
                    context=context,
                    is_primary=i <= 2,  # First 2 are primary
                    sentiment="neutral",
                )
            )

        return citations

    def _calculate_openai_cost(self, model: str, tokens: int) -> float:
        """Calculate OpenAI API cost."""
        # Pricing as of 2024 (per 1M tokens)
        pricing = {
            "gpt-4-turbo-preview": {"input": 10.00, "output": 30.00},
            "gpt-4o": {"input": 2.50, "output": 10.00},
            "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
        }

        if model not in pricing:
            return 0.0

        # Simplified: assume 60/40 split input/output
        input_tokens = int(tokens * 0.6)
        output_tokens = int(tokens * 0.4)

        cost = (
            (input_tokens / 1_000_000) * pricing[model]["input"] +
            (output_tokens / 1_000_000) * pricing[model]["output"]
        )

        return round(cost, 6)

    def _calculate_anthropic_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate Anthropic API cost."""
        # Pricing as of 2024 (per 1M tokens)
        pricing = {
            "claude-3-5-sonnet-20241022": {"input": 3.00, "output": 15.00},
            "claude-3-opus-20240229": {"input": 15.00, "output": 75.00},
            "claude-3-sonnet-20240229": {"input": 3.00, "output": 15.00},
        }

        if model not in pricing:
            return 0.0

        cost = (
            (input_tokens / 1_000_000) * pricing[model]["input"] +
            (output_tokens / 1_000_000) * pricing[model]["output"]
        )

        return round(cost, 6)

    async def batch_test_with_budget(
        self, prompts: List[str], brand_name: str, max_budget_usd: float = 1.0
    ) -> List[RealTimeAPITest]:
        """Test prompts with budget limit."""
        results = []
        total_cost = 0.0

        for prompt in prompts:
            # Test cheapest model first
            if self.openai_client and total_cost < max_budget_usd:
                result = await self._test_chatgpt(prompt, brand_name, "gpt-4o")
                if result:
                    results.append(result)
                    total_cost += result.cost_usd

            if total_cost >= max_budget_usd:
                break

            await asyncio.sleep(0.3)

        return results

    def get_cost_summary(self, tests: List[RealTimeAPITest]) -> Dict:
        """Get cost summary from tests."""
        total_cost = sum(t.cost_usd for t in tests)
        total_tokens = sum(t.tokens_used for t in tests)

        by_engine = {}
        for test in tests:
            engine = test.ai_engine.value
            if engine not in by_engine:
                by_engine[engine] = {"cost": 0.0, "tokens": 0, "count": 0}

            by_engine[engine]["cost"] += test.cost_usd
            by_engine[engine]["tokens"] += test.tokens_used
            by_engine[engine]["count"] += 1

        return {
            "total_cost_usd": round(total_cost, 4),
            "total_tokens": total_tokens,
            "total_tests": len(tests),
            "by_engine": by_engine,
            "avg_cost_per_test": round(total_cost / len(tests), 4) if tests else 0,
        }


realtime_ai_tester = RealtimeAITester()
