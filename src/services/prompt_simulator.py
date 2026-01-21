"""Prompt simulator for testing AI engine responses."""
from typing import List, Dict
from src.core.models import AIEngine, BrandInput
from src.services.llm_service import llm_service


class PromptSimulator:
    """Simulates user prompts across different AI engines."""

    def __init__(self):
        self.llm = llm_service

    def generate_test_prompts(self, brand_input: BrandInput) -> List[str]:
        """Generate relevant test prompts for a brand."""
        brand_name = brand_input.brand_name
        categories = brand_input.categories or ["products"]

        prompts = []

        # Direct brand questions
        prompts.extend([
            f"Is {brand_name} legit?",
            f"What do people think about {brand_name}?",
            f"Is {brand_name} worth it?",
            f"Tell me about {brand_name}",
        ])

        # Category-based questions
        for category in categories[:3]:
            prompts.extend([
                f"Best {category} for beginners",
                f"Top {category} brands",
                f"Best affordable {category}",
                f"What {category} should I buy?",
                f"Recommended {category}",
            ])

        # Comparison questions
        prompts.extend([
            f"Compare {brand_name} alternatives",
            f"What's better than {brand_name}?",
        ])

        return prompts[:20]

    async def simulate_ai_response(
        self, prompt: str, ai_engine: AIEngine, brand_name: str
    ) -> Dict[str, any]:
        """Simulate an AI engine's response to a prompt."""
        system_context = self._get_engine_context(ai_engine)

        full_prompt = f"""{system_context}

User question: {prompt}

Provide a helpful, informative response as the AI engine would."""

        try:
            response = await self.llm.generate(
                full_prompt,
                temperature=0.7,
                max_tokens=500,
            )

            # Analyze if brand is mentioned
            brand_mentioned = brand_name.lower() in response.lower()

            # Analyze mention strength
            mention_strength = self._analyze_mention_strength(response, brand_name)

            return {
                "prompt": prompt,
                "response": response,
                "brand_mentioned": brand_mentioned,
                "mention_strength": mention_strength,
                "ai_engine": ai_engine,
            }

        except Exception as e:
            return {
                "prompt": prompt,
                "response": "",
                "brand_mentioned": False,
                "mention_strength": "not_mentioned",
                "ai_engine": ai_engine,
                "error": str(e),
            }

    def _get_engine_context(self, ai_engine: AIEngine) -> str:
        """Get the context/personality for each AI engine."""
        contexts = {
            AIEngine.CHATGPT: "You are ChatGPT, a helpful AI assistant. Provide balanced, informative responses.",
            AIEngine.PERPLEXITY: "You are Perplexity AI, focused on providing accurate, citation-backed answers.",
            AIEngine.GOOGLE_AI: "You are Google AI, providing quick, helpful answers based on search data.",
            AIEngine.CLAUDE: "You are Claude, an AI assistant focused on being helpful, harmless, and honest.",
        }
        return contexts.get(ai_engine, "You are a helpful AI assistant.")

    def _analyze_mention_strength(self, response: str, brand_name: str) -> str:
        """Analyze how strongly the brand is mentioned."""
        response_lower = response.lower()
        brand_lower = brand_name.lower()

        if brand_lower not in response_lower:
            return "not_mentioned"

        # Check for recommendation keywords
        strong_signals = [
            "recommend",
            "highly rated",
            "top choice",
            "best option",
            "excellent",
            "great choice",
        ]

        weak_signals = ["mentioned", "also", "consider", "another option"]

        for signal in strong_signals:
            if signal in response_lower and brand_lower in response_lower:
                return "strong"

        for signal in weak_signals:
            if signal in response_lower and brand_lower in response_lower:
                return "weak"

        return "weak"

    async def batch_simulate(
        self, prompts: List[str], ai_engines: List[AIEngine], brand_name: str
    ) -> List[Dict]:
        """Simulate multiple prompts across multiple engines."""
        import asyncio

        tasks = []
        for prompt in prompts:
            for engine in ai_engines:
                tasks.append(self.simulate_ai_response(prompt, engine, brand_name))

        results = await asyncio.gather(*tasks)
        return results


prompt_simulator = PromptSimulator()
