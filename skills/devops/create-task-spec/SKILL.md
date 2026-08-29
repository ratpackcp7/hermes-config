---
name: create-task-spec
description: Use when expanding short requests into canonical, validated dispatch specs.
category: devops
status: active
---

# Create Task Spec

Use for vague non-trivial requests and before any dispatch. Write the spec to an
approved path, validate it, and obtain required approval before launching.

## Canonical paths

Use `/home/chris/swap/specs/<task-id>.md` by default. Other allowed roots are
`/home/chris/oc-specs/`, project `plans/` or `specs/`, and
`/home/chris/cp7-bridge/specs/`. Never write a live Hermes checkout as a
workaround.

## Canonical headings

Use these headings exactly; do not create alternate schemas:

```markdown
## Objective
## Context
## Requirements
## Acceptance
## Safety
## Failure Tests
## Reporting
## Stop Conditions
```

Objective states the measurable outcome. Context records evidence and
constraints. Requirements bound the work and exact files. Acceptance contains
observable checks and exit criteria. Safety names protected paths, permissions,
and forbidden operations. Failure Tests define expected fail-closed behavior.
Reporting names the absolute report path and evidence. Stop Conditions define
when execution aborts.

## Short-form expansion

Accept:

```text
OCSPEC-SHORT <task-id>
objective: ...
context: ...
requirements: ...
acceptance: ...
safety: ...
```

Expand it into the headings above. Full `OCSPEC <task-id>` input still requires
normalization and validation. Do not treat the ingress label as a runtime or
provider selection.

## Validation gate

Before dispatch, confirm the file exists, required headings are non-empty, the
workspace and files are bounded, acceptance and failure tests are executable,
and safety/stop conditions are explicit. Run the repository validator and fix
its findings in the spec; do not weaken the validator or route around it.

When matching multi-word keywords in shell or scripts, use explicit whitespace
or literal punctuation; never use an unescaped dot as a wildcard. Production
keywords require the validator's explicit permission marker, even when written
as a negative safety constraint.

## Routing and safety

After validation, use `build-dispatch`. The Bob-specific policy router resolves
class, model, and effort from defaults/live OMP catalog, passes the contract to
the canonical `agent-dispatch` facade, and the CP7 bridge/harness executes it.
Do not hard-code providers or add alternate schemas. A real approval/STOP gate
always wins over convenience.

## Overview

This skill creates the single source-of-truth task contract.

## When to Use

Use before every non-trivial dispatch and for underspecified work.

## Workflow

Expand, write, validate, approve, and hand off the canonical spec.

## Common Rationalizations

A short request is not a substitute for acceptance or safety sections.

## Red Flags

Missing headings, placeholders, broad files, or implicit permissions.

## Verification

Run the validator and confirm all required sections contain real content.
