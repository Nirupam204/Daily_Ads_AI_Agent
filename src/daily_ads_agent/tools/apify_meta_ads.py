from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


class ApifyMetaAdsClient:
    def __init__(self, api_token: str, actor_id: str) -> None:
        self.api_token = api_token
        self.actor_id = actor_id
        self.base_url = "https://api.apify.com/v2"

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3))
    def fetch_ads(
        self,
        product: str,
        niche: str,
        country: str,
        days_back: int = 30,
        max_ads: int = 30,
    ) -> list[dict[str, Any]]:
        if not self.api_token:
            logger.warning("APIFY_API_TOKEN is missing; using mock ad data.")
            return self._mock_ads(product, niche, max_ads)

        started_after = (
            datetime.now(tz=timezone.utc) - timedelta(days=days_back)
        ).strftime("%Y-%m-%d")
        run_input = {
            "searchTerms": [product, niche, f"{product} {niche}"],
            "countries": [country],
            "adActiveStatus": "ACTIVE",
            "mediaType": "ALL",
            "maxItems": max_ads,
            "startDateMin": started_after,
        }
        logger.info("Running Apify actor %s", self.actor_id)
        run_resp = requests.post(
            f"{self.base_url}/acts/{self.actor_id}/runs",
            params={"token": self.api_token},
            json=run_input,
            timeout=60,
        )
        run_resp.raise_for_status()
        run_data = run_resp.json()
        dataset_id = run_data["data"]["defaultDatasetId"]

        items_resp = requests.get(
            f"{self.base_url}/datasets/{dataset_id}/items",
            params={"token": self.api_token, "limit": max_ads, "clean": "true"},
            timeout=60,
        )
        items_resp.raise_for_status()
        ads: list[dict[str, Any]] = items_resp.json()
        if not ads:
            logger.warning("Apify returned no ads; using mock fallback.")
            return self._mock_ads(product, niche, max_ads)
        return ads

    def save_ads_json(self, ads: list[dict[str, Any]], output_path: Path) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as f:
            json.dump(ads, f, ensure_ascii=False, indent=2)
        logger.info("Saved %s ads to %s", len(ads), output_path)

    @staticmethod
    def _mock_ads(product: str, niche: str, max_ads: int) -> list[dict[str, Any]]:
        now = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
        samples = []
        for idx in range(min(max_ads, 12)):
            samples.append(
                {
                    "id": f"mock-{idx + 1}",
                    "pageName": "Example Trading Page",
                    "adCreationTime": now,
                    "adText": (
                        f"{niche} traders keep losing to noise. "
                        f"Use {product} daily signals with quantified confidence and strict risk rules."
                    ),
                    "adSnapshotUrl": "https://www.facebook.com/ads/library/",
                    "ctaType": "LEARN_MORE",
                }
            )
        return samples

