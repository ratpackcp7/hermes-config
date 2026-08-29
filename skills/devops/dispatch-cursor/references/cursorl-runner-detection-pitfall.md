# Cursorl Runner Detection Pitfall

## Problem

The cursorl runner script (`cursorl_write_runner`) uses `script -f -q -c "cursor-agent --model $model"` to capture tty output. When `script` exits, the runner falls through to `exec bash`.

This causes `cursorl_pane_current_command` to return `bash` instead of `cursor-agent`, making `cursorl_check_session_ready_for_injection` reject valid sessions.

## Evidence

- Session tty log shows Cursor Agent started and reached "Plan, search, build" prompt
- `tmux list-panes -F '#{pane_current_command}'` returns `bash`
- `cursorl_dispatch_task_interactive` fails with `STOP_CURSOR_SESSION_NOT_READY`
- The task pointer was never submitted because the agent wasn't "detected"

## Detection workarounds

1. **Check tty log as fallback**: `session.tty.log` in the log directory shows actual agent activity
2. **Add `script` to recognized processes**: `cursorl_pane_is_cursor_process` should include `script`
3. **Timing**: Wait longer before checking — `script` may still be alive in the first few seconds

## Root cause

The runner template ends with `exec bash`. When `script` finishes, bash takes over the pane. The pane command becomes `bash` and all cursorl detection fails.

## Possible fixes (not yet implemented)

1. Remove `exec bash` from runner — let the pane close cleanly
2. Use `tee` instead of `script` for tty capture
3. Add a `wait` or `sleep` in the runner to keep `script` alive during verification
4. Restructure cursorl to not need pane detection at all (use tty log instead)

## Session log locations

- Interactive: `~/agent-session-logs/cursor/<timestamp>_<session>/session.tty.log`
- Micro-dispatch: `~/agent-session-logs/cursor/<timestamp>_micro-<worktree>/micro-dispatch.log`

## Related

- `dispatch-cursor` skill → Cursor dispatch workflow
- `closeout-feedback-loop` skill → Post-dispatch verification
