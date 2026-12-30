# BoardroomBrief

> Autonomous weekly engineering brief generator — pulls GitHub, JIRA, and incident data into exec-ready narratives.

![CI](https://github.com/brianpelow/BoardroomBrief/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-green.svg)

## Overview

BoardroomBrief turns delivery, sprint and incident data into a weekly engineering brief for executives. The numbers and the health score come from fixed rules. A language model, if configured, only writes the prose around them.

Built for engineering leaders in regulated financial services and manufacturing who report engineering performance to boards, CFOs and audit committees.

## What is measured

| Signal | Source | Notes |
|---|---|---|
| PRs merged, lead time, contributors | GitHub | Needs `GITHUB_TOKEN` and at least one `--repo` |
| Sprint progress, blocked items | JIRA | Counted in issues; needs `--jira-project` |
| Incidents, time to restore | PagerDuty | P1 counts as critical, other high urgency as high |
| Deployments, change failure rate | None yet | Shown as "not measured" |

A source with no credentials uses sample data, and the brief says so at the top. A source with credentials that fails stops the run, and no brief is written.

## Quick start

```bash
pip install git+https://github.com/brianpelow/BoardroomBrief

# Sample data, no credentials
boardroom-brief generate --mock

# Your data
export GITHUB_TOKEN=your_token
boardroom-brief generate --repo my-org/api --repo my-org/web --output brief.md
```

To run it weekly, call the command from cron or a scheduled GitHub Actions workflow.

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| GITHUB_TOKEN | GitHub API token | No |
| JIRA_URL, JIRA_TOKEN | JIRA instance and token | No |
| PAGERDUTY_TOKEN | PagerDuty API token | No |
| OPENROUTER_API_KEY | Enables model-written prose | No |
| BRIEF_MODEL | OpenRouter model, default `openrouter/free` | No |
| BRIEF_INDUSTRY | Industry context, default `fintech` | No |

## License

Apache 2.0