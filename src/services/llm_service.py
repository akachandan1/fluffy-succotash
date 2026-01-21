"""LLM service for multi-provider AI interactions."""
import asyncio
from typing import List, Dict, Optional
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from src.core.config import settings
from tenacity import retry, stop_after_attempt, wait_exponential


class LLMService:
    """Service for interacting with multiple LLM providers."""

    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None

        if settings.openai_api_key:
            self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)

        if settings.anthropic_api_key:
            self.anthropic_client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """Generate text using the specified model."""
        model = model or settings.default_llm_model

        try:
            if "gpt" in model.lower() and self.openai_client:
                return await self._generate_openai(prompt, model, temperature, max_tokens)
            elif "claude" in model.lower() and self.anthropic_client:
                return await self._generate_anthropic(prompt, model, temperature, max_tokens)
            else:
                raise ValueError(f"Unsupported model: {model}")
        except Exception as e:
            raise Exception(f"LLM generation failed: {str(e)}")

    async def _generate_openai(
        self, prompt: str, model: str, temperature: float, max_tokens: int
    ) -> str:
        """Generate using OpenAI."""
        response = await self.openai_client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content

    async def _generate_anthropic(
        self, prompt: str, model: str, temperature: float, max_tokens: int
    ) -> str:
        """Generate using Anthropic."""
        response = await self.anthropic_client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    async def generate_batch(
        self,
        prompts: List[str],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> List[str]:
        """Generate responses for multiple prompts concurrently."""
        tasks = [
            self.generate(prompt, model, temperature, max_tokens) for prompt in prompts
        ]
        return await asyncio.gather(*tasks)

    async def extract_structured(
        self, prompt: str, schema: Dict, model: Optional[str] = None
    ) -> Dict:
        """Extract structured data using function calling."""
        model = model or settings.default_llm_model

        if "gpt" in model.lower() and self.openai_client:
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                functions=[{"name": "extract_data", "parameters": schema}],
                function_call={"name": "extract_data"},
            )
            return eval(response.choices[0].message.function_call.arguments)

        # Fallback for other models
        result = await self.generate(
            f"{prompt}\n\nRespond with valid JSON matching this schema: {schema}",
            model=model,
        )
        import json
        return json.loads(result)


llm_service = LLMService()
