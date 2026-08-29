# Smoke Test Findings — dispatch-smoke-20260616

**Date:** 2026-06-16
**Task ID:** `dispatch-smoke-20260616`
**SPEC:** `/home/chris/swap/specs/bob-dispatch-smoke-test.md`
**RUN_REPORT:** `/home/chris/swap/specs/bob-dispatch-smoke-test-RUN_REPORT.md`

## Results: 5/5 PASS

| Test | Result | Notes |
|------|--------|-------|
| TC-1: Default model composer-2.5 non-fast | PASS | model: composer-2.5, fast: non-fast, agent: cursor |
| TC-2: Fast model rejected | PASS | `composer-2.5-fast` → exit 2, clear error |
| TC-3: OC agent rejected without --legacy-oc | PASS | `--agent oc` → exit 2 |
| TC-4: Scratchpad updated | PASS | Manual update via `update-scratchpad` skill (router does NOT auto-update) |
| TC-5: Closeout report produced | PASS | Router JSON dispatch state serves as closeout in dry-run |

## Findings

### FINDING-1: Scratchpad not auto-written

`bob-dispatch preflight` and `bob-dispatch build` do NOT update `~/bob-scratchpad.md`. Bob must call `update-scratchpad` manually. This is a process risk — easy to forget, leaves scratchpad stale.

**Fix planned:** SPEC `dispatch-scratchpad-closeout-20260616` — add `--task-id` and `--scratchpad` options to `bob-dispatch`; write scratchpad mechanically via Python helper.

### FINDING-2: Validator requires exact heading names

`bob-dispatch-validate-spec.py` uses strict regex on headings. Required: `## Objective`, `## Context`, `## Safety`, `## Acceptance`. Variants like `## Acceptance Criteria` may or may not pass depending on word-boundary behavior — use canonical names.

**Fix applied:** `create-task-spec` skill updated with explicit heading table and pitfall note.

## Gateway Restart

- Completed: 2026-06-16 17:20:07 CDT
- Method: `/home/chris/.hermes/scripts/safe-restart-gateway.sh`
- Post-restart preflight: PASS
