---
name: skill-builder-specialized-agents
description: Use when creating, validating, and routing reusable Hermes skills and bounded specialist contracts.
category: devops
status: active
---

# Skill Builder and Specialized Agents

Create a skill only for a recurring procedure. Bob owns the bounded spec, route,
validation, and evaluation; authoring does not install, activate, or grant
runtime authority.

## Canonical SPEC contract

Non-trivial builder work uses exactly these fields: Objective, Context, Read-first
files, Model/capability preflight, Non-goals, AcerServer safety rules,
Implementation requirements, Failure tests, Pass/fail acceptance gates, Reporting
format, and Stop conditions. Pass workers a pointer to the on-disk SPEC.

## Workflow

1. Decide whether the procedure recurs; keep one-off facts in the wiki or task
   handoff.
2. Classify with `scripts/route-skill-agent.sh`. Non-trivial work is
   `SPEC_FIRST` until an approved spec and assigned worktree exist.
3. Load `agents/skill-agent-builder.md` and preserve Bob's orchestrator boundary.
4. Preview with `scripts/create-skill-agent.sh`, review output, then use `--go`
   only in the assigned source worktree.
5. Validate every skill, specialist definition, and dispatch contract with
   `scripts/validate-skill-agent.sh`.
6. Package only after validation; activation is a separate rollout boundary.
7. Route through Bob's policy router -> `agent-dispatch` facade -> CP7
   bridge/harness. Resolve model and effort from dispatch defaults/live OMP
   catalog; do not add provider-specific policy to a skill.
8. Save the creation report with exact validation evidence.

## Canonical contract

Use the same schema as `create-task-spec`: Objective, Context, Requirements,
Acceptance, Safety, Failure Tests, Reporting, and Stop Conditions. Name exact
files, workspace, task id, verification commands, and forbidden actions. Do not
create a second template or alternate heading vocabulary.

## Bob boundary

- Bob decides whether a reusable skill is appropriate and evaluates the result.
- Skill authoring creates source artifacts; it does not execute their described
  task or activate live Hermes.
- A dispatched specialist receives only a validated, bounded contract.
- Direct work is limited to explicitly classified safe read-only or quick work.
- Push, merge, release, deployment, restart, reset, destructive cleanup, tmux
  termination, sudo, credentials, live-data changes, and protected runtime
  edits are STOP gates.

## Verification

Confirm dry runs create no files, classifiers do not dispatch unexpectedly,
required sections contain real content, validators pass, and generated archives
exclude bytecode and refuse overwrite. Report `REQUESTED`, `LAUNCHED`,
`EXECUTED`, `COMPLETED`, or `BLOCKED` from direct evidence.

## Overview

This skill governs reusable skill authoring and bounded dispatch contracts.

## When to Use

Use when a workflow recurs or an existing skill needs deterministic maintenance.

## Common Rationalizations

Generator output is not validation, and validation is not activation.

## Red Flags

Placeholder sections, overwrite attempts, scope mixing, or missing worktree.
