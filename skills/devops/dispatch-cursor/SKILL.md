---
name: dispatch-cursor
description: Use when launching and monitoring OMP build execution through the canonical Bob dispatch facade.
category: devops
status: active
---

# Dispatch OMP Build

## When to use

- Default for `build` and `backend-fix` after a canonical spec is validated.
- Use after `create-task-spec` for OCSPEC or OCSPEC-SHORT input.
- Bob dispatches; the OMP-backed execution agent implements.
- Load `bob-role-boundary` and `bob-safety-rules` first.

## Prerequisites

- Assigned worktree exists and is clean.
- Spec path exists and passes the repository validator.
- Required approvals and safety boundaries are recorded.
- Task id and final report path are explicit.
- Model and effort are resolved from dispatch defaults/live OMP catalog.

## Canonical SPEC contract

The on-disk SPEC contains Objective, Context, Read-first files,
Model/capability preflight, Non-goals, AcerServer safety rules, Implementation
requirements, Failure tests, Pass/fail acceptance gates, Reporting format, and
Stop conditions. Send the worker a pointer to that file.

## Command shape

```bash
/home/chris/bin/bob-dispatch route \
  --task-class backend-fix \
  --spec /absolute/path/SPEC.md \
  --workspace /absolute/path/worktree \
  --task-id <slug> \
  --final-report /absolute/path/FINAL_REPORT.md \
  --followable
```

Run dry-run preflight first. Never dispatch to a broad home directory, bypass a
dirty-worktree gate, or use an undocumented direct backend. Do not use
`--allow-dirty` without explicit authorization in the active spec and current
instruction.

## Plan-first

When Chris requests a plan, the spec must require a structured plan naming files,
changes, verification, risks, and an approval wait. Relay the plan and do not
permit implementation before approval.

## Monitor and verify

Record the returned follow, monitor, wait, notification, and report paths. A
notification or wrapper start proves only `LAUNCHED`. Verify independently with:

```bash
git status --short
git diff --stat
test -s /absolute/path/FINAL_REPORT.md
```

Then run every acceptance and failure test verbatim and record exit codes. Mark
execution `EXECUTED` only after backend output and a successful exit; mark
`COMPLETED` only after acceptance evidence. Auth, transport, timeout-before-
output, missing report, or OMP capability failure is `BLOCKED`.

## Safety

Push, merge, release, deployment, restart, reset, destructive cleanup, tmux
termination, sudo, credential access, live-data mutation, and protected runtime
changes remain STOP boundaries. Use `closeout-feedback-loop` for final evidence.

## Overview

This skill covers OMP build execution and monitoring.

## When to Use

Use for approved build-class work after preflight validation.

## Workflow

Preflight, launch, monitor, independently verify, and close out.

## Common Rationalizations

A follow command or notification is not acceptance evidence.

## Red Flags

Missing worktree, report path, approval, or live catalog resolution.

## Verification

Run status, diff, report, acceptance, and failure checks with exit codes.
