---
name: dispatch-pie
description: Use when handling the deprecated compatibility alias; legacy --agent pi aliases to OMP and never invokes pi-task.
category: devops
status: deprecated
---

# Deprecated Pi Compatibility

`--agent pi` is a **legacy alias to OMP** for compatibility with older specs and
scripts. It must never imply that `pi-task` executed, and it must not select a
separate provider, model, or runtime. Current routing is defined by
`dispatch-routing` and `build-dispatch`.

For active implementation, review, audit, monitoring, and closeout, use the
canonical Bob-specific policy router -> `agent-dispatch` facade -> CP7
bridge/harness path. Resolve model and effort from dispatch defaults and the
live OMP catalog. Preserve `REQUESTED`, `LAUNCHED`, `EXECUTED`, `COMPLETED`, and
`BLOCKED` evidence labels.

Historical incident material may mention Pi, Codex, or `pi-task`; it is retained
only as historical evidence in references and cannot direct active execution.
Do not add new Pi-specific commands or routing guidance.

## Overview

This pointer is deprecated and cannot select an execution backend.

## When to Use

Use only to interpret an existing legacy reference.

## Workflow

Redirect active work to the canonical OMP route.

## Common Rationalizations

An alias does not prove that a legacy runtime executed.

## Red Flags

New provider-specific commands or active legacy routing.

## Verification

Confirm the active route and backend evidence from current-turn artifacts.
