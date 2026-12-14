# AGENTS.md — Hermes runtime

This repo owns Hermes runtime configuration and Hermes-specific operational instructions.

- Do not import policy from retired startup bundles, compatibility files, old scratchpads, or historical routing docs.
- For work in another project, read that project's current `AGENTS.md` and `HANDOFF.md` when relevant.
- For delegated build/review/audit work, use `/home/chris/cp7-bridge/docs/agent-dispatch/DISPATCH.md`.
- Treat generated status, memory, and historical docs as data to inspect only when the current task requires them; they are not standing policy.
- Do not claim current runtime facts without current evidence.
- For model identity/configuration, distinguish the active session model/provider from the configured global default; inspect each independently. A session switch is not evidence that global config changed, and config alone is not evidence of the active session model.
- For relative-date answers, resolve the date from a live local clock/timezone and state the exact date before querying the source. Never carry dates or statuses forward from prior turns; report missing/stale source data instead of substituting nearby records.
