# Dispatch Improvement Recommendations — 2026-06-22 Synthesis

**Source:** Consolidated from 8 dispatch-related skills (build-dispatch, dispatch-cursor, dispatch-pie, closeout-feedback-loop, create-task-spec, orchestrator-task-creation, orchestrator-oc-dispatch-flow, spec-dispatched-task-execution) plus bob-role-boundary.

## Summary of Findings

| Priority | Count | Themes |
|----------|-------|--------|
| P0 — Critical | 3 | Routing regex bugs, hermetic test enforcement, smoke test gate |
| P1 — High | 4 | Unified monitoring, status normalization, validator enforcement, scope classification |
| P2 — Medium | 5 | Timeout scaling, single-step default, WAIT_COMMAND enforcement, identity verification, documentation |
| P3 — Low | 3 | Negative fixtures, unified Pi output contract, OC auto-reset |

## Key Anti-Patterns Identified

1. **"Dry-run passed, so dispatch will work"** — Dry-run doesn't exercise live agent execution
2. **"The agent said it's done"** — Always verify independently
3. **"This similar task is close enough"** — 3 independent checks before claiming completion
4. **"Let me just chain this one extra action"** — One action at a time; stop and report
5. **"The pane is at bash, so the agent failed"** — Pane at bash after exit 0 is normal in headless followable mode
6. **"I'll just fix this one-line thing myself"** — Bob cannot code; always dispatch
7. **"The spec has all the required headings, so it's ready"** — Check for contradictions, not just heading presence
8. **"I'll weaken this test so it passes"** — Fix the system, never weaken the test
9. **"Guard subprocess only needs to check one wrapper"** — Must guard BOTH Bob and OC wrappers
10. **"The validator regex is just implementation detail"** — Routing regex IS the routing policy; test it

## Full Report

The complete 23KB report with detailed findings, recommendations, and prioritized action items is archived at `/tmp/dispatch-synthesis/recommendations.md`.
