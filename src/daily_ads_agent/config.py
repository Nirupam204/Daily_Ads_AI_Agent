from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str
    openrouter_model: str
    apify_api_token: str
    apify_meta_ads_actor: str
    google_drive_file_id: str
    elevenlabs_api_key: str
    elevenlabs_voice_id: str
    output_dir: Path


def load_settings() -> Settings:
    load_dotenv()
    output_dir = Path(os.getenv("OUTPUT_DIR", "./output")).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    return Settings(
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY", "").strip(),
        openrouter_model=os.getenv(
            "OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free"
        ).strip(),
        apify_api_token=os.getenv("APIFY_API_TOKEN", "").strip(),
        apify_meta_ads_actor=os.getenv(
            "APIFY_META_ADS_ACTOR", "apify/facebook-ads-library-scraper"
        ).strip(),
        google_drive_file_id=os.getenv("GOOGLE_DRIVE_FILE_ID", "").strip(),
        elevenlabs_api_key=os.getenv("ELEVENLABS_API_KEY", "").strip(),
        elevenlabs_voice_id=os.getenv("ELEVENLABS_VOICE_ID", "").strip(),
        output_dir=output_dir,
    )

