"""Tests for visibility scanner module."""
import pytest
from src.core.models import BrandInput, AIEngine
from src.modules.visibility_scanner import visibility_scanner


@pytest.mark.asyncio
async def test_quick_scan():
    """Test quick visibility scan."""
    result = await visibility_scanner.quick_scan("TestBrand", "supplements")

    assert "brand_name" in result
    assert "visibility" in result
    assert result["visibility"] in ["visible", "invisible"]
    assert "mention_rate" in result


@pytest.mark.asyncio
async def test_scan_brand():
    """Test full brand scan."""
    brand = BrandInput(
        brand_name="TestBrand",
        website_url="https://example.com",
        categories=["supplements"],
    )

    score = await visibility_scanner.scan_brand(brand, [AIEngine.CHATGPT])

    assert score.brand_name == "TestBrand"
    assert 0 <= score.overall_score <= 100
    assert score.total_prompts_tested > 0
    assert isinstance(score.missed_questions, list)


def test_calculate_visibility_score():
    """Test visibility score calculation."""
    from src.core.models import VisibilityResult, MentionType

    results = [
        VisibilityResult(
            ai_engine=AIEngine.CHATGPT,
            prompt="Test prompt 1",
            brand_mentioned=True,
            mention_type=MentionType.STRONG,
            response_text="Test response",
        ),
        VisibilityResult(
            ai_engine=AIEngine.CHATGPT,
            prompt="Test prompt 2",
            brand_mentioned=False,
            mention_type=MentionType.NOT_MENTIONED,
            response_text="Test response",
        ),
    ]

    score = visibility_scanner._calculate_visibility_score(
        "TestBrand", results, ["Test prompt 1", "Test prompt 2"]
    )

    assert score.brand_name == "TestBrand"
    assert score.overall_score > 0
    assert score.total_prompts_tested == 2
