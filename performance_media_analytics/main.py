#!/usr/bin/env python3
"""
Performance Media Analytics Agent Suite - Main Entry Point

Usage:
    python main.py --query "Analyze our marketing performance"
    python main.py --interactive
    python main.py --demo
"""

import asyncio
import argparse
import sys
from loguru import logger

# Configure logging
logger.remove()
logger.add(sys.stderr, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}")


async def run_demo():
    """Run a demo analysis."""
    from agents.orchestrator import PerformanceMediaOrchestrator

    logger.info("Starting Performance Media Analytics Demo")
    logger.info("=" * 50)

    orchestrator = PerformanceMediaOrchestrator()

    demo_query = """
    Provide a comprehensive marketing performance analysis:
    1. What's the competitive landscape looking like?
    2. How are economic conditions affecting consumer behavior?
    3. What's our website performance trend?
    4. How are our paid media campaigns performing?
    5. What should we expect next month?
    6. What experiments should we prioritize?
    """

    logger.info("Running comprehensive analysis...")
    result = await orchestrator.analyze(demo_query, {})

    print("\n" + "=" * 60)
    print("PERFORMANCE MEDIA ANALYTICS - ANALYSIS RESULTS")
    print("=" * 60)
    print(f"\n📊 EXECUTIVE SUMMARY")
    print("-" * 40)
    print(result.summary)

    print(f"\n📈 KEY FINDINGS")
    print("-" * 40)
    for finding in result.findings:
        source = finding.get("source_agent", "Unknown")
        signal = finding.get("signal", "N/A")
        print(f"  • [{source}] Signal: {signal}")

    print(f"\n💡 RECOMMENDATIONS")
    print("-" * 40)
    for i, rec in enumerate(result.recommendations[:5], 1):
        print(f"  {i}. {rec}")

    print(f"\n📊 CONFIDENCE: {result.confidence}%")
    print(f"📁 DATA SOURCES: {', '.join(result.data_sources[:5])}")

    if result.metadata.get("conflicting_signals"):
        print(f"\n⚠️ CONFLICTING SIGNALS:")
        for conflict in result.metadata["conflicting_signals"]:
            print(f"  • {conflict}")

    print("\n" + "=" * 60)
    return result


async def run_interactive():
    """Run in interactive mode."""
    from agents.orchestrator import PerformanceMediaOrchestrator

    print("\n" + "=" * 60)
    print("Performance Media Analytics Agent - Interactive Mode")
    print("=" * 60)
    print("Type 'quit' or 'exit' to stop")
    print("Type 'help' for example queries\n")

    orchestrator = PerformanceMediaOrchestrator()

    example_queries = [
        "How are our paid search campaigns performing?",
        "What's the competitive landscape for our industry?",
        "Analyze website conversion rates",
        "What does consumer sentiment look like?",
        "Forecast next month's revenue",
        "Recommend A/B tests to run",
        "Give me a comprehensive marketing analysis",
    ]

    while True:
        try:
            query = input("\n🔍 You: ").strip()

            if not query:
                continue

            if query.lower() in ["quit", "exit", "q"]:
                print("\nGoodbye!")
                break

            if query.lower() == "help":
                print("\nExample queries:")
                for i, ex in enumerate(example_queries, 1):
                    print(f"  {i}. {ex}")
                continue

            logger.info("Processing query...")
            result = await orchestrator.analyze(query, {})

            print(f"\n🤖 Agent: {result.summary}")
            print(f"\n   Signal: {result.signal} | Confidence: {result.confidence}%")

            if result.recommendations:
                print("\n   Top Recommendations:")
                for rec in result.recommendations[:3]:
                    print(f"   • {rec}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            logger.error(f"Error: {e}")


async def run_query(query: str, ticker: str = None):
    """Run a single query analysis."""
    from agents.orchestrator import PerformanceMediaOrchestrator

    orchestrator = PerformanceMediaOrchestrator()

    context = {}
    if ticker:
        context["ticker"] = ticker
        context["brand"] = ticker

    result = await orchestrator.analyze(query, context)

    print(f"\n📊 Summary: {result.summary}")
    print(f"\n💡 Signal: {result.signal} | Confidence: {result.confidence}%")

    if result.recommendations:
        print("\n📋 Recommendations:")
        for i, rec in enumerate(result.recommendations[:5], 1):
            print(f"  {i}. {rec}")

    return result


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Performance Media Analytics Agent Suite",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --demo
  python main.py --interactive
  python main.py --query "How are our campaigns performing?"
  python main.py --query "Analyze competitor activity" --ticker "BRAND"
        """
    )
    parser.add_argument("--query", "-q", type=str, help="Query to analyze")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    parser.add_argument("--demo", "-d", action="store_true", help="Run demo analysis")
    parser.add_argument("--ticker", "-t", type=str, help="Brand/ticker to analyze")

    args = parser.parse_args()

    if args.demo:
        asyncio.run(run_demo())
    elif args.interactive:
        asyncio.run(run_interactive())
    elif args.query:
        asyncio.run(run_query(args.query, args.ticker))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
