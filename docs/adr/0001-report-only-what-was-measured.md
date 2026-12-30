# ADR 0001: Report only what was measured

**Status:** Accepted
**Date:** 2026-12-30

## Context

Collectors returned zeros or invented figures when a source could not be read, and the brief printed deployments, change failure rate and time to restore that no source supplied.

## Decision

1. A collector that cannot read its source raises an error.
2. Metrics without a source are shown as "not measured".
3. Sample data is used only with `--mock`, and the brief says so at the top.

## Consequences

A brief can now fail or carry gaps. A reader sees the gap instead of a number that looks real.
