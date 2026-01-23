"""API routes for AEO App."""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from src.core.models import (
    BrandInput,
    ScanRequest,
    ScanResult,
    AIEngine,
    AdvancedScanResult,
)
from src.modules.visibility_scanner import visibility_scanner
from src.modules.gap_analyzer import gap_analyzer
from src.modules.content_generator import content_generator
from src.modules.product_optimizer import product_optimizer
from src.modules.competitive_intelligence import competitive_intelligence
from src.modules.monitoring import monitoring
from src.modules.advanced_scanner import advanced_scanner
from src.services.citation_tracker import citation_tracker
from src.services.realtime_ai_tester import realtime_ai_tester
from src.services.question_discovery import question_discovery_engine
from src.services.schema_auditor import schema_auditor

router = APIRouter()


@router.post("/scan", response_model=ScanResult)
async def scan_brand(request: ScanRequest):
    """Run a complete AEO scan for a brand."""
    try:
        brand_input = request.brand_input

        # Determine AI engines to scan
        ai_engines = [AIEngine.CHATGPT, AIEngine.PERPLEXITY, AIEngine.CLAUDE]

        # Run visibility scan
        visibility_score = await visibility_scanner.scan_brand(
            brand_input, ai_engines
        )

        # Analyze gaps
        gap_report = await gap_analyzer.analyze_gaps(brand_input, visibility_score)

        # Generate content
        generated_content = await content_generator.generate_content(
            brand_input, gap_report, visibility_score
        )

        # Optimize products
        product_optimizations = await product_optimizer.optimize_products(brand_input)

        # Analyze competitors
        competitor_analysis = []
        if brand_input.competitor_urls:
            competitor_analysis = await competitive_intelligence.analyze_competitors(
                brand_input, ai_engines
            )

        # Track in monitoring
        await monitoring.track_visibility(brand_input, ai_engines)

        return ScanResult(
            brand_name=brand_input.brand_name,
            visibility_score=visibility_score,
            gap_report=gap_report,
            generated_content=generated_content,
            product_optimizations=product_optimizations,
            competitor_analysis=competitor_analysis,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/visibility/{brand_name}")
async def get_visibility(brand_name: str):
    """Get current visibility score for a brand."""
    try:
        dashboard_data = monitoring.get_dashboard_data(brand_name)
        return dashboard_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/visibility/{brand_name}/trend")
async def get_visibility_trend(brand_name: str, days: int = 30):
    """Get visibility trend over time."""
    try:
        trend = monitoring.get_visibility_trend(brand_name, days)
        return {"brand_name": brand_name, "trend": trend}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/visibility/{brand_name}/alerts")
async def get_alerts(brand_name: str):
    """Get visibility alerts for a brand."""
    try:
        alerts = monitoring.detect_changes(brand_name, threshold=10.0)
        return {"brand_name": brand_name, "alerts": alerts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/quick-scan")
async def quick_scan(brand_name: str, category: str):
    """Run a quick visibility check."""
    try:
        result = await visibility_scanner.quick_scan(brand_name, category)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-content")
async def generate_content_endpoint(brand_input: BrandInput):
    """Generate AEO-optimized content for a brand."""
    try:
        # Run quick scan first
        visibility_score = await visibility_scanner.scan_brand(brand_input)
        gap_report = await gap_analyzer.analyze_gaps(brand_input, visibility_score)

        # Generate content
        generated_content = await content_generator.generate_content(
            brand_input, gap_report, visibility_score
        )

        return {"brand_name": brand_input.brand_name, "content": generated_content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/optimize-product")
async def optimize_product_endpoint(
    product_name: str, product_description: str, brand_name: str
):
    """Optimize a single product."""
    try:
        optimization = await product_optimizer.optimize_single_product(
            product_name, product_description, brand_name
        )
        return optimization
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "AEO App"}


# ============================================================================
# ADVANCED FEATURES - Next-Level AEO Endpoints
# ============================================================================


@router.post("/advanced-scan", response_model=AdvancedScanResult)
async def advanced_scan(
    brand_input: BrandInput,
    scan_depth: str = "standard",
    enable_real_time_api: bool = False,
):
    """Run complete advanced scan with all next-level features."""
    try:
        result = await advanced_scanner.run_advanced_scan(
            brand_input, scan_depth, enable_real_time_api
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/advanced-scan/quick", response_model=AdvancedScanResult)
async def quick_advanced_scan(brand_input: BrandInput):
    """Run quick advanced scan (essential features only)."""
    try:
        result = await advanced_scanner.quick_advanced_scan(brand_input)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/advanced-scan/{brand_name}/summary")
async def get_scan_summary(brand_name: str):
    """Get summary of most recent advanced scan."""
    try:
        # In production, would retrieve from database
        return {
            "message": "Scan summary endpoint",
            "brand_name": brand_name,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/citations/analyze")
async def analyze_citations(brand_input: BrandInput):
    """Analyze citation presence in AI responses."""
    try:
        # Run basic visibility scan to get responses
        visibility_score = await visibility_scanner.scan_brand(brand_input)

        # Analyze citations
        ai_responses = []  # Would extract from visibility results
        citation_analysis = await citation_tracker.analyze_citations(
            brand_input, ai_responses
        )

        return citation_analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/questions/discover")
async def discover_questions(brand_input: BrandInput, depth: str = "standard"):
    """Discover questions people are asking about your category."""
    try:
        report = await question_discovery_engine.discover_questions(brand_input, depth)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/questions/trending")
async def get_trending_questions(category: str, limit: int = Query(default=20, le=100)):
    """Get trending questions for a category."""
    try:
        brand_input = BrandInput(
            brand_name="",
            website_url="https://example.com",
            categories=[category],
        )
        report = await question_discovery_engine.discover_questions(brand_input, "quick")

        trending = report.trending_questions[:limit]
        return {"category": category, "trending_questions": trending}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/schema/audit")
async def audit_schema(brand_input: BrandInput):
    """Audit structured data markup on website."""
    try:
        audit_result = await schema_auditor.audit_site(brand_input)
        return audit_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schema/generate/{schema_type}")
async def generate_schema(schema_type: str, brand_name: str, website_url: str):
    """Generate specific schema markup."""
    try:
        brand_input = BrandInput(
            brand_name=brand_name,
            website_url=website_url,
            categories=[],
        )

        audit_result = await schema_auditor.audit_site(brand_input)

        if schema_type in audit_result.generated_schemas:
            return {
                "schema_type": schema_type,
                "schema": audit_result.generated_schemas[schema_type],
            }
        else:
            raise HTTPException(status_code=404, detail=f"Schema type {schema_type} not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/realtime/test")
async def test_realtime_apis(
    prompts: List[str],
    brand_name: str,
    max_budget_usd: float = Query(default=0.50, le=5.0),
):
    """Test actual AI APIs in real-time."""
    try:
        results = await realtime_ai_tester.batch_test_with_budget(
            prompts, brand_name, max_budget_usd
        )

        cost_summary = realtime_ai_tester.get_cost_summary(results)

        return {
            "tests": results,
            "cost_summary": cost_summary,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/eeat/analyze")
async def analyze_eeat(brand_input: BrandInput):
    """Analyze E-E-A-T signals."""
    try:
        from src.modules.advanced_analyzer import advanced_analyzer

        eeat_analysis = await advanced_analyzer.analyze_eeat(brand_input)
        return eeat_analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/knowledge-base/audit")
async def audit_knowledge_bases(brand_input: BrandInput):
    """Audit knowledge base presence."""
    try:
        from src.modules.advanced_analyzer import advanced_analyzer

        kb_audit = await advanced_analyzer.audit_knowledge_bases(brand_input)
        return kb_audit
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/distribution/strategy")
async def get_distribution_strategy(brand_input: BrandInput):
    """Get content distribution strategy."""
    try:
        from src.modules.advanced_analyzer import advanced_analyzer

        strategy = advanced_analyzer.generate_distribution_strategy(brand_input)
        return strategy
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/features")
async def get_features():
    """Get list of available features."""
    return {
        "core_features": [
            "AI Visibility Scanner",
            "AEO Gap Analyzer",
            "Content Generator",
            "Product Optimizer",
            "Competitive Intelligence",
            "Monitoring & Trends",
        ],
        "advanced_features": [
            "Citation Tracking & Source Attribution",
            "Real-time AI API Testing",
            "Proactive Question Discovery",
            "Structured Data Audit & Schema Generator",
            "Entity Graph Mapping",
            "Semantic Answer Quality Scoring",
            "Knowledge Base Presence Audit",
            "Search Intent Clustering",
            "E-E-A-T Signal Analyzer",
            "Content Distribution Intelligence",
        ],
        "total_features": 16,
        "version": "2.0.0 - Advanced",
    }
