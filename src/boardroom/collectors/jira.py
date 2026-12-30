"""JIRA sprint signals collector."""

from __future__ import annotations

from typing import Any

import httpx

from boardroom.collectors import CollectorError
from boardroom.models.brief import SprintSignals


class JiraCollector:
    """Collects sprint progress from JIRA.

    Story points live in a custom field whose ID differs per site, so progress is
    counted in issues.
    """

    def __init__(
        self,
        base_url: str,
        token: str,
        timeout: int = 30,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.transport = transport

    def collect(self, project_key: str) -> SprintSignals:
        """Collect the active sprint of the project's first board."""
        if not self.token or not self.base_url or not project_key:
            return _mock_sprint()
        headers = {"Authorization": f"Bearer {self.token}", "Accept": "application/json"}
        api = f"{self.base_url}/rest/agile/1.0"
        try:
            with httpx.Client(
                timeout=self.timeout, headers=headers, transport=self.transport
            ) as client:
                boards = _get(client, f"{api}/board", {"projectKeyOrId": project_key})["values"]
                if not boards:
                    raise CollectorError(f"JIRA has no board for project {project_key}")
                sprints = _get(
                    client, f"{api}/board/{boards[0]['id']}/sprint", {"state": "active"}
                )["values"]
                if not sprints:
                    return _summarize("No active sprint", [])
                issues: list[dict[str, Any]] = []
                while True:
                    page = _get(
                        client,
                        f"{api}/sprint/{sprints[0]['id']}/issue",
                        {"fields": "status", "maxResults": 100, "startAt": len(issues)},
                    )
                    issues += page["issues"]
                    if not page["issues"] or len(issues) >= page.get("total", 0):
                        break
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            raise CollectorError(f"JIRA could not be read: {exc}") from exc
        return _summarize(sprints[0].get("name", ""), issues)


def _get(client: httpx.Client, url: str, params: dict[str, Any]) -> dict[str, Any]:
    response = client.get(url, params=params)
    response.raise_for_status()
    return response.json()


def _summarize(name: str, issues: list[dict[str, Any]]) -> SprintSignals:
    statuses = [i["fields"]["status"] for i in issues]
    done = sum(1 for s in statuses if s["statusCategory"]["key"] == "done")
    active = sum(1 for s in statuses if s["statusCategory"]["key"] == "indeterminate")
    blocked = sum(1 for s in statuses if "blocked" in s.get("name", "").lower())
    return SprintSignals(
        source="jira",
        unit="issues",
        sprint_name=name,
        total_points=len(issues),
        completed_points=done,
        in_progress_points=active,
        blocked_items=blocked,
        completion_rate=round(done / len(issues) * 100, 1) if issues else 0.0,
    )


def _mock_sprint() -> SprintSignals:
    return SprintSignals(
        sprint_name="Sprint 42 — Payments Platform Q2",
        total_points=84,
        completed_points=61,
        in_progress_points=15,
        blocked_items=2,
        completion_rate=72.6,
        goals_met=["Payment API v2 released", "ISO 20022 migration completed"],
        goals_at_risk=["FX rate service SLO improvement"],
    )
