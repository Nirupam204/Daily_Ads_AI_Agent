from __future__ import annotations

from crewai import Agent


def make_agents(llm) -> dict[str, Agent]:
    search_agent = Agent(
        role="Ads Research Analyst",
        goal="Find high-performing ads in the last 30 days for the target product niche.",
        backstory="You specialize in extracting practical winning patterns from live ad libraries.",
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
    insight_agent = Agent(
        role="Marketing Strategist",
        goal="Extract pain points, hooks, and persuasive patterns from winning ads.",
        backstory="You transform noisy ad creatives into clear conversion frameworks.",
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
    script_agent = Agent(
        role="Direct Response Copywriter",
        goal="Write a 60-second ad script using extracted pains and CWT unique data.",
        backstory="You write emotionally resonant, compliance-aware, high-retention scripts.",
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
    production_agent = Agent(
        role="Creative Producer",
        goal="Turn script into video production package: scenes, subtitles, and render manifest.",
        backstory="You bridge copy to production-ready assets for rapid ad deployment.",
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
    return {
        "search": search_agent,
        "insight": insight_agent,
        "script": script_agent,
        "production": production_agent,
    }

