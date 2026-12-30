# Security policy

## Reporting a vulnerability

Open a [private security advisory](https://github.com/brianpelow/BoardroomBrief/security/advisories/new) rather than a public issue. Expect a first response within seven days.

## Scope

Reads GitHub, Jira and PagerDuty with the tokens you provide, and writes a brief to disk. Use read-only tokens. `OPENROUTER_API_KEY` is optional. When it is set, prompt text built from the inputs is sent to OpenRouter, a third party.

## Supported versions

Fixes go to the `main` branch. There are no maintained release branches.
