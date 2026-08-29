# Bob Improvement Batch v1 — Reference

**Date:** 2026-06-22
**PR:** https://github.com/ratpackcp7/home-config/pull/22 (MERGED)

## New Patterns (post-batch)

### Readable Follow Monitor

`bob-cursor-headless-followable` now has a `monitor` subcommand:
```bash
bob-cursor-headless-followable monitor --session <name>
```
Shows: phase, last assistant text, tool call summary, report path, status, failure summary.
Raw logs still available at `~/agent-session-logs/cursor/<stamp>_<session>/headless-followable.log`.

### Dirty Cleanup Backup

Before any revert/delete/move/stash on dirty files:
```bash
_backup_dirty_before_destroy <file1> [file2 ...]
```
Creates timestamped patch backup at `~/swap/backups/dirty-backup-YYYYMMDD-HHMMSS.patch`.
Reports backup path. Never silently destroys dirty files.

### Worktree Isolation

`bob-dispatch route` enforces workspace boundary:
- Paths outside `--workspace` are blocked
- `--allow-live-edits` flag for explicit override
- Fail closed with clear message

### Ntfy Notifications

`cmd_route()` now fires ntfy notifications:
- `bob_ntfy_completed` on success
- `bob_ntfy_failed` on failure
- `bob_ntfy_blocked` on dirty workspace block

Library: `scripts/bob-dispatch-ntfy.sh`
Topic: `http://100.101.249.113:8085/chris` (or `BOB_NTFY_URL`)

### Post-Task Finish Flow

After task completion, `print_finish_summary` outputs:
```
STATUS: [PASS|FAIL|BLOCKED]
TASK_ID: <id>
FILES_CHANGED: <count> (<list>)
TESTS: <N> passed, <N> failed
COMMIT: <hash>
PR: <url>
DIRTY: <clean|dirty>
RESTART: <none|staged>
NEXT_ACTION: <one-line>
```

### Merge Safety / Dangling Reference Guard

`scripts/bob-merge-safety.sh` scans for dangling references before merge.
Checks: `DIRTY_CLASSIFY`, `SCRATCHPAD_WRITER`, `NTFY_LIB`, and other common script references.

### Smoke Check

`bin/bob-smoke` runs 7 checks:
1. `bob-dispatch --version`
2. `bob-dispatch route --dry-run` with test spec
3. Validator passes on test spec
4. Validator fails on production keyword (no permit)
5. Validator passes on denial language
6. Ntfy library loads
7. Worktree isolation check

### No Tmux Kill Hardening

Bob must not kill tmux sessions unless:
- SPEC explicitly permits
- Chris approves
- Use `bob-dispatch --approve-tmux-kill <session>`

### SPEC Generator/Repair

`bob-spec-new --repair` fixes existing SPECs (add missing sections, fix headings).
`bob-spec-new --validate` checks SPEC without dispatching.
