# Remotion Handoff Guide

Use generated `remotion_manifest.json` from pipeline output to render a final 60-second video.

## Inputs produced by Python pipeline

- `ad_script_60s.txt`
- `image_prompts.json`
- `subtitles.srt`
- `voiceover.mp3` (if ElevenLabs configured)
- `remotion_manifest.json`

## Recommended next steps

1. Generate scene images from `image_prompts.json` using a free-tier image tool.
2. Build a Remotion composition with 5 scenes (hook, pain, solution, result, CTA).
3. Add pan/zoom motion, brand overlays, and subtitles from `subtitles.srt`.
4. If available, sync `voiceover.mp3`; otherwise use TTS in editor.
5. Render `1080x1920` vertical (or `1920x1080` landscape) 60-second MP4.

## Suggested composition config

- Duration: `60s`
- FPS: `30`
- Scene pacing: `10s + 12s + 16s + 12s + 10s`
- Subtitle style: high-contrast lower-third, max 2 lines
- CTA card in last 4 seconds with clear action

