# PR Self-Review Report Format

## When to use
After golden tests pass on a PR that Bob dispatched to Cursor/Pi for implementation. Chris requires this report before the PR can be marked ready (draft removed).

## Report structure

```markdown
# <PR Name> — Self-Review Report

**Date:** YYYY-MM-DD
**PR:** <org>/<repo>#<N>
**Branch:** <branch>
**Commit:** <SHA>

## Test Results
```
python3 -m pytest tests/ -v  → <X>/<Y> PASSED
./.pre-push-test.sh          → PASS
```

## Safety Audit
| Check | Result |
|-------|--------|
| Tests use only fake repos/binaries | PASS/FAIL |
| No test touches real tmux | PASS/FAIL |
| No test touches real ntfy | PASS/FAIL |
| No test touches services/deploy/DB | PASS/FAIL |
| No test touches live /home/chris | PASS/FAIL |
| --approve-tmux-kill only in approve function | PASS/FAIL |
| bob-artifact-url reuses existing mapping | PASS/FAIL |
| .pre-push-test.sh handles missing pytest | PASS/FAIL |
| Phone-paste scripts avoid set -euo pipefail | PASS/FAIL |

## Files Changed
| File | Lines | Purpose |
|------|-------|---------|
| <path> | +X -Y | <what changed> |

## Issue Coverage
| Issue | Requirement | Location |
|-------|-------------|----------|
| #N | <what> | <file:function> |

## Next Command
```
gh pr ready <N> -R <org>/<repo>
```
```

## Required checks before report

1. **Fake-only verification:** Grep test files for any reference to `/home/chris`, real IPs (`100.101.249.113`), live hostnames, real ntfy URLs, or actual tmux session names. None should appear in test assertions.

2. **Safety audit of helpers:** Grep `bin/` for `tmux kill`, `sudo`, `docker restart`, `systemctl restart`, `git push --force`, `rm -rf /`. Only allowed in explicitly-named functions (e.g., `cmd_approve_tmux_kill`).

3. **Artifact URL mapping:** Verify `bob-artifact-url` uses existing served paths (`/home/chris/swap/`, `/home/chris/agent-session-logs/`) from `cp7-artifact-server`, not invented URLs.

4. **Pre-push graceful degradation:** Verify `.pre-push-test.sh` uses skip guards for optional dependencies (pytest, specific test dirs).

5. **Shell safety:** Grep new scripts for `set -euo pipefail` in scripts that handle user-pasted input (phone paste). These should use `set -u` only or explicit error handling.

## Discovered 2026-06-22
Chris required this report format during Bob Contract Pack v1 when PR #20 had 41/46 tests passing. Bob had to mark draft, dispatch Cursor for fixes, run both test suites, audit safety, and produce the report before Chris would approve marking the PR ready.
