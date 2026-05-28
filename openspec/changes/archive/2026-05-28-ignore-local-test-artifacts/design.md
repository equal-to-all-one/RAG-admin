## Context

The Playwright CLI stores local snapshots and console logs in `.playwright-cli/`. Our manual UI workflow also stores temporary screenshots and text fixtures under `output/`. These directories are not source artifacts.

## Goals / Non-Goals

**Goals:**
- Keep local UI-test artifacts out of `git status`.
- Preserve the ability to generate those artifacts locally when useful.

**Non-Goals:**
- Delete existing local artifacts.
- Add a new automated test framework or artifact-retention policy.

## Decisions

- Add both directories to `.gitignore` at the repository root.
- Do not add a spec delta because this is repository hygiene, not runtime product behavior.

## Risks / Trade-offs

- Ignored screenshots will not be accidentally committed as evidence. When evidence must be preserved, use an explicitly tracked docs path instead.
