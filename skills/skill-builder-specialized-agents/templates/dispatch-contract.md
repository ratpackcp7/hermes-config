---
contract_version: 1
task_id: replace-with-kebab-task-id
orchestrator: bob
execution_role: agent-dispatch
agent: omp
task_class: build
risk: medium
workspace: /absolute/path/to/assigned/worktree
spec: /absolute/path/to/non-placeholder-spec.md
oc_explicitly_requested: false
---

# Specialized Agent Dispatch Contract

## Objective

Replace with a bounded action, named target, and observable outcome.

## Context

Record evidence, constraints, and prior decisions.

## Read-first files

List absolute paths workers must inspect.

## Model/capability preflight

Record dispatcher OMP preflight, config/catalog resolution, effort, runtime, and write coverage.

## Non-goals

List excluded work and prohibited activation/publication.

## AcerServer safety rules

List protected paths, permissions, and approval gates.

## Implementation requirements

List bounded files, behavior, and exact verification commands.

## Failure tests

List negative tests and fail-closed behavior.

## Pass/fail acceptance gates

List observable acceptance criteria.

## Reporting format

List absolute report path and required evidence.

## Stop conditions

Stop on missing authority, scope conflict, dirty protected state, or failed gate.

## Creation Report

- Files changed: list paths or `none`.
- Verification: list each command and PASS/FAIL.
- Remaining risks: list known limitations or `none`.
- Stop reason: task complete or exact blocking gate.
