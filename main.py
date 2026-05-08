from __future__ import annotations

import argparse
import json
from pathlib import Path

from daily_ads_agent.config import load_settings
from daily_ads_agent.logging_utils import configure_logging
from daily_ads_agent.models import ResearchInput
from daily_ads_agent.workflow import DailyAdsPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CWT Daily Ads AI Agent")
    parser.add_argument("--product", required=True, help="Product name")
    parser.add_argument("--niche", required=True, help="Target niche")
    parser.add_argument("--country", default="US", help="Country code")
    parser.add_argument("--days-back", type=int, default=30, help="How many days back")
    parser.add_argument("--max-ads", type=int, default=30, help="Maximum ads to analyze")
    return parser.parse_args()


def main() -> None:
    configure_logging()
    args = parse_args()
    settings = load_settings()
    pipeline = DailyAdsPipeline(settings)
    request = ResearchInput(
        product=args.product,
        niche=args.niche,
        country=args.country,
        days_back=args.days_back,
        max_ads=args.max_ads,
    )
    artifacts = pipeline.run(request)
    Path("latest_artifacts.json").write_text(
        json.dumps({k: str(v) for k, v in artifacts.items()}, indent=2),
        encoding="utf-8",
    )
    print("Pipeline done. Artifacts:")
    for key, value in artifacts.items():
        print(f"- {key}: {value}")


if __name__ == "__main__":
    main()

