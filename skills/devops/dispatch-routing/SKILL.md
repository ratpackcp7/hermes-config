---
name: dispatch-routing
description: Use when selecting the canonical Bob dispatch architecture from policy routing through execution and harness.
category: devops
status: active
---

# Dispatch Routing

## Canonical path

Every dispatch request follows this explicit chain:

1. **Bob-specific `bob-dispatch` policy router** — classifies the request,
   applies safety gates, and resolves dispatch defaults, model, and effort.
2. **Canonical `agent-dispatch` execution facade** — accepts the approved
   contract and provides the public execution interface.
3. **CP7 bridge/harness** — launches, validates, monitors, and reports the
   execution.

The policy router is Bob's routing authority; the facade is the execution
boundary; the bridge/harness is the implementation machinery. Do not collapse
these layers or describe the bridge as the public command.

## Canonical SPEC contract

Dispatch contracts use exactly: Objective, Context, Read-first files,
Model/capability preflight, Non-goals, AcerServer safety rules, Implementation
requirements, Failure tests, Pass/fail acceptance gates, Reporting format, and
Stop conditions. Workers receive a pointer to the on-disk SPEC.

## Rules

- Use a canonical on-disk spec before non-trivial dispatch.
- Use the public facade path selected by the router; do not bypass it for an
  undocumented backend.
- Resolve model and effort from dispatch defaults and the live OMP catalog.
- A wrapper launch is `LAUNCHED`, not `EXECUTED` or `COMPLETED`.
- Require backend output, exit status, final report, and acceptance evidence.
- Authentication, transport, timeout-before-output, missing report, or
  capability failure is `BLOCKED`.
- Preserve exact distinctions between `REQUESTED`, `LAUNCHED`, `EXECUTED`,
  `COMPLETED`, and `BLOCKED` in reports.

## Related skills

- `build-dispatch`: task classes, spec gates, and closeout.
- `dispatch-cursor`: OMP build monitoring.
- `dispatch-pie`: deprecated legacy alias pointer.
- `bob-safety-rules`: fail-closed safety overlay.

## Overview

This skill defines the three dispatch layers.

## When to Use

Use when a request names a route, agent, backend, or execution status.

## Workflow

Classify through the policy router, execute through the facade, verify harness evidence.

## Common Rationalizations

The public facade and bridge are distinct boundaries.

## Red Flags

Direct backend calls, inferred providers, or launch-only completion claims.

## Verification

Require backend output, exit status, final report, and acceptance evidence.
