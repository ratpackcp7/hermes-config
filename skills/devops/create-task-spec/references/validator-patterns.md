# Validator Reference: bob-dispatch-validate-spec.py

**File:** `/home/chris/scripts/bob-dispatch-validate-spec.py`

## Required sections (regex patterns)

The validator checks for Markdown headings matching these patterns (case-insensitive, `^#+\s*{pat}\b`):

```python
REQUIRED_SECTIONS = {
    "objective":    [r"objective", r"goal", r"purpose"],
    "context":      [r"context", r"background"],
    "acceptance":   [r"acceptance", r"pass/fail\s+gates?", r"pass\s*/\s*fail", r"requirements"],
    "safety":       [r"safety", r"non-goals?", r"forbidden", r"stop\s+conditions?", r"explicitly\s+permitted"],
}
```

## Passing heading examples

| Section | Passes | Fails |
|---------|--------|-------|
| Objective | `## Objective`, `## Goal`, `## Purpose` | — |
| Context | `## Context`, `## Background` | `## Contextual Notes` (no `\b` match for "context") |
| Acceptance | `## Acceptance`, `## Requirements`, `## Pass/Fail Gates` | `## Acceptance Criteria` — actually **passes** (word boundary `\b` matches "Acceptance" before space) |
| Safety | `## Safety`, `## Stop Conditions`, `## Non-Goals`, `## Forbidden` | — |

## Common failure: missing Context section

The most common validation failure is a spec that has `## Objective`, `## Acceptance`, and `## Stop Conditions` but no `## Context` heading. Always include `## Context` (or `## Background`).

## Production keywords gate

If the spec body contains production keywords (`systemctl restart`, `docker restart`, `kill`, `deploy`, `gateway restart`, `hermes-gateway`), the spec MUST contain `production: permitted` or `production-impacting...permit` somewhere, or validation fails — **unless** the keyword is in denial context or inside an excluded safety section.

**Scan scope:**
- When `## Requirements` is present, only content from `## Requirements` onward is scanned (after safety sections are stripped).
- When `## Requirements` is absent, the entire file is scanned except `## Safety`, `## Non-goals`, `## Stop Conditions`, and `## Forbidden` sections.
- Safety-denial prefixes (`no`, `do not`, `don't`, `never`, `without`, `avoid`, `must not`, `shall not`) before a keyword on the same line are treated as denials, not production actions.

**Trigger words (exact regex):**

| Pattern | Matches | Denial-safe examples |
|---------|---------|---------------------|
| `systemctl restart` | exact phrase | "No systemctl restart", "Do not systemctl restart" |
| `docker restart` | exact phrase | "No docker restart", "Avoid docker restart" |
| `\bkill\b` | kill, killed, killing | "Do not kill processes", "No kill" |
| `\bdeploy\b` | deploy, deployment, deployed | "No deploy/restart", "Do not deploy" |
| `gateway restart` | exact phrase | "No gateway restart" |
| `hermes-gateway` | exact phrase | (rare in denials) |

**`production: permitted` placement:** Put it in the Objective/frontmatter as a standalone line when the spec genuinely requires production actions:

```
production: permitted
```

Or use the safety frontmatter pattern for no-production specs:

```
production-impacting actions allowed: no
live DB writes allowed: no
service restart allowed: no
production data mutation allowed: no
```

## False-Positive Test Cases (now PASS)

These fixtures validate correctly after the denial-context fix (run with `python3 bob-dispatch-validate-spec.py --test`):

| Fixture | Why it passes |
|---------|---------------|
| `denial-no-deploy` | Safety section excluded from scan; denial phrases in Safety |
| `denial-frontmatter` | `service restart allowed: no` does not match production keywords |

### Previously confirmed false positives (now fixed)

| Safety-denial phrase | Triggered by | Fix |
|----------------------|-------------|-----|
| `No deploy/restart` | `\bdeploy\b` | Safety section excluded + denial prefix detection |
| `Do not deploy` | `\bdeploy\b` | Denial prefix detection |
| `No docker restart` | `docker\s+restart` | Safety section excluded + denial prefix detection |
| `Do not kill processes` | `\bkill\b` | Denial prefix detection |
| `No systemctl restart` | `systemctl\s+restart` | Safety section excluded + denial prefix detection |

## True-Positive Test Cases (must FAIL without permit)

| Fixture | Trigger |
|---------|---------|
| `true-positive-deploy` | "Deploy the service" in Objective |
| `true-positive-restart` | "systemctl restart hermes-gateway" in Requirements |

## True-Positive with Permit (must PASS)

| Fixture | Allowlist |
|---------|-----------|
| `permitted-deploy` | `production: permitted` in Objective |

## Real-world example

This session (2026-06-16): SPEC failed validation with `missing section: context` because the draft had `## Objective`, `## Scope`, `## Test Cases`, `## Acceptance Criteria`, `## Stop Conditions`, `## Files Touched` — but no `## Context`. Fix: add `## Context` section.
