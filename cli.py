#!/usr/bin/env python3
"""CLI interface for AEO App."""
import asyncio
import argparse
import json
from src.core.models import BrandInput, AIEngine
from src.modules.visibility_scanner import visibility_scanner
from src.modules.gap_analyzer import gap_analyzer
from src.modules.content_generator import content_generator
from src.modules.product_optimizer import product_optimizer
from src.modules.competitive_intelligence import competitive_intelligence


async def run_scan(brand_name: str, website_url: str, categories: list = None):
    """Run a complete AEO scan via CLI."""
    print(f"\n🔍 Scanning {brand_name}...")

    brand_input = BrandInput(
        brand_name=brand_name,
        website_url=website_url,
        categories=categories or [],
    )

    # Visibility scan
    print("\n📊 Running visibility scan...")
    visibility_score = await visibility_scanner.scan_brand(brand_input)

    print(f"\n✅ Visibility Score: {visibility_score.overall_score}/100")
    print(f"   Prompts tested: {visibility_score.total_prompts_tested}")
    print(f"   Missed questions: {len(visibility_score.missed_questions)}")

    # Gap analysis
    print("\n🔧 Analyzing gaps...")
    gap_report = await gap_analyzer.analyze_gaps(brand_input, visibility_score)

    print(f"\n⚠️  Found {len(gap_report.gaps)} gaps:")
    for i, gap in enumerate(gap_report.gaps[:5], 1):
        print(f"   {i}. [{gap.severity.upper()}] {gap.gap_type}")
        print(f"      Fix: {gap.fix_recommendation}")

    # Generate content
    print("\n✍️  Generating AEO content...")
    content = await content_generator.generate_content(
        brand_input, gap_report, visibility_score
    )

    print(f"\n📝 Generated {len(content)} content pieces:")
    for item in content:
        print(f"   - {item.content_type}: {item.title}")
        print(f"     Placement: {item.placement_suggestion}")

    # Save results
    output_file = f"{brand_name.replace(' ', '_').lower()}_aeo_report.json"
    with open(output_file, "w") as f:
        json.dump(
            {
                "brand_name": brand_name,
                "visibility_score": visibility_score.dict(),
                "gap_report": gap_report.dict(),
                "generated_content": [c.dict() for c in content],
            },
            f,
            indent=2,
            default=str,
        )

    print(f"\n💾 Full report saved to: {output_file}")


async def quick_check(brand_name: str, category: str):
    """Quick visibility check."""
    print(f"\n🔍 Quick check for {brand_name} in {category}...")

    result = await visibility_scanner.quick_scan(brand_name, category)

    print(f"\n✅ Visibility: {result['visibility']}")
    print(f"   Mention rate: {result['mention_rate']}")


async def optimize_product(product_name: str, description: str, brand: str):
    """Optimize a single product."""
    print(f"\n🔧 Optimizing {product_name}...")

    optimization = await product_optimizer.optimize_single_product(
        product_name, description, brand
    )

    print(f"\n✅ Product Optimization:")
    print(f"   Problem it solves: {optimization.problem_it_solves}")
    print(f"   Best for: {', '.join(optimization.best_for)}")
    print(f"   When NOT to buy: {optimization.when_not_to_buy}")
    print(f"\n   AI Summary:\n   {optimization.ai_summary}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AEO App - Answer Engine Optimization for eCommerce brands"
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Scan command
    scan_parser = subparsers.add_parser("scan", help="Run full AEO scan")
    scan_parser.add_argument("brand_name", help="Brand name")
    scan_parser.add_argument("website_url", help="Brand website URL")
    scan_parser.add_argument(
        "--categories", nargs="+", help="Product categories", default=[]
    )

    # Quick check command
    quick_parser = subparsers.add_parser("quick", help="Quick visibility check")
    quick_parser.add_argument("brand_name", help="Brand name")
    quick_parser.add_argument("category", help="Product category")

    # Optimize product command
    product_parser = subparsers.add_parser("optimize", help="Optimize product")
    product_parser.add_argument("product_name", help="Product name")
    product_parser.add_argument("description", help="Product description")
    product_parser.add_argument("brand", help="Brand name")

    args = parser.parse_args()

    if args.command == "scan":
        asyncio.run(run_scan(args.brand_name, args.website_url, args.categories))
    elif args.command == "quick":
        asyncio.run(quick_check(args.brand_name, args.category))
    elif args.command == "optimize":
        asyncio.run(optimize_product(args.product_name, args.description, args.brand))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
