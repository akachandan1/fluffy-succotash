"""API routes for AEO App."""
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from src.core.models import (
    BrandInput,
    ScanRequest,
    ScanResult,
    AIEngine,
)
from src.modules.visibility_scanner import visibility_scanner
from src.modules.gap_analyzer import gap_analyzer
from src.modules.content_generator import content_generator
from src.modules.product_optimizer import product_optimizer
from src.modules.competitive_intelligence import competitive_intelligence
from src.modules.monitoring import monitoring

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
