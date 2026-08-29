# Dispatch Verification Protocol

## Followable (headless tmux) dispatch — CURRENT

`bob-dispatch build --followable` routes to `bob-cursor-headless-followable`.

### DISPATCHED verification (ALL required)

1. `tmux has-session -t <session>` returns 0
2. Helper output contains `DISPATCHED (headless-followable)` and `DISPATCH_MODE: headless-print`
3. Log file exists with `LAUNCH_CMD` containing `-p` or `--print`
4. Session meta has `DISPATCH_MODE=headless-print` and `SAFETY_MODE: force=yes sandbox=<mode>`
5. Scratchpad updated with task_id, status=dispatched, session name, report path
6. Workspace was clean (or `--allow-dirty` explicitly used)

DISPATCHED output contract (from `print_dispatched_contract`):
```
STATUS: DISPATCHED
TASK_ID: <id>
TMUX_SESSION: cursor-<basename>
FOLLOW_COMMAND: tmux attach -t cursor-<basename>
MONITOR_COMMAND: tail -f <log_path>
LOG_PATH: <path>
META_PATH: <path>
REPORT_PATH: <path>
NTFY_STATUS: sent|suppressed|WARN_NTFY_FAILED
WAIT_COMMAND: <wait command>
NEXT_ACTION: attach or monitor; run WAIT_COMMAND for completion
DISPATCH_MODE: headless-print
SAFETY_MODE: force=yes sandbox=disabled
```

### COMPLETED verification (via `wait` subcommand)

Run: `bob-cursor-headless-followable wait --session <s> --log-dir <dir> --final-report <path> --task-id <id>`

COMPLETED requires:
- `exit_code.txt` contains `0`
- Final report file exists and contains `FINAL_REPORT` marker
- Wait output contains `COMPLETED: final report present and runner exited 0`

**Pane at bash after exit 0 is NORMAL** — not a failure signal. Do not use pane text as pass/fail evidence.

### Failure modes

| Condition | Output | Meaning |
|-----------|--------|---------|
| Dirty workspace | `STOP_DIRTY_WORKSPACE` + file list | Blocked before tmux |
| Missing spec/workspace | `STOP: SPEC not found` / `STOP: workspace not found` | Blocked before tmux |
| Fast model | `STOP: fast model rejected` | Blocked before tmux |
| Stale session | `STOP: tmux session already exists` | Blocked (use `--replace-stale-session`) |
| Runner exit nonzero | `STOP: runner exited with code <n>` | FAILED |
| Timeout | `STOP: timeout after <n>s` | TIMEOUT |
| Final report missing | `STOP: no final report at <path>` | FAILED |

All failure/blocked/timeout conditions trigger ntfy notifications (if not suppressed).

## Headless (micro-dispatch) — legacy, not recommended for new work

`bob-dispatch build` without `--followable` uses `cursorl --micro-dispatch`.

- Do NOT provide a tmux follow command
- Verify by checking log file for `FINAL_REPORT_FOUND=yes` or `PASS:`
- Never claim a tmux session exists for micro-dispatch
- Known issue: `TASK_POINTER_SENT=yes` prints before `cursor-agent -p` executes — false positive risk

## Dirty workspace gate

Both `bob-dispatch` and `bob-cursor-headless-followable` check `git status --porcelain` before dispatch.
- Dirty → `STOP_DIRTY_WORKSPACE` + file list + exit nonzero
- Clean → proceed
- Non-git workspace → skip check
- Override with `--allow-dirty` (both router and helper)

## Output containment

Closeout reports go to `~/swap/bob-dispatch-closeouts/bob-dispatch-closeout-<task_id>.md`.
Never write closeout files into project workspace root.

## ntfy notifications

Default URL: `http://100.101.249.113:8085/chris` (env `BOB_NTFY_URL`).
Suppress with `--no-notify` or `BOB_NO_NOTIFY=1`.
ntfy failure is non-fatal (`WARN_NTFY_FAILED`).

| Event | Title | Tags | Priority |
|-------|-------|------|----------|
| Started | Bob dispatch started: <id> | robot,rocket | default |
| Completed | Bob dispatch complete: <id> | robot,white_check_mark | default |
| Failed | Bob dispatch failed: <id> | robot,warning | high |
| Blocked | Bob dispatch blocked: <id> | robot,no_entry | high |
| Timeout | Bob dispatch timed out: <id> | robot,hourglass | high |
