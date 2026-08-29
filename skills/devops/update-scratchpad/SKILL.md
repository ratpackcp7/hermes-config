---
name: update-scratchpad
description: Maintain ~/bob-scratchpad.md as Bob's single active-task state file across sessions.
category: devops
status: active
---

# Update Scratchpad

## When to use

- Session start (read-only check first)
- After `create-task-spec` writes a spec → status `spec_ready`
- **When `--task-id` is provided to `bob-dispatch`:** scratchpad is updated AUTOMATICALLY by the router. No manual update needed for dispatch lifecycle events.
- **When `--task-id` is NOT provided:** scratchpad is NOT updated by the router (warning emitted). Bob must update manually if needed.
- Before `dispatch-cursor` or `dispatch-pie` → status `dispatching` (only if not using `--task-id`)
- During monitor → update `blockers` or `monitor` paths
- After `closeout-feedback-loop` → status `completed` or `failed`

**Mechanical writes:** As of bob-dispatch v1.1.0, passing `--task-id <slug>` to any command (preflight, build, review, audit) causes the router to write scratchpad state automatically via `/home/chris/scripts/bob-dispatch-write-scratchpad.py`. Manual `update-scratchpad` is still needed for non-dispatch events (spec written, closeout, failures).

Bob must read `~/bob-scratchpad.md` at session start (SOUL Rule #0) before taking new work.

**If the file does not exist, create it immediately:**

```bash
cat > ~/bob-scratchpad.md << 'EOF'
# Bob Scratchpad

_No active dispatch tasks._
_Last updated: $(date +%Y-%m-%d)_
EOF
```

Do not skip the read step just because the file was missing — create, then read to confirm.

## File

`/home/chris/bob-scratchpad.md`

Registry pointer: `~/.hermes/skills/.dispatch-registry.json` → `scratchpad`

## Sections

| Section | Purpose |
|---------|---------|
| Active task | One in-flight task only |
| Queued | Short list of next tasks (optional) |
| Last completed | Most recent closed task summary |

## Active task fields

```text
task_id: <slug>
spec: <absolute spec path>
agent: cursor|pi|none
status: idle|spec_ready|dispatching|monitoring|completed|failed
dispatched_at: ISO8601 or (none)
monitor: log path or pi-task id
blockers: none|<reason>
```

Always update the `updated:` timestamp in the header when changing any field.

## Transitions

| Event | Scratchpad change |
|-------|-------------------|
| Spec written | Set Active task fields; status `spec_ready` |
| Dispatch preflight OK | status `dispatching`; record agent + monitor |
| Agent running | status `monitoring` if polling |
| Closeout PASS | Move Active → Last completed; clear Active to idle |
| Closeout FAIL | status `failed`; keep spec path for retry/escalation |
| New task while active | Queue old task or ask Chris — never silently overwrite |

## Hard rules

- One active task at a time unless Chris explicitly parallelizes
- Use absolute paths for spec and monitor
- Do not store full spec bodies — path pointer only
- `todo.md` stays backlog; scratchpad is current focus only
- Gateway restart must not erase scratchpad (file on disk, not memory)

## Reporting

After update, include in Bob replies when relevant:

```text
SCRATCHPAD:
  task_id: <id>
  status: <status>
  spec: <path>
```
