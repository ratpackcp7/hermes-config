# Pi Dispatch ntfy Gap — 2026-06-17 (FIXED)

## Problem

The `bob-dispatch` Pi dispatch path (lines ~311-316 of `/home/chris/bin/bob-dispatch`) did **not** send ntfy notifications on completion or failure. It also didn't write closeout files or update the scratchpad.

## Root Cause

The Pi path was added as a minimal `exec` wrapper without the ntfy + closeout + scratchpad infrastructure that the Cursor followable path had.

## Fix Applied (2026-06-17)

Cursor updated `bob-dispatch` Pi path (spec: `bob-dispatch-pi-notify-fix-SPEC.md`) to match Cursor followable path:
- `load_ntfy` called before dispatch
- `bob_ntfy_completed` on exit 0, `bob_ntfy_failed` on non-zero
- `write_closeout` writes closeout file
- `$SCRATCHPAD_WRITER` updates scratchpad
- `--no-notify` flag respected

## Verification

Smoke test (`pi-notify-smoke-test`) dispatched to Pi on 2026-06-17:
- ntfy sent (HTTP 200, `CP7 report-ready: bob — completed`)
- Closeout file written to `~/swap/bob-dispatch-closeouts/`
- Scratchpad updated with task status
- Pi task completed exit 0

## Status: RESOLVED

No workaround needed. Pi dispatches now notify automatically.

## Discovery

Found 2026-06-17 when Chris asked "why no notifications?" after Pi completed the dashboard-home-scroll-fix task.
