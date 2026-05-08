# CrowdWisdomTrading Intern Task - Submission Pack

This document is prepared for direct submission and evaluator review.

## 1) Repository

- **Project name**: CrowdWisdomTrading Daily Ads AI Agent
- **Repository link**: `PASTE_GITHUB_LINK_HERE`
- **Main stack**: Python, CrewAI, OpenRouter, Apify, Remotion, ElevenLabs (optional)

## 2) Requirement Coverage (from assignment)

### Technical requirements

- **Language: Python** - Implemented (`main.py`, `src/daily_ads_agent/*`)
- **Framework: CrewAI Agent** - Implemented (`agents.py`, `workflow.py`)
- **LLM provider: OpenRouter + free model** - Implemented via `.env` and `workflow.py`
- **Apify for scraping** - Implemented (`tools/apify_meta_ads.py`)

### Scope requirements

1. **Find working ads in last 30 days by product/niche and save JSON**
   - Output: `best_ads_last_30_days.json`

2. **Extract marketing pain/concepts from winning ads**
   - Output: `marketing_insights.md`

3. **Fetch GDrive data and write ad script from pains + unique data**
   - Output: `gdrive_research.txt`, `ad_script_60s.txt`

4. **Create 60s ad package with image ideation + Remotion + voice + subtitles**
   - Outputs:
     - `image_prompts.json`
     - `subtitles.srt`
     - `voiceover.mp3` (if ElevenLabs keys configured)
     - `remotion_manifest.json`
     - `final_ad.mp4` (via Remotion renderer)

## 3) How to run (clean setup)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
set PYTHONPATH=src
python main.py --product "CrowdWisdomTrading" --niche "retail traders" --country US --days-back 30 --max-ads 30
npm install
npm run remotion:render
```

## 4) Deliverables to attach/share

- GitHub repository URL
- APIFY token used (required by assignment)
- Example generated files from `output/<product>_<niche>/`
- Rendered video: `final_ad.mp4`

## 5) Notes for evaluator

- Project includes logging, retries, and fallbacks for robustness.
- If API keys are unavailable, fallback mode still demonstrates full pipeline flow.
- With valid keys, pipeline uses live APIs (OpenRouter, Apify, optional ElevenLabs).

