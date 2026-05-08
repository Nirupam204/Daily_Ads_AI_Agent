from __future__ import annotations

import json
import logging
from pathlib import Path
from textwrap import dedent

from crewai import Crew, LLM, Process, Task

from daily_ads_agent.agents import make_agents
from daily_ads_agent.config import Settings
from daily_ads_agent.models import ResearchInput
from daily_ads_agent.tools.apify_meta_ads import ApifyMetaAdsClient
from daily_ads_agent.tools.gdrive_fetcher import fetch_public_gdrive_text
from daily_ads_agent.tools.image_ideator import create_image_prompts
from daily_ads_agent.tools.remotion_renderer import (
    synthesize_voice_elevenlabs,
    write_remotion_manifest,
    write_subtitles_srt,
)

logger = logging.getLogger(__name__)


class DailyAdsPipeline:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = None
        if settings.openrouter_api_key:
            self.llm = LLM(
                model=f"openrouter/{settings.openrouter_model}",
                api_key=settings.openrouter_api_key,
                base_url="https://openrouter.ai/api/v1",
            )
        else:
            logger.warning("OPENROUTER_API_KEY missing; using deterministic fallback strategy.")
        self.apify = ApifyMetaAdsClient(
            api_token=settings.apify_api_token,
            actor_id=settings.apify_meta_ads_actor,
        )

    def run(self, request: ResearchInput) -> dict[str, Path]:
        run_dir = self.settings.output_dir / f"{request.product.replace(' ', '_')}_{request.niche.replace(' ', '_')}"
        run_dir.mkdir(parents=True, exist_ok=True)
        artifacts: dict[str, Path] = {}

        ads = self.apify.fetch_ads(
            product=request.product,
            niche=request.niche,
            country=request.country,
            days_back=request.days_back,
            max_ads=request.max_ads,
        )
        ads_path = run_dir / "best_ads_last_30_days.json"
        self.apify.save_ads_json(ads, ads_path)
        artifacts["ads_json"] = ads_path

        drive_text_path = run_dir / "gdrive_research.txt"
        drive_text = fetch_public_gdrive_text(self.settings.google_drive_file_id, drive_text_path)
        artifacts["gdrive_data"] = drive_text_path

        crew_output = self._run_crew(request, ads, drive_text)
        insights_path = run_dir / "marketing_insights.md"
        script_path = run_dir / "ad_script_60s.txt"
        insights_path.write_text(crew_output["insights"], encoding="utf-8")
        script_path.write_text(crew_output["script"], encoding="utf-8")
        artifacts["insights"] = insights_path
        artifacts["script"] = script_path

        image_prompts_path = run_dir / "image_prompts.json"
        image_prompts = create_image_prompts(crew_output["script"], image_prompts_path)
        artifacts["image_prompts"] = image_prompts_path

        subtitles_path = write_subtitles_srt(crew_output["script"], run_dir / "subtitles.srt")
        artifacts["subtitles"] = subtitles_path

        voice_path = synthesize_voice_elevenlabs(
            text=crew_output["script"],
            api_key=self.settings.elevenlabs_api_key,
            voice_id=self.settings.elevenlabs_voice_id,
            output_mp3=run_dir / "voiceover.mp3",
        )
        if voice_path:
            artifacts["voiceover"] = voice_path

        manifest_path = write_remotion_manifest(
            script=crew_output["script"],
            image_prompts=image_prompts,
            output_manifest=run_dir / "remotion_manifest.json",
            voice_path=voice_path,
            subtitles_path=subtitles_path,
        )
        artifacts["remotion_manifest"] = manifest_path

        logger.info("Pipeline completed. Artifacts: %s", {k: str(v) for k, v in artifacts.items()})
        return artifacts

    def _run_crew(self, request: ResearchInput, ads: list[dict], drive_text: str) -> dict[str, str]:
        if self.llm is None:
            return self._fallback_reasoning(request, ads, drive_text)
        agents = make_agents(self.llm)

        ads_brief = json.dumps(ads[: min(len(ads), 20)], ensure_ascii=False, indent=2)
        search_task = Task(
            description=dedent(
                f"""
                Analyze these recent ads for product={request.product} niche={request.niche}.
                Identify the 5 best working ads and explain why they likely perform well.
                Ads JSON:
                {ads_brief}
                """
            ),
            expected_output="Markdown list of top 5 ads with rationale.",
            agent=agents["search"],
        )
        insight_task = Task(
            description=dedent(
                """
                From selected winning ad patterns, extract:
                - Core pain points
                - Most effective hooks
                - Proof elements / trust builders
                - CTA patterns
                Format output as concise markdown with actionable bullets.
                """
            ),
            expected_output="Structured marketing insights markdown.",
            agent=agents["insight"],
            context=[search_task],
        )
        script_task = Task(
            description=dedent(
                f"""
                Use the extracted pains + hooks and this CWT unique data to write a compelling 60-second video ad script.
                Unique data:
                {drive_text[:4000]}

                Requirements:
                - Strong hook in first 5 seconds
                - Pain -> agitation -> solution -> proof -> CTA
                - Clear, spoken style with short lines
                """
            ),
            expected_output="A polished 60-second ad script text only.",
            agent=agents["script"],
            context=[insight_task],
        )
        production_task = Task(
            description=dedent(
                """
                Create production notes for a 60s ad:
                - 5 scenes with visuals
                - subtitle guidance
                - pacing for voiceover
                Keep concise and executable.
                """
            ),
            expected_output="Production-ready notes in markdown.",
            agent=agents["production"],
            context=[script_task],
        )

        crew = Crew(
            agents=list(agents.values()),
            tasks=[search_task, insight_task, script_task, production_task],
            process=Process.sequential,
            verbose=True,
        )
        result = crew.kickoff()
        production_notes = str(result)
        script = str(script_task.output.raw if script_task.output else production_notes)
        insights = str(insight_task.output.raw if insight_task.output else production_notes)
        return {"insights": insights + "\n\n" + production_notes, "script": script}

    @staticmethod
    def _fallback_reasoning(
        request: ResearchInput, ads: list[dict], drive_text: str
    ) -> dict[str, str]:
        excerpt = " ".join(
            (ad.get("adText") or "")[:180].replace("\n", " ") for ad in ads[:5]
        ).strip()
        insights = dedent(
            f"""
            ## Extracted Angles (fallback mode)
            - Product: {request.product}
            - Niche: {request.niche}
            - Primary pain: inconsistent trade decisions and emotional overtrading.
            - Hook style: "Stop guessing your entries."
            - Proof style: confidence-scored setups + risk boundaries.
            - CTA: join daily brief and follow structured setup process.

            ### Ad corpus excerpt
            {excerpt or "No ad text found from source."}
            """
        ).strip()
        script = dedent(
            f"""
            If your trades feel random, this is for you.
            Most retail traders do not fail from lack of effort.
            They fail because they act without a clear edge and risk plan.
            CrowdWisdomTrading gives you daily confidence-scored setups,
            exact invalidation levels, and a concise execution brief.
            So instead of chasing noise, you follow a disciplined playbook.
            You know what to trade, when to skip, and where to protect capital.
            That is how consistency starts.
            Our members use structure over hype and risk-adjusted decision making.
            If you want cleaner setups and calmer execution, start today.
            Join CrowdWisdomTrading and trade with a repeatable edge.
            """
        ).strip()
        if drive_text:
            script += f"\n\nData highlight: {drive_text.splitlines()[0][:140]}"
        return {"insights": insights, "script": script}

