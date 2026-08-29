# Smoke Test Failures — 2026-06-16

## Session summary

Multiple attempts to fix followable dispatch race condition. Key failures:

### Failure 1: bash pane rejection
- `cursorl_check_session_ready_for_injection` rejected `bash` panes unconditionally
- Pointer never sent despite session existing and agent starting
- Fix: tolerate `bash` during bounded startup wait

### Failure 2: cursorl_agent_at_input false-positive
- Function matched "Cursor Agent" banner text
- Post-send check reported "idle" even when agent executing
- Fix: remove "Cursor Agent" from match pattern

### Failure 3: script wrapper exit
- `script -f -q -c` exited before verification, pane fell to `bash`
- Fix: start cursor-agent directly in tmux (no script wrapper)

### Failure 4: stale session reuse
- `cursorl --session` reused existing sessions with `bash` pane
- Fix: fresh session creation for followable mode; kill stale sessions before dispatch

## Resolution

External agent (Cursor) implemented the fix. Smoke test 7/7 PASS. Dashboard Batch A dispatched successfully.
