---
name: update-scratchpad
description: Use when maintaining Bob's single active-task state across dispatch sessions.
category: devops
status: active
---

# Update Scratchpad

The scratchpad is current task state, not a second spec. Store an absolute spec
path and concise status; keep requirements and routing policy in the canonical
spec and active skills.

## File and lifecycle

File: `/home/chris/bob-scratchpad.md`

When `--task-id` is supplied, the policy router updates dispatch lifecycle state
mechanically. Update manually for spec creation, non-dispatch events, closeout,
and failures. Read before starting new work. Never silently overwrite an active
task; queue it or ask Chris.

Allowed statuses: `idle`, `spec_ready`, `dispatching`, `monitoring`,
`completed`, `failed`.

```text
task_id: <slug>
spec: /absolute/path/SPEC.md
route: omp|none
status: idle|spec_ready|dispatching|monitoring|completed|failed
dispatched_at: ISO8601 or (none)
monitor: report or log path
blockers: none|<reason>
updated: ISO8601
```

Use `route: omp` for active execution. The historical `pi` value is not an
active route and must not be added to new state.

## Transitions

- Spec written → `spec_ready`.
- Preflight accepted → `dispatching`.
- Agent is being observed → `monitoring`.
- Verified acceptance → `completed`, then clear active task.
- Failed gate or blocked capability → `failed`, preserve spec and blocker.

Record exact verification commands and exit codes at closeout. Do not store full
spec bodies, secrets, tokens, or live data in the scratchpad.

## Overview

The scratchpad stores current state, not duplicate policy or spec content.

## When to Use

Use at task start, dispatch transitions, monitoring, and closeout.

## Workflow

Read, update one active task, record evidence, and clear on verified completion.

## Common Rationalizations

Automatic lifecycle updates do not replace closeout evidence.

## Red Flags

Multiple active tasks, relative paths, full specs, or stale status.

## Verification

Confirm the absolute spec path, route, status, blocker, and updated timestamp.
