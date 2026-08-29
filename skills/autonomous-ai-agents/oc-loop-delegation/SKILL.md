---
name: oc-loop-delegation
description: "LEGACY: OpenCode delegation (sidelined 2026-06-15). Use build-dispatch — Cursor default, Pi escalation."
category: autonomous-ai-agents
deprecated: true
---

# OC Loop Delegation — Legacy

> **SIDELINED (2026-06-15).** For new work use skill `build-dispatch` and wiki `runbooks/bob-build-agent-routing.md`.

## Current Rule

For new build dispatches:

1. Load `build-dispatch` skill.
2. Write/validate spec via `create-task-spec`.
3. Dispatch via **`/home/chris/bin/bob-dispatch`** (never raw `cursorl`/`pi-task`).
4. Default **Cursor** (`bob-dispatch build`, model `composer-2.5` non-fast).
5. Escalate to **Pi** (`bob-dispatch review|audit` or `build --agent pi`).
6. Use **OpenCode** only when Chris explicitly requests OC (`--legacy-oc`).

## Legacy OC wrapper (historical — not canonical)

```bash
# LEGACY — Chris explicit OC request only
/home/chris/cp7-bridge/scripts/oc-feed.sh "<task-id>" "<instruction>" "<project-path>" "<context>"
# or oc-dispatch-with-ntfy.sh if Chris names it
```

Do not run `oc-reset.sh` unless an active spec explicitly permits force-clearing stale state. **`cc-tasks` logs archived 2026-06-23** (`archive/cc-tasks-logs-20260623.tar.gz`); `oc-log/` / `oc-dispatch/` dirs are empty until the next explicit OC run.

Do not restart OpenCode, Hermes, Bob, gateway, Docker, tmux, or services unless the active spec explicitly permits that exact action.

## Phone Workflow

Use non-slash OCSPEC:

```text
OCSPEC <task-id>
<Markdown spec>
```

## Monitoring

Prefer:

```bash
python3 /home/chris/cp7-bridge/scripts/oc-watch.sh
```

or with exact log file from `/home/chris/cc-tasks/oc-status.json`:

```bash
python3 /home/chris/cp7-bridge/scripts/oc-watch.sh <log_file>
```

## Stop Conditions

If the spec says stop on unrelated dirty files, stop and report only. Do not stash, reset, commit, clean up, or continue.
