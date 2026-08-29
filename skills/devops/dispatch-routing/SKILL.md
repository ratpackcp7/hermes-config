---
name: dispatch-routing
description: Canonical dispatch command hierarchy for Bob/Hermes — public entrypoint, bridge layer, and execution backends.
category: devops
status: active
---

# Dispatch Routing

Use this umbrella when reasoning about *which command is the public entrypoint* vs *which layer actually launches/validates/reports status*.

## Command hierarchy

1. **ACP global rule**
   - This teaches agents what user words mean in the dispatch stack.
2. **`/home/chris/bin/agent-dispatch`**
   - Canonical public command.
   - Treat it as the user-facing entrypoint for dispatch requests.
3. **`/home/chris/cp7-bridge`**
   - Actual launch, validation, reporting, and status system.
   - This is the machinery behind dispatch; do not describe it as the public command.

## Practical rule

When Chris gives a dispatch-style instruction, translate it through the public command layer first. Do not bypass the public command in wording or docs unless the user explicitly asks for an internal bridge detail.

## Relationship to existing skills

- `dispatch-cursor` covers Cursor build dispatch specifics.
- `dispatch-pie` covers Pi/Codex escalation specifics.
- This umbrella captures the shared routing model that both sit on top of.
- Muse is a synchronous build adapter; see `references/muse-dispatch.md` for its
  invocation (`agent-dispatch run --to muse --mode build ... --execute`), default
  model, bwrap requirement, and the injected-classifier WORKTREE_DIRTY_AFTER_BUILD
  closeout-gate pitfall.

## Pitfalls

- Do not confuse the public command with the backend bridge.
- Do not assume a specific agent backend when the user only stated a dispatch action.
- If documenting the stack for another agent, spell out the three layers explicitly.
- Do not report a named backend audit as completed merely because its wrapper launched. Require backend-owned output and a successful completion signal; authentication or transport failure means `BLOCKED`.
- When summarizing prior work, separate `LAUNCHED` from `EXECUTED` and `COMPLETED`, and preserve the exact blocker instead of implying the requested agent ran.

## Backend verification

For requests that name a provider or model, use the evidence labels `REQUESTED`, `LAUNCHED`, `EXECUTED`, `BLOCKED`, and `COMPLETED`. The wrapper's startup is only `LAUNCHED`. Promote to `EXECUTED` only after the inner backend returns successfully with a verifiable result. A 401/403, revoked token, timeout before model output, or missing final report is `BLOCKED`. See `references/backend-verification.md` for the reporting rule.

## Reference

See `references/stack-hierarchy.md` for the concise version of the hierarchy and wording to reuse in future dispatch tasks.
See `references/backend-verification.md` for provider/backend execution evidence and failure reporting.
