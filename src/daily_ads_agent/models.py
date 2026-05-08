from __future__ import annotations

from pydantic import BaseModel, Field


class ResearchInput(BaseModel):
    product: str = Field(description="Product name")
    niche: str = Field(description="Target niche")
    country: str = Field(default="US")
    days_back: int = Field(default=30, ge=1, le=120)
    max_ads: int = Field(default=30, ge=5, le=200)


class MarketingAngle(BaseModel):
    hook: str
    pain_point: str
    proof: str
    cta: str

