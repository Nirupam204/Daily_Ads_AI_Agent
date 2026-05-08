from __future__ import annotations

import logging
from pathlib import Path

import requests

logger = logging.getLogger(__name__)


def fetch_public_gdrive_text(file_id: str, output_file: Path) -> str:
    """
    Fetches publicly accessible Google Drive file as text.
    If file_id is missing or fetch fails, returns fallback content.
    """
    fallback = (
        "Unique CWT data points:\n"
        "- Confidence-scored setups\n"
        "- Clear invalidation levels\n"
        "- Daily concise brief for disciplined execution\n"
        "- Focus on risk-adjusted consistency over hype\n"
    )
    if not file_id:
        logger.warning("GOOGLE_DRIVE_FILE_ID missing; using fallback research notes.")
        output_file.write_text(fallback, encoding="utf-8")
        return fallback

    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    try:
        resp = requests.get(url, timeout=45)
        resp.raise_for_status()
        text = resp.text.strip() or fallback
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(text, encoding="utf-8")
        logger.info("Saved Drive research text to %s", output_file)
        return text
    except Exception as exc:  # pragma: no cover - defensive fallback
        logger.warning("Failed to fetch Google Drive data: %s", exc)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(fallback, encoding="utf-8")
        return fallback

