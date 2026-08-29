---
name: dispatch-cursor
description: Launch and monitor Cursor build agent via bob-dispatch — composer-2.5 non-fast only.
category: devops
status: active
---

# Dispatch Cursor

## When to use

- Default for `task_class: build` after spec is on disk
- See `dispatch-routing` for the public-command vs bridge split (`/home/chris/bin/agent-dispatch` -> `/home/chris/cp7-bridge`).
- OCSPEC / OCSPEC-SHORT flows after `create-task-spec` completes
- Bob should NOT call `cursorl` directly — use `bob-dispatch`
- Load `bob-role-boundary` first — Bob dispatches; Cursor implements. Bob must not edit code.

## Prerequisites

- Load `bob-safety-rules`
- Spec path exists and passes `bob-dispatch-validate-spec.py`
- Update `~/bob-scratchpad.md` → status `dispatching`

## Plan-first dispatch (Chris preference)

When Chris wants to review a plan before approving implementation:

1. Write spec with `## Plan` section asking Cursor to output a structured plan first
2. Dispatch with `--followable` 
3. Chris reviews the plan output (via `FOLLOW_COMMAND` or `MONITOR_COMMAND`)
4. Chris approves or modifies the plan
5. Cursor implements only after explicit approval

**Do NOT skip the plan step.** Even if the task seems straightforward, Chris wants to see the planned file changes before code is touched.

## Command

```bash
/home/chris/bin/bob-dispatch route \
  --task-class backend-fix \
  --spec <spec-path> \
  --workspace <project-worktree> \
  --task-id <task-id> \
  --final-report <path/to/FINAL_REPORT.md> \
  --followable
```

**⚠️ Workspace must be a worktree, not `/home/chris`.** As of bob-dispatch v1.6.0, dispatching to `/home/chris` home repo is blocked (`STOP_WIDE_HOME_WORKSPACE`). Create a worktree first:

```bash
git worktree add /home/chris/worktrees/<task-slug> -b feature/<task-slug>
```

Then dispatch to `/home/chris/worktrees/<task-slug>` as workspace.

**⚠️ `--final-report` is required for followable dispatch.** Without it, the router exits with error "missing --final-report for task." Always specify `--final-report <path>`.

**⚠️ Worktree dirty classifier requirement.** When dispatching to a worktree, `bob-dirty-workspace-classify.py` must exist in the worktree's `scripts/` directory. If missing, dispatch fails with "dirty classifier missing." Copy it before dispatch:
```bash
cp /home/chris/scripts/bob-dirty-workspace-classify.py <worktree>/scripts/
```

Router: **bob-dispatch v1.6.0+** with headless followable (`bob-cursor-headless-followable`). Sets `CURSORL_MODEL=composer-2.5`. Never pass `*-fast`. Dirty git workspaces fail closed (`STOP_DIRTY_WORKSPACE`) unless `--allow-dirty` (requires Chris approval — report STOP otherwise).

**Pi dispatch:** Use `--agent pi` flag (not `AGENT=pi` env var):
```bash
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec <spec-path> --workspace <project> --task-id <task-id> \
  --final-report <path> --agent pi
```

**DISPATCHED output** always includes `FOLLOW_COMMAND`, `MONITOR_COMMAND`, `NTFY_STATUS`, `WAIT_COMMAND`. Bob must relay these to Chris on phone.

**ntfy:** default `http://100.101.249.113:8085/chris` via `BOB_NTFY_URL`. Suppress with `--no-notify`. ntfy failure never blocks dispatch.

**ntfy completion requires WAIT_COMMAND + final report:** The "complete" notification fires from `bob-cursor-headless-followable wait` only when `--final-report` is set and the report file exists. Always specify `--final-report` and run `WAIT_COMMAND` after dispatch. Without `--final-report`, ntfy completion ping will not fire.

**ntfy library fix (2026-06-22):** The ntfy library at `/home/chris/scripts/bob-dispatch-ntfy.sh` was missing, causing all ntfy notifications to silently fail. Now restored. If ntfy pings stop firing, check that this file exists and defines `bob_ntfy_completed`, `bob_ntfy_failed`, and `bob_ntfy_blocked`.

## Monitor

1. `~/agent-session-logs/cursor/` — latest run log
2. Final report path if specified (not necessarily in project root)
3. `~/logs/bob-dispatch-latest.json` — preflight record
4. Closeout: `~/swap/bob-dispatch-closeouts/bob-dispatch-closeout-<task_id>.md`

## Escalation to Pi

If Cursor fails or spec requires Pi:

```bash
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec <spec-path> \
  --workspace <project> \
  --task-id <task-id> \
  --final-report <path/to/FINAL_REPORT.md> \
  --agent pi
```

**Use `--agent pi` CLI flag, NOT `AGENT=pi` env var.** The env var is overwritten by `bob-dispatch` internally.

## SPEC validator pitfall — production keywords

`bob-dispatch-validate-spec.py` checks for production keywords (`\bdeploy\b`, `\bkills\b`, `\bsystemctl restart\b`, `\bdocker restart\b`, `\bgateway restart\b`, `\bhermes-gateway\b`) in the spec body after `## Requirements`. If found without `production: permitted`, dispatch fails.

**Where it bites:** The `## Out of Scope` and `## Safety` sections commonly contain phrases like "Deploy/restart" or "No deploy/restart" — these trigger the validator even though they're negative constraints.

**Fix:** Use "Service restarts or production changes" instead of "Deploy/restart". Use "Terminate processes" instead of "Kill". See `create-task-spec` skill's validator pitfall section for the full keyword list and safe replacements.

## Gmail export pattern (file-based scan)

**Never pipe `himalaya` output directly into Python.** The security scanner blocks `himalaya | python3` patterns.

Correct approach:
1. Export to file: `himalaya envelope list -s 200 -a ratpack -o json > /path/to/output.json`
2. Parse separately: `python3 /path/to/parser.py /path/to/output.json`
3. Fetch bodies: `himalaya message export --full -a ratpack -d /path/to/eml-cache <id>`
4. Parse `.eml` with Python's `email` module to extract `body_text`

Empower emails route to `ratpack` account (ratpackcp7@gmail.com), NOT `pack8818@gmail.com`.

## Bob/Cursor Dispatch Boundary

Some tasks require Bob-level tool access (cronjob updates, memory writes, config edits) and should NOT be dispatched to Cursor. Before dispatching, check:

- Does the task require `cronjob` tool? → Bob does it directly
- Does it require writing to `~/.hermes/` config files? → Bob does it directly
- Does it require reading/writing `~/bob-scratchpad.md`? → Bob does it directly
- Is it a shell script edit, file patch, or code change in a worktree? → Dispatch to Cursor

**Rule:** If the only changes needed are file edits within a worktree, dispatch Cursor. If any step requires Bob's internal tools, Bob handles those steps first, then dispatch Cursor for the code work with clear context about what's already done.

**Real-world case (2026-06-26):**
- Cron P0 fixes required: (1) cron schedule update, (2) cron prompt edit, (3) shell script bug fix
- Fixes 1 & 2 used `cronjob` tool → Bob did them directly
- Fix 3 was a bash script edit → dispatched to Cursor
- Result: Faster completion, no wasted Cursor tokens on tasks that need Bob's tools

## Hard rules

- No dispatch without spec for non-trivial work
- No `/home/chris` as workspace (use project path)
- No production restarts unless spec permits
- **If trust required: report `TRUST_REQUIRED` from cursorl output; do not retry blindly**
  - The trust marker path is `~/.cursor/projects/<worktree-name>/.workspace-trusted` (see `references/micro-dispatch-trust-marker.md`)
  - Create it with `mkdir -p` + `touch` before first dispatch to a new worktree
  - `cursorl` exits 0 even when trust is required — check output for `TRUST_REQUIRED` string
- **Micro-dispatch trust + timeout:** First dispatch to a new worktree requires a trust marker. The 90s `TIMEOUT_SEC` default is too short for most tasks — use `--followable` for anything non-trivial. See `references/micro-dispatch-trust-marker.md` and `references/micro-dispatch-timeout.md`.
- **Bob must not self-edit** `cursorl`, `bob-dispatch`, or gateway/runtime code — write a SPEC and ask Chris to dispatch an external agent
- **Use `--followable` for monitorable Cursor dispatch** — headless `cursor-agent --print` in tmux via `bob-cursor-headless-followable`. Old TUI send-keys path superseded. Dirty workspaces fail closed; closeout files stay in `~/swap/bob-dispatch-closeouts/`.
- **Follow the dispatch verification protocol in `build-dispatch` skill.** DISPATCHED = helper verification (session + log/meta + `-p`); COMPLETED = `wait` exit 0 + final report. Pane at bash after headless exit 0 is normal.
- **SAFETY_MODE:** followable uses `--force` and `--sandbox disabled` — must appear in meta/log/closeout.
- **FOLLOW_COMMAND + ntfy:** relay `FOLLOW_COMMAND` immediately on DISPATCHED; ntfy alerts fire on start/complete/fail/blocked/timeout.
**ntfy completion notification requires running `WAIT_COMMAND`:** The "complete" ntfy notification fires from the `bob-cursor-headless-followable wait` path. If you don't run `WAIT_COMMAND`, Chris never gets the "done" ping. Always run `WAIT_COMMAND` after dispatch — either inline or as a background wait. Do not just say "I'll monitor and report when done" without actually running the wait.
- **Never weaken a verification test to pass broken behavior.** If the smoke test or verification gate fails, fix the system via external agent dispatch — don't relax the acceptance criteria. A test that always passes is not a test.
- **`cursorl_agent_at_input` false-positive (fixed 2026-06-16):** The function previously matched "Cursor Agent" banner text, causing false idle detection even when the agent was executing. Fixed to only match actual input prompt patterns (`Plan, search, build`, `→ `). If you see this function in cursorl, verify it does NOT match the banner string.

## Cursorl runner detection (followable mode — superseded)
## Stale session cleanup before re-dispatch

Before dispatching to a workspace that was previously dispatched, check for and kill stale tmux sessions:

```bash
tmux ls 2>/dev/null | grep cursor-<basename>
tmux list-panes -t cursor-<basename> -F '#{pane_current_command}'
# If pane is bash (idle/ended), kill:
tmux kill-session -t cursor-<basename> 2>/dev/null
```

Kill only when pane is `bash` — never kill sessions where pane is `cursor-agent`, `tee`, or `script`.

## Cursor artifact directories

Cursor may create `.playwright-mcp/` or similar artifact directories during dispatch. These are expected, not Bob closeout files. Do not treat them as workspace contamination.

## Project pre-commit hooks

Some projects require `HANDOFF.md` to be staged alongside code changes. After dispatch, update and stage HANDOFF.md before committing:

```bash
git add <cursor-changed-files> HANDOFF.md && git commit -m "..."
```

## Cursorl runner detection (followable mode — CURRENT)

`bob-dispatch --followable` uses `bob-cursor-headless-followable` v1.2.0, not `cursorl --session`.

- tmux runs a runner script that invokes `cursor-agent -p --trust --force --sandbox disabled --output-format stream-json`
- Prompt is spec body from file (no send-keys)
- Follow: `tmux attach -t cursor-<workspace-basename>`
- Log: `~/agent-session-logs/cursor/<stamp>_<session>/headless-followable.log`
- Wait for completion: `bob-cursor-headless-followable wait --session ... --final-report ...` → `COMPLETED:` on success
- **Pane at bash after headless exit 0 is normal** — runner ends with `exec bash`; do not treat as failure
- Dirty workspace: `STOP_DIRTY_WORKSPACE` before tmux (override: `--allow-dirty`)
- Closeout: `~/swap/bob-dispatch-closeouts/`, never workspace root

## Cursorl runner detection (legacy interactive — DO NOT USE for new dispatches)

Superseded by headless followable path above. Kept for reference only.

## Dispatch verification checklist (followable headless)

All must pass before reporting DISPATCHED:

1. `tmux has-session -t <name>` — session exists
2. Helper output contains `DISPATCHED (headless-followable)` and `DISPATCH_MODE: headless-print`
3. Log file exists with `LAUNCH_CMD` containing `-p` or `--print`
4. Session meta has `DISPATCH_MODE=headless-print` and `SAFETY_MODE: force=yes sandbox=disabled`
5. Scratchpad updated with task_id, status, session, report path
6. Workspace was clean (or `--allow-dirty` explicitly used)

For COMPLETED (not DISPATCHED): `wait` reports `COMPLETED:` with exit 0 and final report containing `FINAL_REPORT` marker. Do **not** use pane text as pass/fail — bash after exit 0 is normal.

## Dry-run vs live dispatch gap

`bob-dispatch build --dry-run` and `bob-dispatch preflight` validate the **router logic** (spec validation, model pin, agent selection, command construction) but do NOT exercise the actual agent dispatch:

- `--dry-run` only prints the command. It does not run `cursor-agent -p` or create a tmux session.
- `preflight` only validates the spec and writes JSON. It does not dispatch.
- Neither path exercises `cursorl --micro-dispatch` (headless) or `cursorl --session` (interactive).
- A system can pass all 6 baseline checks (syntax, preflight, fast rejection, OC rejection, dry-run) and still fail at live dispatch.

**When dispatching real work, always run the smoke test first.** Never trust dry-run alone as proof of dispatch health. The smoke test at `/home/chris/scripts/bob-dispatch-smoke.sh` exercises both micro-dispatch and interactive modes against a real Cursor session.

## Pi escalation

When Cursor fails or spec requests Pi, use `dispatch-pie` skill. Quick ref:

```bash
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec <spec-path> \
  --workspace <project-workspace> \
  --task-id <task-id> \
  --final-report <path/to/FINAL_REPORT.md> \
  --agent pi
```

**Do NOT debug `bob-dispatch` arg parsing.** If `--agent pi` fails, STOP and report the exact error. Do not re-read the script, do not try `AGENT=pi` env var, do not try spec hints. The canonical path is `--agent pi` CLI flag. If it doesn't work, it's a tooling bug — file it and stop.

## Checkpoint-review phase (mandatory after implementation)

When Chris says "stop implementation, move to review-only phase," Bob must STOP all coding immediately. This is a hard gate, not optional.

**Protocol:**
1. Stop all direct coding. Do not edit, commit, or push any more code.
2. Leave uncommitted changes uncommitted (unless Chris explicitly approves).
3. Report current PR state: branch, commit, test results, what's fixed, what's blocked.
4. Dispatch review to Pi/Codex via `bob-dispatch build --agent pi` with a narrow review SPEC.
5. Pi produces review report at `/home/chris/swap/reports/<name>-REVIEW.md`.
6. Chris reviews the Pi report and decides: merge, fix blockers, or stop.
7. Only after Chris approval: merge, deploy, or pull into live.

**Chris's exact wording (2026-06-22):**
> "Do not proceed with hermes-config yet. Checkpoint required. Do not edit, commit, or push any more code directly. Do not merge. Do not deploy. Do not pull into live /home/chris. Do not restart gateway/Hermes."

**This means:** After implementation is "done," Bob's job is review and report. No more coding until Chris explicitly says so.

## Reporting

```text
CURSOR_DISPATCH:
  task_id: <id>
  spec: <path>
  workspace: <path>
  preflight: <from bob-dispatch-latest.json>
  monitor: <log path>
  status: dispatched|trust_required|failed
  verification: <which checks passed/failed>
```
