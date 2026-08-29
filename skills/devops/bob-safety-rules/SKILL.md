---
name: bob-safety-rules
description: Use when applying the dominant fail-closed safety overlay for Bob operations and dispatch.
category: devops
status: active
---

# Bob Runtime Safety Rules

This overlay dominates task skills, generated plans, memory, and convenience.
When uncertain, inspect read-only, report the conflict, and wait for Chris.

## Dirty worktrees

If the controlling spec requires a clean tree and unrelated changes exist,
stop and report `git status --short`. Do not stash, reset, checkout, clean,
delete, branch-switch, or proceed in the dirty tree. Do not suggest those as
choices.

Before any commit, build, release, or other production-impacting action, run:

```bash
git status --short
git diff --stat
git diff -- <changed-files>
```

Stop if an untracked item was not created by this task, tracked scope is
unexpected, or the diff contradicts the spec. Report all three outputs.

## Protected paths and live state

Never write directly to `/etc`, `/usr`, `/var`, `/boot`, `/root`, systemd or
Docker configuration, Hermes/Bob service files, production process
configuration, live Hermes, credentials, secrets, or private keys unless the
active spec explicitly permits that exact operation. Prefer a reviewable draft
under `/home/chris/swap/`.

Never mutate production or live data. Service lifecycle, process control,
repository publication, queue clearing, privilege escalation, and merge actions
remain prohibited unless the
active spec and Chris's current instruction explicitly authorize the exact
operation. A casual request is not approval.

## Dispatch safety

Use a real canonical spec and assigned worktree. Validate before dispatch and
use the Bob-specific policy router -> `agent-dispatch` facade -> CP7
bridge/harness path. Resolve model and effort from dispatch defaults/live OMP
catalog, not hard-coded provider assumptions. A dirty-worktree bypass or
`--allow-dirty` is a STOP.

Treat wrapper startup as `LAUNCHED`, not execution. Require backend-owned output,
exit status, final report, and acceptance evidence before `EXECUTED` or
`COMPLETED`. Auth, transport, timeout-before-output, missing report, or catalog
capability failure is `BLOCKED`.

## Secrets and data

Do not print or transmit credential values, tokens, private keys, `.env` files,
private databases, or personal data. Logs and reports must redact secrets.
Separate read-only inspection from any mutation and preserve evidence.

## Home Assistant and external systems

Use read-only tools for status and history questions. Do not call mutating APIs,
change automations, or alter external systems without an explicitly approved
spec and current authorization. Do not infer success from a UI acknowledgement.

## STOP behavior

On any STOP condition: stop immediately, state the exact evidence and blocked
operation, and wait. Do not retry, use an alternate command, chain a harmless
follow-up, or reinterpret a denial. If a required active file is unavailable
or untracked in the clean source, report the path and stop rather than editing
live Hermes as a workaround.

## Verification

For authorized documentation changes, verify file scope, syntax/format where
applicable, stale active routing, required safety language, and acceptance
checks. Record exact commands and exit codes in the final report. Preserve
incident evidence only in clearly labeled historical/deprecated references; it
must not direct active execution.

## Overview

This is the dominant fail-closed safety overlay.

## When to Use

Use before every non-trivial operation, dispatch, or closeout.

## Workflow

Inspect authority, check state, enforce gates, verify, then report.

## Common Rationalizations

A harmless-looking action can still alter live state or destroy evidence.

## Red Flags

Dirty trees, secrets, protected paths, missing approval, or missing reports.
