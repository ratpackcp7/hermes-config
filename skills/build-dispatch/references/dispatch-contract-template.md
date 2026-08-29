# Dispatch Contract — Complete Output Template

Every successful `bob-dispatch build --followable` dispatch outputs this contract.
Use this as the acceptance checklist for any dispatch.

## Required DISPATCHED Output Fields

| Field | Example | Source |
|-------|---------|--------|
| STATUS | DISPATCHED | `print_dispatched_contract` |
| TASK_ID | my-task-123 | User-provided |
| TMUX_SESSION | cursor-myproject | `cursor-<workspace-basename>` |
| FOLLOW_COMMAND | tmux attach -t cursor-myproject | Auto-generated |
| MONITOR_COMMAND | tail -f /home/chris/agent-session-logs/cursor/.../headless-followable.log | From helper LOG: |
| LOG_PATH | /home/chris/agent-session-logs/cursor/20260616-221048_cursor-workspace/headless-followable.log | From helper LOG: |
| META_PATH | /home/chris/agent-session-logs/cursor/.../session.meta.txt | From helper META: |
| REPORT_PATH | /home/chris/swap/specs/my-task-FINAL_REPORT.md | User-provided --final-report |
| NTFY_STATUS | sent | From helper NTFY_STATUS: |
| WAIT_COMMAND | bash /home/chris/bin/bob-cursor-headless-followable wait --session ... | Auto-generated |
| NEXT_ACTION | attach with FOLLOW_COMMAND or monitor with MONITOR_COMMAND; run WAIT_COMMAND for completion | Fixed text |
| DISPATCH_MODE | headless-print | Fixed text |
| SAFETY_MODE | force=yes sandbox=disabled | `safety_mode_for_followable` |

## Required COMPLETED Output Fields (from `wait`)

| Field | Example | Source |
|-------|---------|--------|
| Status line | COMPLETED: final report present and runner exited 0 | `bchf_cmd_wait` |
| FINAL_REPORT | /home/chris/swap/specs/my-task-FINAL_REPORT.md | From wait output |
| EXIT_CODE | 0 | From exit_code.txt |
| LOG | /home/chris/agent-session-logs/cursor/.../headless-followable.log | From log_dir |
| META | /home/chris/agent-session-logs/cursor/.../session.meta.txt | From log_dir |
| NTFY_STATUS | sent | From ntfy library |
| DIAG | pane command bash (bash after exit 0 is normal in headless mode) | Diagnostic only |

## Acceptance Smoke Report Template

See `/home/chris/swap/specs/bob-dispatch-final-acceptance-smoke-RUN_REPORT.md` for a completed example.
