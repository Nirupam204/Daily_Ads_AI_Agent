# CrowdWisdomTrading Daily Ads AI Agent

Python + CrewAI backend pipeline that researches winning ads, extracts marketing angles, writes a 60s ad script from your unique data, and prepares a Remotion-ready production package.

## What this project completes from the task

1. **Search successful ads (last 30 days) via Apify Meta Ads actor** and save to JSON.
2. **Extract marketing pain points / concepts** from winning ads using CrewAI.
3. **Fetch data from Google Drive** and generate a 60-second ad script aligned with identified pains.
4. **Prepare 60-second ad production assets**:
   - scene image prompts for free image tools,
   - subtitles `.srt`,
   - optional ElevenLabs voiceover `.mp3`,
   - Remotion manifest JSON for rendering.

## Stack

- Python
- CrewAI
- OpenRouter (free model supported)
- Apify (Meta ads actor)
- Optional ElevenLabs for voiceover
- Remotion handoff manifest

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Fill `.env`:

- `OPENROUTER_API_KEY`
- `APIFY_API_TOKEN`
- Optional: `GOOGLE_DRIVE_FILE_ID`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`

## Run

```bash
set PYTHONPATH=src
python main.py --product "CrowdWisdomTrading" --niche "retail traders" --country US --days-back 30 --max-ads 30
```

## Output Artifacts

Generated under `output/<product>_<niche>/`:

- `best_ads_last_30_days.json`
- `gdrive_research.txt`
- `marketing_insights.md`
- `ad_script_60s.txt`
- `image_prompts.json`
- `subtitles.srt`
- `voiceover.mp3` (if ElevenLabs configured)
- `remotion_manifest.json`

Also writes `latest_artifacts.json` at repo root.

## Apify token note (required by task)

The project reads Apify token from `APIFY_API_TOKEN` in `.env`.  
Do not commit your real token to git. Provide it separately when submitting.

## Remotion rendering

This repo prepares a `remotion_manifest.json` for fast integration into any Remotion project.  
Use the manifest scenes/prompts/audio/subtitles inside your Remotion composition to export final MP4.

## One-command MP4 render

This repo now includes a ready Remotion project.

```bash
npm install
npm run remotion:render
```

It reads `latest_artifacts.json`, loads the generated `remotion_manifest.json`, and outputs:

- `output/<product>_<niche>/final_ad.mp4`

Optional:

```bash
npm run remotion:studio
```

to open Remotion Studio and tweak visuals before rendering.

