"""GitHub delivery signals collector."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from boardroom.collectors import CollectorError
from boardroom.models.brief import DeliverySignals


class GitHubCollector:
    """Collects delivery metrics from GitHub.

    Merged pull requests, lead time and contributors are measured. Deployments
    and change failure rate need a deployment source, so they stay None.
    """

    BASE_URL = "https://api.github.com"
    MAX_PAGES = 10

    def __init__(
        self, token: str, timeout: int = 30, transport: httpx.BaseTransport | None = None
    ) -> None:
        self.token = token
        self.timeout = timeout
        self.transport = transport

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def collect(self, repos: list[str], period_days: int = 7) -> DeliverySignals:
        """Collect delivery signals from GitHub repositories."""
        if not self.token or not repos:
            return _mock_delivery(period_days)

        since = datetime.now(UTC) - timedelta(days=period_days)
        lead_hours: list[float] = []
        contributors: dict[str, int] = {}
        active_repos = 0
        try:
            with httpx.Client(
                timeout=self.timeout, headers=self._headers(), transport=self.transport
            ) as client:
                for repo in repos:
                    prs = self._get_merged_prs(client, repo, since)
                    active_repos += bool(prs)
                    for pr in prs:
                        login = (pr.get("user") or {}).get("login", "unknown")
                        contributors[login] = contributors.get(login, 0) + 1
                        opened = datetime.fromisoformat(pr["created_at"])
                        merged = datetime.fromisoformat(pr["merged_at"])
                        lead_hours.append((merged - opened).total_seconds() / 3600)
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            raise CollectorError(f"GitHub could not be read: {exc}") from exc

        ranked = sorted(contributors, key=lambda c: (-contributors[c], c))
        return DeliverySignals(
            source="github",
            period_days=period_days,
            prs_merged=len(lead_hours),
            avg_lead_time_hours=round(sum(lead_hours) / len(lead_hours), 1) if lead_hours else None,
            active_contributors=len(contributors),
            repos_active=active_repos,
            top_contributors=ranked[:5],
        )

    def _get_merged_prs(
        self, client: httpx.Client, repo: str, since: datetime
    ) -> list[dict[str, Any]]:
        merged: list[dict[str, Any]] = []
        for page in range(1, self.MAX_PAGES + 1):
            response = client.get(
                f"{self.BASE_URL}/repos/{repo}/pulls",
                params={
                    "state": "closed",
                    "sort": "updated",
                    "direction": "desc",
                    "per_page": 100,
                    "page": page,
                },
            )
            response.raise_for_status()
            batch = response.json()
            merged += [
                pr
                for pr in batch
                if pr.get("merged_at") and datetime.fromisoformat(pr["merged_at"]) >= since
            ]
            if len(batch) < 100 or datetime.fromisoformat(batch[-1]["updated_at"]) < since:
                break
        return merged


def _mock_delivery(period_days: int = 7) -> DeliverySignals:
    return DeliverySignals(
        period_days=period_days,
        prs_merged=47,
        deployments=38,
        avg_lead_time_hours=18.3,
        change_failure_rate=3.8,
        active_contributors=12,
        repos_active=8,
        top_contributors=["alice", "bob", "charlie", "diana", "evan"],
    )
