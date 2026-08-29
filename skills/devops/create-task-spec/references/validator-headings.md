# Validator Heading Reference

## Required Headings (exact names)

`bob-dispatch-validate-spec.py` uses regex `^#+\s*{pattern}\b` to detect required sections.

| Heading | Validator patterns | Example |
|---------|-------------------|---------|
| `## Objective` | `objective`, `goal`, `purpose` | `## Objective` |
| `## Context` | `context`, `background` | `## Context` |
| `## Acceptance` | `acceptance`, `pass/fail gates`, `requirements` | `## Acceptance` |
| `## Safety` | `safety`, `non-goals`, `forbidden`, `stop conditions`, `explicitly permitted` | `## Safety` |

## Recommended Headings (not validated)

| Heading | Purpose |
|---------|---------|
| `## Requirements` | Functional/non-functional requirements |
| `## Failure Tests` | Failure mode verification |
| `## Reporting` | Closeout report format |
| `## Stop Conditions` | Abort conditions (nest under `## Safety` if preferred) |
| `## Read-First Files` | Source files to read before implementing |
| `## Files Touched` | Expected file read/write list |

## Pitfall: Variant Headings

The validator regex uses word boundaries (`\b`). While `## Acceptance Criteria` may technically match `acceptance\b` (boundary between `e` and space), **do not rely on this**. Use the canonical heading names exactly.

**Wrong:** `## Acceptance Criteria`, `## Stop Conditions` (as primary), `## Overview`, `## Summary`
**Right:** `## Acceptance`, `## Safety` (with `### Stop Conditions` nested underneath if desired)

## Validation Command

```bash
python3 /home/chris/scripts/bob-dispatch-validate-spec.py <spec-path>
```

Exit 0 = PASS. Exit 2 = FAIL (missing sections or production keywords without permission).

## Smoke Test Result (2026-06-16)

A SPEC using all canonical headings passed validation on first try after fixing heading names. The validator is strict but predictable — use the exact heading names above and it will pass.
