---
name: closeout-feedback-loop
description: Use when verifying dispatch acceptance gates and recording evidence, state, and lessons.
category: devops
status: active
---

# Closeout Feedback Loop

Use after an OMP-backed dispatch or any bounded task, before reporting
completion. Do not trust an agent summary, wrapper notification, or launch line
without independent evidence.

## Collect and verify

Collect the router preflight, execution log, final report, closeout artifact, and
scratchpad state. Run the controlling spec's acceptance and failure tests
verbatim. At minimum, inspect:

```bash
git status --short
git diff --stat
test -s /absolute/path/FINAL_REPORT.md
```

Verify changed files, report existence, exit status, acceptance checks, safety
constraints, remaining risks, and commit/push state. Label the result
`REQUESTED`, `LAUNCHED`, `EXECUTED`, `COMPLETED`, or `BLOCKED`; launch is not
completion. Auth, transport, timeout-before-output, missing report, and
capability failures are blocked outcomes.

## Scratchpad and lessons

With `--task-id`, the router updates lifecycle fields mechanically. Otherwise
update `/home/chris/bob-scratchpad.md` manually. On success move the task to
Last completed and clear the active entry; on failure preserve the spec path and
blocker. Record exact commands and exit codes, never just a PASS label.

For a failure or user correction, append a deduplicated lesson to
`/home/chris/bob-lessons.md`. Promote recurring lessons only when evidence shows
repetition. Preserve incident evidence in clearly labeled historical references;
never let it become active routing guidance.

## Closeout report

Include timestamp, route, model/effort resolution, task class, spec, workspace,
status, commit SHA, push state, changed files, verification output, acceptance
checklist, risks, and any STOP reason. Use absolute paths and redact secrets.
Run `session-save.sh "summary"` for behavior-changing work.

```text
CLOSEOUT:
  task_id: <id>
  route: omp|none
  gates: <evidence-backed list>
  outcome: PASS|FAIL|PARTIAL|BLOCKED
  files_touched: <status summary>
  next: <none|chris_review|stop>
```

## Hard boundaries

Do not push, merge, release, deploy, restart, reset, delete destructively,
terminate tmux, use sudo, mutate live data, or edit protected runtime paths
without explicit current authorization. A failed gate is not done; stop and
report it. Do not chain unrelated cleanup or rollout actions into closeout.

## Overview

Closeout converts execution artifacts into an evidence-backed result.

## When to Use

Use after an OMP-backed run or bounded task before reporting completion.

## Workflow

Collect, verify, classify, update state, record lessons, and report.

## Common Rationalizations

Agent summaries and notifications do not replace independent checks.

## Red Flags

Missing report, unexplained diff, failed test, or unclear STOP reason.

## Verification

Record every command, exit code, acceptance result, and remaining risk.
