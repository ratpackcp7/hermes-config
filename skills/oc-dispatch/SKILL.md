---
name: oc-dispatch
description: "LEGACY: OpenCode OCSPEC dispatch (sidelined 2026-06-15). Use build-dispatch + bob-dispatch for all new work."
category: devops
deprecated: true
---

# OC Dispatch — Legacy Pointer

> **SIDELINED (2026-06-15).** Do not use as default.

## Use instead

1. Load **`build-dispatch`** — Cursor-first routing policy.
2. Validate and write specs with **`create-task-spec`**.
3. Dispatch via **`/home/chris/bin/bob-dispatch`** (never raw `cursorl`/`pi-task`).
4. Monitor with **`dispatch-cursor`** or **`dispatch-pie`**.
5. Close out with **`closeout-feedback-loop`**.

**Wiki:** `/home/chris/wiki/runbooks/bob-build-agent-routing.md`  
**Registry:** `/home/chris/.hermes/skills/.dispatch-registry.json`

## Current routing

| Task | Agent | Command |
|------|-------|---------|
| Build | Cursor (default) | `bob-dispatch build --spec PATH --workspace PATH` |
| Review / audit | Pi | `bob-dispatch review\|audit --spec PATH` |
| OC (Chris explicit only) | Legacy | `bob-dispatch build --agent oc --legacy-oc ...` or historical `oc-feed.sh` |

## OCSPEC forms (Telegram)

```text
OCSPEC <task-id>
<full markdown spec>
```

```text
OCSPEC-SHORT <task-id>
objective: ...
files: ...
acceptance: ...
```

Bob expands short form → writes spec → dispatches with path pointer only.

## Historical OC wrappers (not canonical)

- `/home/chris/cp7-bridge/scripts/oc-feed.sh`
- `/home/chris/cp7-bridge/scripts/oc-dispatch-with-ntfy.sh`

Use only when Chris **explicitly** requests OpenCode.

## Full historical skill body

Archived under `/home/chris/swap/bob-production-routing-batch-20260616T154342Z/backups/.hermes/skills/oc-dispatch/SKILL.md`
