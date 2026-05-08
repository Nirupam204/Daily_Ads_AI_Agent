from __future__ import annotations

import json
from pathlib import Path


def create_image_prompts(script: str, output_path: Path) -> list[dict[str, str]]:
    """
    Build simple scene-to-image prompts for free-tier image generation tools.
    """
    scenes = [
        {
            "scene": "Hook",
            "prompt": "A stressed retail trader staring at volatile candlestick charts, cinematic lighting, high contrast",
        },
        {
            "scene": "Pain",
            "prompt": "Close-up of trading losses and risk warnings on monitor, emotional but realistic, modern fintech style",
        },
        {
            "scene": "Solution",
            "prompt": "Clean dashboard with confidence-scored trade setups and risk levels, premium UI mockup",
        },
        {
            "scene": "Result",
            "prompt": "Calm focused trader reviewing disciplined plan and consistent growth curve, optimistic tone",
        },
        {
            "scene": "CTA",
            "prompt": "Minimal bold text graphic: Join CrowdWisdomTrading daily edge, dark theme with gold accents",
        },
    ]
    payload = {"script_excerpt": script[:600], "image_prompts": scenes}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return scenes

