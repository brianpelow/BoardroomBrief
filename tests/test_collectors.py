"""Tests for data collectors."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest

from boardroom.collectors import CollectorError
from boardroom.collectors.github import GitHubCollector, _mock_delivery
from boardroom.collectors.incidents import _mock_incidents, collect_incidents
from boardroom.collectors.jira import JiraCollector, _mock_sprint


def test_mock_delivery_returns_signals() -> None:
    d = _mock_delivery()
    assert d.prs_merged > 0
    assert d.deployments > 0
    assert d.active_contributors > 0


def test_github_collector_no_token_returns_mock() -> None:
    collector = GitHubCollector(token="")
    signals = collector.collect(repos=[], period_days=7)
    assert signals.prs_merged > 0


def test_mock_sprint_returns_signals() -> None:
    s = _mock_sprint()
    assert s.sprint_name != ""
    assert s.total_points > 0
    assert s.completion_rate > 0


def test_jira_collector_no_token_returns_mock() -> None:
    collector = JiraCollector(base_url="", token="")
    signals = collector.collect("TEST")
    assert signals.total_points > 0


def test_mock_incidents_returns_signals() -> None:
    i = _mock_incidents()
    assert i.total_incidents > 0


def test_collect_incidents_no_token() -> None:
    i = collect_incidents(pagerduty_token="")
    assert i.total_incidents >= 0


def _transport(handler):
    return httpx.MockTransport(handler)


def test_a_failed_call_raises_instead_of_returning_sample_data() -> None:
    down = _transport(lambda request: httpx.Response(500))
    with pytest.raises(CollectorError):
        GitHubCollector(token="t", transport=down).collect(["o/r"])
    with pytest.raises(CollectorError):
        collect_incidents("t", transport=down)
    with pytest.raises(CollectorError):
        JiraCollector("https://jira.example.com", "t", transport=down).collect("PAY")


def test_github_measures_only_what_it_can_see() -> None:
    now = datetime.now(UTC)
    pr = {
        "user": {"login": "alice"},
        "created_at": (now - timedelta(hours=10)).isoformat(),
        "merged_at": (now - timedelta(hours=4)).isoformat(),
        "updated_at": now.isoformat(),
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["direction"] == "desc"
        return httpx.Response(200, json=[pr])

    signals = GitHubCollector(token="t", transport=_transport(handler)).collect(["o/r"])
    assert (signals.source, signals.prs_merged, signals.avg_lead_time_hours) == ("github", 1, 6.0)
    assert signals.deployments is None
    assert signals.change_failure_rate is None


def test_pagerduty_uses_priority_and_urgency() -> None:
    incidents = [
        {
            "urgency": "high",
            "priority": {"summary": "P1"},
            "created_at": "2026-01-01T00:00:00Z",
            "resolved_at": "2026-01-01T03:00:00Z",
            "service": {"summary": "payments"},
        },
        {"urgency": "high", "created_at": "2026-01-01T00:00:00Z"},
        {"urgency": "low", "created_at": "2026-01-01T00:00:00Z"},
    ]
    signals = collect_incidents(
        "t", transport=_transport(lambda r: httpx.Response(200, json={"incidents": incidents}))
    )
    assert (signals.critical_incidents, signals.high_incidents) == (1, 1)
    assert signals.avg_mttr_hours == 3.0


def test_jira_counts_issues() -> None:
    def status(name: str, key: str) -> dict:
        return {"fields": {"status": {"name": name, "statusCategory": {"key": key}}}}

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/issue"):
            issues = [status("Done", "done"), status("Blocked", "indeterminate")]
            return httpx.Response(200, json={"issues": issues, "total": 2})
        if path.endswith("/sprint"):
            return httpx.Response(200, json={"values": [{"id": 9, "name": "S9"}]})
        return httpx.Response(200, json={"values": [{"id": 1}]})

    client = JiraCollector("https://jira.example.com", "t", transport=_transport(handler))
    signals = client.collect("PAY")
    assert (signals.unit, signals.completion_rate, signals.blocked_items) == ("issues", 50.0, 1)
