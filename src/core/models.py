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


# ============================================================================
# ADVANCED FEATURES - Next-Level AEO
# ============================================================================


class CitationSource(BaseModel):
    """Citation information from AI response."""
    url: str
    position: int = Field(..., description="Citation number (1=first)")
    context: str = Field(..., description="Context where citation appears")
    is_primary: bool = Field(default=False, description="Primary vs secondary source")
    sentiment: Literal["authoritative", "neutral", "skeptical"] = "neutral"
    page_title: Optional[str] = None


class CitationAnalysis(BaseModel):
    """Citation tracking results."""
    brand_name: str
    total_citations: int
    cited_urls: List[CitationSource]
    uncited_pages: List[str] = Field(default_factory=list)
    citation_quality_score: float = Field(..., ge=0, le=100)
    competitor_comparison: Dict[str, int] = Field(default_factory=dict)
    recommendations: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DiscoveredQuestion(BaseModel):
    """Question discovered from various sources."""
    question: str
    source: Literal["reddit", "quora", "paa", "forum", "trending", "search_console"]
    frequency: int = Field(default=1, description="How often asked")
    trend_direction: Literal["rising", "stable", "declining"] = "stable"
    answered_by_competitors: bool = False
    search_volume: Optional[int] = None
    intent: Literal["informational", "commercial", "transactional", "navigational"] = "informational"
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    opportunity_score: float = Field(..., ge=0, le=100)


class QuestionCluster(BaseModel):
    """Grouped questions by theme."""
    theme: str
    questions: List[DiscoveredQuestion]
    total_volume: int
    priority: Literal["high", "medium", "low"]


class QuestionDiscoveryReport(BaseModel):
    """Complete question discovery results."""
    brand_name: str
    total_questions_found: int
    trending_questions: List[DiscoveredQuestion]
    unanswered_questions: List[DiscoveredQuestion]
    question_clusters: List[QuestionCluster]
    competitor_coverage_gap: float = Field(..., description="% of questions competitors don't answer")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class SchemaMarkup(BaseModel):
    """Schema.org markup found on page."""
    schema_type: str
    is_valid: bool
    errors: List[str] = Field(default_factory=list)
    completeness: float = Field(..., ge=0, le=100)
    json_ld: Optional[Dict] = None


class SchemaAuditResult(BaseModel):
    """Schema audit for a website."""
    url: str
    found_schemas: List[SchemaMarkup]
    missing_schemas: List[str]
    rich_snippet_opportunities: List[str]
    overall_score: float = Field(..., ge=0, le=100)
    generated_schemas: Dict[str, Dict] = Field(default_factory=dict)
    recommendations: List[str] = Field(default_factory=list)


class EntityRelationship(BaseModel):
    """Entity graph relationship."""
    entity: str
    relationship_type: Literal["category", "use_case", "competitor", "related_product", "mentioned_with"]
    strength: float = Field(..., ge=0, le=1, description="Relationship strength")
    co_occurrence_count: int = Field(default=0)


class EntityGraph(BaseModel):
    """Entity graph for brand."""
    brand_name: str
    relationships: List[EntityRelationship]
    key_associations: List[str]
    positioning_insights: List[str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class SemanticQuality(BaseModel):
    """Semantic quality of AI response."""
    prompt: str
    response_text: str
    brand_position: int = Field(..., description="Position in response (1=first)")
    context_quality: Literal["recommended", "positive", "neutral", "negative", "just_listed"] = "neutral"
    answer_completeness: float = Field(..., ge=0, le=100)
    sentiment_score: float = Field(..., ge=-1, le=1)
    key_phrases: List[str] = Field(default_factory=list)
    quality_score: float = Field(..., ge=0, le=100)


class KnowledgeBaseSource(BaseModel):
    """Knowledge base presence."""
    source: Literal["wikipedia", "wikidata", "google_knowledge_panel", "crunchbase", "linkedin", "dbpedia"]
    present: bool
    url: Optional[str] = None
    completeness: float = Field(..., ge=0, le=100)
    last_updated: Optional[datetime] = None
    issues: List[str] = Field(default_factory=list)


class KnowledgeBaseAudit(BaseModel):
    """Knowledge base presence audit."""
    brand_name: str
    sources: List[KnowledgeBaseSource]
    coverage_score: float = Field(..., ge=0, le=100)
    missing_sources: List[str]
    recommendations: List[str]


class IntentCluster(BaseModel):
    """Search intent cluster."""
    intent_type: Literal["informational", "commercial", "transactional", "navigational"]
    prompts: List[str]
    avg_visibility: float
    optimization_priority: Literal["high", "medium", "low"]


class EEATSignal(BaseModel):
    """E-E-A-T signal analysis."""
    signal_type: Literal["experience", "expertise", "authoritativeness", "trustworthiness"]
    present: bool
    strength: float = Field(..., ge=0, le=100)
    evidence: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)


class EEATAnalysis(BaseModel):
    """Complete E-E-A-T analysis."""
    brand_name: str
    signals: List[EEATSignal]
    overall_score: float = Field(..., ge=0, le=100)
    strengths: List[str]
    weaknesses: List[str]
    action_items: List[str]


class DistributionChannel(BaseModel):
    """Content distribution channel."""
    platform: str
    ai_index_rate: float = Field(..., ge=0, le=100, description="% of content indexed by AI")
    authority_score: float = Field(..., ge=0, le=100)
    recommended: bool
    best_content_types: List[str]
    estimated_reach: Optional[int] = None


class DistributionStrategy(BaseModel):
    """Content distribution recommendations."""
    brand_name: str
    high_priority_channels: List[DistributionChannel]
    website_strategy: Dict[str, str] = Field(default_factory=dict)
    syndication_opportunities: List[str]
    implementation_steps: List[str]


class RealTimeAPITest(BaseModel):
    """Real-time AI API test result."""
    ai_engine: AIEngine
    model: str
    prompt: str
    response: str
    brand_mentioned: bool
    citations: List[CitationSource] = Field(default_factory=list)
    latency_ms: float
    tokens_used: int
    cost_usd: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AdvancedScanResult(BaseModel):
    """Complete advanced scan with all next-level features."""
    brand_name: str

    # Core features
    visibility_score: VisibilityScore
    gap_report: AEOGapReport
    generated_content: List[GeneratedContent]
    product_optimizations: List[ProductOptimization]
    competitor_analysis: List[CompetitorAnalysis]

    # Advanced features
    citation_analysis: Optional[CitationAnalysis] = None
    question_discovery: Optional[QuestionDiscoveryReport] = None
    schema_audit: Optional[SchemaAuditResult] = None
    entity_graph: Optional[EntityGraph] = None
    semantic_quality: List[SemanticQuality] = Field(default_factory=list)
    knowledge_base_audit: Optional[KnowledgeBaseAudit] = None
    intent_clusters: List[IntentCluster] = Field(default_factory=list)
    eeat_analysis: Optional[EEATAnalysis] = None
    distribution_strategy: Optional[DistributionStrategy] = None
    real_time_tests: List[RealTimeAPITest] = Field(default_factory=list)

    timestamp: datetime = Field(default_factory=datetime.utcnow)
