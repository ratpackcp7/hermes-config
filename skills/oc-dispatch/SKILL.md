---
name: oc-dispatch
description: Use when interpreting a legacy OpenCode compatibility pointer; never active default routing.
category: devops
deprecated: true
---

# OC Dispatch — Legacy Pointer

This skill is retained for historical compatibility only. It cannot direct active
execution. Current work uses `build-dispatch`, `create-task-spec`, and the
canonical Bob-specific policy router -> `agent-dispatch` facade -> CP7
bridge/harness path.

Use this path only when Chris explicitly requests the legacy OpenCode runtime.
Do not infer that request from an OCSPEC label. Preserve the canonical spec
schema and all fail-closed safety gates even for compatibility work.

Historical wrappers and incident notes remain in the archived references. They
are evidence only, not current commands. Do not restart services, mutate live
Hermes, bypass validation, or use a dirty workspace.

## Overview

This deprecated pointer cannot direct active execution.

## When to Use

Use only when Chris explicitly names the legacy compatibility runtime.

## Workflow

Redirect active work to the canonical OMP route.

## Common Rationalizations

An ingress label does not select a runtime.

## Red Flags

New legacy commands, bypassed validation, or live-checkout edits.

## Verification

Confirm the request is explicit and the canonical safety contract remains.
