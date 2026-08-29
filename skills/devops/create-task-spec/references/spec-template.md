# SPEC Template — Canonical Eleven-Field Contract

Use this template for every non-trivial dispatch. The on-disk SPEC is the worker
source of truth; pass a short pointer to it rather than reconstructing a prompt.

```markdown
# SPEC: <Title>

## Objective
<Measurable outcome and bounded target.>

## Context
<Reason, evidence, constraints, and prior decisions.>

## Read-first files
<- Absolute paths workers must inspect before implementation.>

## Model/capability preflight
<Use dispatcher OMP preflight; resolve model, effort, runtime, and write coverage from config/catalog.>

## Non-goals
<- Explicitly excluded work, including live activation and publication unless authorized.>

## AcerServer safety rules
<- Protected paths, permissions, forbidden operations, and approval gates.>

## Implementation requirements
<Bounded files, behavior, and verification commands.>

## Failure tests
<Negative tests and fail-closed behavior.>

## Pass/fail acceptance gates
<Observable gates and exit criteria.>

## Reporting format
<Absolute report path and required evidence.>

## Stop conditions
<Exact abort boundaries and blocker report.>
```

## Validator compatibility

The repository validator may recognize legacy names such as `Requirements`,
`Acceptance`, or `Safety` mechanically. Those aliases map to the corresponding
canonical fields only for compatibility; they do not replace any of the eleven
headings in current specs.

## Validator command

```bash
python3 /home/chris/scripts/bob-dispatch-validate-spec.py /path/to/SPEC.md
```
