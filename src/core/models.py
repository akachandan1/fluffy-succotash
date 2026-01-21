"""Core data models."""
from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional, Dict, Literal
from datetime import datetime
from enum import Enum


class MentionType(str, Enum):
    """Type of brand mention in AI responses."""
    NOT_MENTIONED = "not_mentioned"
    WEAK = "weak"
    STRONG = "strong"
    RECOMMENDED = "recommended"


class AIEngine(str, Enum):
    """Supported AI search engines."""
    CHATGPT = "chatgpt"
    PERPLEXITY = "perplexity"
    GOOGLE_AI = "google_ai_overviews"
    CLAUDE = "claude"


class BrandInput(BaseModel):
    """Input model for brand onboarding."""
    brand_name: str = Field(..., description="Brand name")
    website_url: HttpUrl = Field(..., description="Brand website URL")
    product_catalog_url: Optional[HttpUrl] = None
    faq_url: Optional[HttpUrl] = None
    blog_url: Optional[HttpUrl] = None
    competitor_urls: List[HttpUrl] = Field(default_factory=list)
    categories: List[str] = Field(default_factory=list, description="Product categories")


class VisibilityResult(BaseModel):
    """Result from AI visibility scan."""
    ai_engine: AIEngine
    prompt: str
    brand_mentioned: bool
    mention_type: MentionType
    response_text: str
    position: Optional[int] = None
    accuracy: bool = True
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class VisibilityScore(BaseModel):
    """Overall visibility score for a brand."""
    brand_name: str
    overall_score: float = Field(..., ge=0, le=100)
    by_engine: Dict[AIEngine, float]
    mention_stats: Dict[MentionType, int]
    total_prompts_tested: int
    missed_questions: List[str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AEOGap(BaseModel):
    """Identified gap in AEO optimization."""
    gap_type: str
    severity: Literal["high", "medium", "low"]
    description: str
    impact_score: float = Field(..., ge=0, le=100)
    fix_recommendation: str
    affected_prompts: List[str] = Field(default_factory=list)


class AEOGapReport(BaseModel):
    """Complete gap analysis report."""
    brand_name: str
    gaps: List[AEOGap]
    priority_fixes: List[str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class GeneratedContent(BaseModel):
    """AI-optimized content generated for brand."""
    content_type: Literal["faq", "comparison", "best_for", "credibility", "product_explainer"]
    title: str
    content: str
    target_prompts: List[str]
    schema_markup: Optional[Dict] = None
    placement_suggestion: str


class ProductOptimization(BaseModel):
    """Optimization data for a product."""
    product_name: str
    product_url: Optional[HttpUrl] = None
    problem_it_solves: str
    best_for: List[str]
    better_than_alternatives: str
    when_not_to_buy: str
    ai_summary: str
    recommended_when: List[str]


class CompetitorAnalysis(BaseModel):
    """Competitive intelligence result."""
    competitor_brand: str
    visibility_score: float
    mention_frequency: int
    language_patterns: List[str]
    content_formats: List[str]
    authority_signals: List[str]
    replication_plan: List[str]


class MonitoringAlert(BaseModel):
    """Alert for visibility changes."""
    alert_type: Literal["visibility_drop", "visibility_gain", "new_question", "competitor_gain"]
    severity: Literal["high", "medium", "low"]
    message: str
    data: Dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ScanRequest(BaseModel):
    """Request to scan a brand."""
    brand_input: BrandInput
    scan_depth: Literal["quick", "standard", "deep"] = "standard"


class ScanResult(BaseModel):
    """Complete scan result."""
    brand_name: str
    visibility_score: VisibilityScore
    gap_report: AEOGapReport
    generated_content: List[GeneratedContent]
    product_optimizations: List[ProductOptimization]
    competitor_analysis: List[CompetitorAnalysis]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
