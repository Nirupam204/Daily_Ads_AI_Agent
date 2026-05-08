from __future__ import annotations

import json
import logging
from pathlib import Path

import requests

logger = logging.getLogger(__name__)


def synthesize_voice_elevenlabs(
    text: str, api_key: str, voice_id: str, output_mp3: Path
) -> Path | None:
    if not api_key or not voice_id:
        logger.warning("11Labs credentials missing; skipping voice generation.")
        return None
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    payload = {"text": text, "model_id": "eleven_multilingual_v2"}
    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
    resp = requests.post(url, json=payload, headers=headers, timeout=90)
    resp.raise_for_status()
    output_mp3.parent.mkdir(parents=True, exist_ok=True)
    output_mp3.write_bytes(resp.content)
    logger.info("Generated voiceover at %s", output_mp3)
    return output_mp3


def write_subtitles_srt(script: str, output_srt: Path, seconds: int = 60) -> Path:
    lines = [line.strip() for line in script.splitlines() if line.strip()]
    if not lines:
        lines = [script.strip() or "Ad script unavailable."]
    duration = max(1, seconds // len(lines))

    def ts(total_sec: int) -> str:
        hh = total_sec // 3600
        mm = (total_sec % 3600) // 60
        ss = total_sec % 60
        return f"{hh:02}:{mm:02}:{ss:02},000"

    chunks = []
    start = 0
    for idx, line in enumerate(lines, start=1):
        end = start + duration
        chunks.append(f"{idx}\n{ts(start)} --> {ts(end)}\n{line}\n")
        start = end
    output_srt.parent.mkdir(parents=True, exist_ok=True)
    output_srt.write_text("\n".join(chunks), encoding="utf-8")
    logger.info("Generated subtitles at %s", output_srt)
    return output_srt


def write_remotion_manifest(
    script: str,
    image_prompts: list[dict[str, str]],
    output_manifest: Path,
    voice_path: Path | None,
    subtitles_path: Path,
) -> Path:
    manifest = {
        "duration_seconds": 60,
        "fps": 30,
        "script": script,
        "voiceover_file": str(voice_path) if voice_path else None,
        "subtitles_file": str(subtitles_path),
        "scenes": image_prompts,
        "render_instructions": [
            "Use this manifest with a Remotion composition.",
            "Map each scene prompt to a generated image.",
            "Add zoom/pan transitions and subtitle overlay.",
            "Sync scene timing with voiceover or subtitle timing.",
        ],
    }
    output_manifest.parent.mkdir(parents=True, exist_ok=True)
    output_manifest.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    logger.info("Remotion manifest saved to %s", output_manifest)
    return output_manifest

