## Why

Local Playwright runs create `.playwright-cli/` snapshots/logs and `output/` screenshots/test fixtures. These are useful during manual verification but should not appear as untracked project changes after tests.

## What Changes

- Ignore `.playwright-cli/` and `output/` in `.gitignore`.
- Archive this as tooling hygiene with no product API or behavior changes.

## Capabilities

### New Capabilities

### Modified Capabilities

## Impact

- `.gitignore`
- Local developer workflow after browser/UI smoke tests
