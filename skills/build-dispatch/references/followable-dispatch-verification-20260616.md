# Followable Dispatch — Headless Hardened (2026-06-16)

## What was built

External agent implemented `bob-cursor-headless-followable` v1.0.0 (later hardened to v1.2.0) and updated `bob-dispatch` v1.3.0 → v1.5.0.

## Architecture

```
bob-dispatch build --followable
  → bob-cursor-headless-followable dispatch
    → creates tmux session with runner script
      → runner invokes: cursor-agent -p --trust --force --sandbox disabled --workspace <ws> --model <model> --output-format stream-json -- "<prompt>"
```

**No TUI send-keys. No pane scraping. No idle-prompt detection.**

## Key design decisions

1. **Prompt is inline spec body** — passed as file content to `cursor-agent -p`, not typed into TUI
2. **Pane at bash after exit 0 is normal** — runner script ends with `exec bash`; success = exit_code.txt + final report
3. **Dirty workspace gate** — `git status --porcelain` before dispatch; `STOP_DIRTY_WORKSPACE` if unclean
4. **Output containment** — closeout files go to `~/swap/bob-dispatch-closeouts/`, never workspace root
5. **SAFETY_MODE reporting** — `--force` and `--sandbox disabled` always logged in meta/log/closeout
6. **ntfy notifications** — push on start/complete/fail/blocked/timeout; suppress with `--no-notify`

## Versions

| Component | Version | Date |
|-----------|---------|------|
| bob-dispatch | 1.5.0 | 2026-06-16 |
| bob-cursor-headless-followable | 1.2.0 | 2026-06-16 |
| cursorl | 1.4.1 | 2026-06-16 (unchanged by this work) |

## Verification

- Baseline: bash -n, preflight, fast rejection, dry-run — all pass
- Dirty workspace test: STOP_DIRTY_WORKSPACE, no tmux created
- Clean workspace test: DISPATCHED → COMPLETED, final report, exit 0
- Real bob-dispatch smoke: PASS (disposable workspace, end-to-end)

## Acceptance smoke report

`/home/chris/swap/specs/bob-dispatch-final-acceptance-smoke-RUN_REPORT.md`
