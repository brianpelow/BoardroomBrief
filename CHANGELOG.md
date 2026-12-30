# Changelog

## [Unreleased]

## 2026-12-30

### Fixed
- Deployment, change failure rate and time to restore figures were invented; they are gone.
- A failed source looked like a quiet week. It is now an error.
- Pull requests were read in the wrong order and only from the first page.
- Incident counts read PagerDuty urgency and priority correctly.

### Added
- `--repo`, `--jira-project` and `--mock` options.
- First architecture decision record: report only what was measured.
- Security policy.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [0.1.0] - 2026-04-12

### Added
- GitHub activity collector
- JIRA sprint collector
- Incident summary collector
- AI narrative synthesis agent
- Slack/email delivery agent
- Weekly brief orchestrator
- CLI entry point
- Nightly autonomous brief generation workflow