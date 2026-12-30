"""Incident history collector."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from boardroom.collectors import CollectorError
from boardroom.models.brief import IncidentSignals

CRITICAL_PRIORITIES = {"P1", "SEV1", "SEV-1"}
MAX_PAGES = 20


def collect_incidents(
    pagerduty_token: str = "",
    lookback_days: int = 7,
    transport: httpx.BaseTransport | None = None,
) -> IncidentSignals:
    """Collect incident signals from PagerDuty.

    PagerDuty incidents carry urgency and an optional priority, not a severity.
    P1 counts as critical; every other high-urgency incident counts as high.
    """
    if not pagerduty_token:
        return _mock_incidents()

    since = (datetime.now(UTC) - timedelta(days=lookback_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    headers = {
        "Authorization": f"Token token={pagerduty_token}",
        "Accept": "application/vnd.pagerduty+json;version=2",
    }
    incidents: list[dict[str, Any]] = []
    try:
        with httpx.Client(timeout=30, headers=headers, transport=transport) as client:
            for page in range(MAX_PAGES):
                response = client.get(
                    "https://api.pagerduty.com/incidents",
                    params={"since": since, "limit": 100, "offset": page * 100},
                )
                response.raise_for_status()
                data = response.json()
                incidents += data.get("incidents", [])
                if not data.get("more"):
                    break
        return _summarize(incidents)
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise CollectorError(f"PagerDuty could not be read: {exc}") from exc


def _is_critical(incident: dict[str, Any]) -> bool:
    priority = (incident.get("priority") or {}).get("summary", "")
    return priority.upper() in CRITICAL_PRIORITIES


def _summarize(incidents: list[dict[str, Any]]) -> IncidentSignals:
    critical = sum(1 for i in incidents if _is_critical(i))
    high = sum(1 for i in incidents if i.get("urgency") == "high" and not _is_critical(i))
    hours = [
        (
            datetime.fromisoformat(i["resolved_at"]) - datetime.fromisoformat(i["created_at"])
        ).total_seconds()
        / 3600
        for i in incidents
        if i.get("resolved_at")
    ]
    services = sorted({(i.get("service") or {}).get("summary", "") for i in incidents} - {""})
    return IncidentSignals(
        source="pagerduty",
        total_incidents=len(incidents),
        critical_incidents=critical,
        high_incidents=high,
        avg_mttr_hours=round(sum(hours) / len(hours), 1) if hours else None,
        services_affected=services[:5],
    )


def _mock_incidents() -> IncidentSignals:
    return IncidentSignals(
        total_incidents=4,
        critical_incidents=1,
        high_incidents=2,
        avg_mttr_hours=2.1,
        services_affected=["payments-service", "fx-rate-service"],
        recurring_issues=["FX rate feed intermittent failures"],
    )
