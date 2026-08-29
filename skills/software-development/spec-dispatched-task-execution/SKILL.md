---
name: spec-dispatched-task-execution
description: Use when executing an approved canonical task spec through Bob's OMP dispatch path.
category: software-development
status: active
---

# Spec-Dispatched Task Execution

Bob does not implement non-trivial project changes directly. After the canonical
spec is approved and validated, route it through the Bob-specific policy router,
canonical `agent-dispatch` facade, and CP7 bridge/harness.

## Required sequence

1. Confirm the assigned worktree is clean and the spec names exact files,
   acceptance checks, safety constraints, and stop conditions.
2. Run dry-run preflight and resolve task class, model, and effort from dispatch
   defaults/live OMP catalog.
3. Launch only after required approvals; retain task id, report path, and
   monitor evidence.
4. Verify backend output, exit status, final report, changed files, and every
   acceptance/failure test.
5. Close out with exact commands, exit codes, risks, and state labels.

## Safety

A launch or notification is not completion. Auth, transport, timeout-before-
output, missing report, capability failure, dirty workspace, push, merge,
release, deployment, restart, reset, destructive cleanup, tmux termination,
sudo, credentials, and live-data mutation are STOP boundaries unless explicitly
authorized by the controlling spec and Chris.

## Overview

This skill transfers approved specs to OMP execution.

## When to Use

Use after a canonical spec passes validation and approval.

## Workflow

Check state, preflight, launch, verify, and close out.

## Common Rationalizations

An approved spec still requires current evidence at closeout.

## Red Flags

Missing report, dirty worktree, scope drift, or unverified execution.

## Verification

Run all acceptance and failure checks and record their exit codes.
