---
name: build-dispatch
description: Use when validating bounded specs and routing Bob build work through the canonical dispatch facade.
category: devops
status: active
---

# Build Dispatch

## Purpose

Accept a canonical task spec, validate its scope and safety, run dispatch
preflight, and route the work. Bob orchestrates; the selected OMP-backed agent
implements or reviews. Bob does not silently expand scope or bypass a gate.

Load `bob-role-boundary` and `bob-safety-rules` before non-trivial work.

## Canonical architecture

1. Bob-specific `bob-dispatch` policy router resolves task class, defaults,
   model, effort, and safety gates.
2. The canonical `agent-dispatch` execution facade carries the approved request.
3. The CP7 bridge/harness launches, validates, monitors, and reports execution.

Do not describe the bridge as the public command or infer a provider from a
user's wording. A named backend is only `EXECUTED` after verifiable output;
startup alone is `LAUNCHED`, and auth, transport, timeout, or missing report is
`BLOCKED`.

## Required spec contract

Every non-trivial SPEC uses these eleven headings, each explicit and non-empty:

- `## Objective`
- `## Context`
- `## Read-first files`
- `## Model/capability preflight`
- `## Non-goals`
- `## AcerServer safety rules`
- `## Implementation requirements`
- `## Failure tests`
- `## Pass/fail acceptance gates`
- `## Reporting format`
- `## Stop conditions`

The on-disk SPEC is the source of truth. Send workers a short pointer to that
file; do not reconstruct a second prompt. Validate it before dispatch, and name
the workspace, task id, bounded files, and verification commands. Mechanical
validators that recognize legacy headings must map them to these fields without
weakening this contract.

## Task classes

| Task class | Route | Contract |
|---|---|---|
| `backend-fix` / `build` | OMP build default | bounded implementation |
| `frontend-implement` | OMP build | requires visual requirements or artifact |
| `review` / `audit` | OMP review path | independent evidence and findings |
| `frontend-qa` | OMP review path | screenshot/diff evidence |
| `frontend-design` | STOP | obtain design artifact first |
| explicit legacy request | compatibility path | only when Chris names it |

Task class must be explicit when ambiguity could change risk or cost. Resolve
model and effort from dispatch defaults and the live OMP catalog; never pin a
provider or invent a model policy in a skill.

## Command shape

```bash
/home/chris/bin/bob-dispatch route \
  --task-class <task-class> \
  --spec /absolute/path/SPEC.md \
  --workspace /absolute/path/worktree \
  --task-id <slug> \
  --final-report /absolute/path/FINAL_REPORT.md \
  --dry-run
```

The dry run must show preflight without exposing credential values. Remove
`--dry-run` only after required approvals and validation pass. Use a worktree,
never a broad home directory. A dirty workspace is a STOP unless the active
spec and Chris explicitly authorize the exact override.

## Plan-first and monitoring

If Chris requests a plan, the spec's first implementation step is a structured
plan listing files, changes, verification, risks, and a wait for approval. Bob
relays that plan; Bob does not implement before approval.

For an approved run, record the task id, route, model/effort resolution, report
path, and monitor command. Verify independently: git status, changed-file diff,
report existence, exit status, and every acceptance/failure test. Distinguish
`REQUESTED`, `LAUNCHED`, `EXECUTED`, `COMPLETED`, and `BLOCKED`.

## Safety gates

STOP and report; do not perform any of these without explicit current
authorization: repository publication, merge, release activation, service
lifecycle change, reset, destructive deletion, tmux termination, privilege
escalation, credential access, or live-data mutation.
Never use `--allow-dirty` to force progress. Never claim completion from a
wrapper launch or notification alone.

## Ingress forms

Telegram may provide either:

```text
OCSPEC <task-id>
<full markdown spec>
```

or:

```text
OCSPEC-SHORT <task-id>
objective: ...
context: ...
requirements: ...
acceptance: ...
safety: ...
```

Expand short input into the canonical schema on disk, validate it, then route.
The task spec is the source of truth; do not duplicate alternate schemas in
skills or scratchpad state.

## Closeout

Use `closeout-feedback-loop` after execution. It must include exact commands and
exit codes, changed files, acceptance results, remaining risks, and commit/push
state. Run `session-save.sh` for behavior-changing work. A failed gate remains
failed; do not declare done or silently repair outside the spec.

## References

- `devops/dispatch-routing` — three-layer architecture.
- `devops/dispatch-cursor` — OMP build monitoring details.
- `devops/dispatch-pie` — deprecated compatibility pointer.
- `devops/create-task-spec` — canonical schema and validator behavior.
- `devops/bob-safety-rules` — dominant safety overlay.
- `references/bridge-dispatch-stack.md` — verified bridge evidence.

## Overview

This skill is the active OMP dispatch contract.

## When to Use

Use for non-trivial builds, reviews, audits, and bounded refactors.

## Workflow

Inspect, validate, preflight, dispatch, verify, and close out in order.

## Common Rationalizations

Launch output is not execution; convenience is not approval.

## Red Flags

Missing spec, dirty workspace, missing report, or unclear ownership.

## Verification

Run the spec checks and record exact commands, exit codes, and artifacts.
