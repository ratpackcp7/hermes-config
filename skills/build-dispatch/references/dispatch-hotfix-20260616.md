# Dispatch Reliability Hotfix — Session 2026-06-16

## What was attempted

Narrow hotfix to eliminate false DISPATCHED reports from Bob's Cursor dispatch pipeline.

## Changes made

### cursorl (v1.4.0 → v1.5.0)
1. `cursorl_run_micro_dispatch`: Moved `TASK_POINTER_SENT=yes` from pre-execution to post-execution. Now prints STOP if process killed.
2. `cursorl_dispatch_task_interactive`: Added post-send verification — checks if agent is still idle at prompt after 2s.
3. `cursorl_pane_is_cursor_process`: Added `script` to recognized processes (runner wraps cursor-agent in `script -f -q -c`).
4. New `cursorl_validate_session_name()`: Rejects path-traversal session names (`/`, `..`, leading `.`).
5. `cursorl_safe_name()`: Restored to original (no path-traversal check).

### bob-dispatch (v1.1.0 → v1.2.0)
1. Added `--followable` flag: uses `cursorl --session` instead of `cursorl --micro-dispatch`.
2. Post-dispatch verification: checks `tmux has-session` after cursorl returns.
3. Reports `DISPATCHED (followable)` with `SESSION` and `FOLLOW` command.

## Smoke test results: 5 PASS / 3 FAIL

### Test 2 (task pointer submitted) — FAIL
**Cause:** `cursorl_dispatch_task_interactive` failed at `cursorl_check_session_ready_for_injection` because pane was `bash` (script wrapper had exited). The task pointer was never submitted.

**Root cause:** The runner script uses `script -f -q -c "cursor-agent ..."` which exits when cursor-agent finishes, falling through to `exec bash`. By the time verification runs, the pane is at bash.

**Fix needed:** Either (a) keep `script` alive longer, (b) restructure runner to not use `script`, or (c) accept that the pane will be `bash` after agent exits and handle this in detection.

### Test 3 (bogus session names) — FAIL (first run only)
**Cause:** `cursorl_validate_session_name` was added after the first smoke run. With the validation in place, this test should pass on re-run.

### Test 5 (scratchpad updated) — PASS but misleading
**Cause:** `DISPATCHED (followable)` was reported even though Cursor Agent wasn't running. bob-dispatch only checks `tmux has-session`, not execution state.

**Fix needed:** bob-dispatch followable path must also verify pane is not idle at prompt / not fallen back to bash.

## Key lessons

1. **Never relax smoke tests to pass broken behavior** — fix the code, not the test
2. **tty log activity ≠ current execution** — if pane is `bash`, the session has ended
3. **`script` wrapper detection** — cursorl runner uses `script -f -q -c`, pane command is `script` not `cursor-agent`
4. **Sanitization ≠ rejection** — `cursorl_safe_name` sanitizes for filesystem use; `cursorl_validate_session_name` rejects path-traversal names
5. **bob-dispatch followable verification is incomplete** — only checks session existence, not execution state

## Status: STOP — REVIEW_REQUIRED

Do not continue patching until Chris reviews. The core issue (cursorl runner detection + bob-dispatch followable verification) needs a reviewed SPEC update.
