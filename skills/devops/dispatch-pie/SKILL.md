---
name: dispatch-pie
description: Escalation dispatch to Pi/Codex via bob-dispatch — audit, review, or post-Cursor failure.
category: devops
status: active
---

# Dispatch Pi (Codex)

## When to use (escalation or review)

Pi is **secondary**. Use only when:

- See `dispatch-routing` for the public-command vs bridge split (`/home/chris/bin/agent-dispatch` -> `/home/chris/cp7-bridge`).

- `task_class` is `review` or `audit`
- Spec contains `agent: pi` or `escalation: pi`
- Cursor returned FAIL / timeout / empty FINAL_REPORT
- Chris explicitly requested Pi/Codex
- **Pre-merge code review** (Bob dispatches Pi to review a PR before Chris approves merge)

Do **not** use Pi as default when Cursor is available for implementation.

## Prerequisites

- Same spec validation as Cursor path
- Record escalation reason in scratchpad `blockers` or `notes`

## Commands

```bash
# Review
/home/chris/bin/bob-dispatch review --spec <spec-path>

# Audit
/home/chris/bin/bob-dispatch audit --spec <spec-path>

# Build escalation after Cursor failure (or Chris explicit request)
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec <spec-path> \
  --workspace <project> \
  --task-id <task-id> \
  --final-report <path/to/FINAL_REPORT.md> \
  --agent pi
```

**NOTE (2026-06-17):** Use `--agent pi` CLI flag. Do NOT use `AGENT=pi` env var — it is overwritten by bob-dispatch at line 475 (`AGENT=""`). The `--agent pi` flag is the canonical working mechanism.

**Alternative Pi routing:** `agent: pi` in spec frontmatter also works. CLI `--agent pi` wins over spec hints.

**Dirty workspace cleanup:** Pi dispatch also fails closed on dirty workspaces. Clean up untracked artifacts before dispatching:
```bash
cd <workspace> && rm -rf .playwright-mcp/
```

**Pi runs in-process — no tmux, no followable.** Unlike Cursor dispatch, Pi dispatch via `bob-dispatch build --agent pi` runs `(cd "$WORKSPACE" && exec $PI_TASK build "$SPEC")` directly. There is no tmux session, no `FOLLOW_COMMAND`, no `WAIT_COMMAND`. Bob must poll for completion:
- Check exit code of the `bob-dispatch` command (blocks until Pi finishes)
- Or poll for FINAL_REPORT existence: `test -f <final-report-path>`
- Or check `pi-task status latest`

**Pi dispatch sends ntfy notifications (fixed 2026-06-17).** The Pi dispatch path in `bob-dispatch` now sends `bob_ntfy_completed` on exit 0 and `bob_ntfy_failed` on non-zero, writes closeouts, and updates scratchpad — matching the Cursor followable path.

**Do NOT debug `bob-dispatch` arg parsing.** If `--agent pi` fails, STOP and report the exact stderr. Do not re-read the script, do not try alternate env vars, do not try spec hints. The canonical path is `--agent pi`. If it doesn't work, it's a tooling bug — file it and stop.

See `build-dispatch/references/pi-dispatch-routing.md` for full Pi routing details and troubleshooting.

## Monitor

- `~/agent-session-logs/pi/`
- `pi-task status latest` / `pi-task follow latest`

## Env

- `PI_PROVIDER=openai-codex` (default in pi-task)
- `PI_MODEL`, `PI_THINKING` per task class

## Hard rules

- State escalation reason in DISPATCH_PREFLIGHT
- Never choose Pi for routine multi-file builds without Cursor attempt or spec directive
- Same production STOP rules as Cursor

## Reference

See `references/pi-dispatch-routing.md` for full Pi routing details, env vars, monitor commands, and why `--agent pi` (not `AGENT=pi` env var) is the canonical mechanism.

## Reporting

```text
PI_DISPATCH:
  task_id: <id>
  mode: review|audit|build
  escalation_reason: <cursor_fail|spec|chris_request>
  preflight: <json>
  monitor: ~/agent-session-logs/pi/
  status: dispatched|running|done|stopped
```
