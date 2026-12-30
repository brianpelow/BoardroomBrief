"""Configuration for BoardroomBrief."""

from __future__ import annotations

import os

from pydantic import BaseModel, Field


class BriefConfig(BaseModel):
    """Runtime configuration for BoardroomBrief."""

    openrouter_api_key: str = Field("", description="OpenRouter API key")
    github_token: str = Field("", description="GitHub API token")
    jira_url: str = Field("", description="JIRA instance URL")
    jira_token: str = Field("", description="JIRA API token")
    industry: str = Field("fintech", description="Industry context")
    pagerduty_token: str = Field("", description="PagerDuty API token")
    model: str = Field("openrouter/free", description="OpenRouter model for the narrative")
    period_days: int = Field(7, description="Reporting period in days")
    org: str = Field("", description="GitHub organization")
    output_dir: str = Field("briefs", description="Output directory for briefs")

    @classmethod
    def from_env(cls) -> BriefConfig:
        return cls(
            openrouter_api_key=os.environ.get("OPENROUTER_API_KEY", ""),
            github_token=os.environ.get("GITHUB_TOKEN", ""),
            jira_url=os.environ.get("JIRA_URL", ""),
            jira_token=os.environ.get("JIRA_TOKEN", ""),
            industry=os.environ.get("BRIEF_INDUSTRY", "fintech"),
            org=os.environ.get("GITHUB_ORG", ""),
            pagerduty_token=os.environ.get("PAGERDUTY_TOKEN", ""),
            model=os.environ.get("BRIEF_MODEL", "openrouter/free"),
        )

    @property
    def has_api_key(self) -> bool:
        return bool(self.openrouter_api_key)

    @property
    def has_github(self) -> bool:
        return bool(self.github_token)
