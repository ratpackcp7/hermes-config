# Pi Dispatch Routing Details

## Working invocation (verified 2026-06-17)

```bash
cd <workspace> && PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec <spec-path> \
  --workspace <workspace> \
  --task-id <task-id> \
  --final-report <path/to/FINAL_REPORT.md> \
  --agent pi
```

## What happens

1. `bob-dispatch` parses `--agent pi` → sets `AGENT="pi"`
2. `resolve_build_agent` returns `"pi"`
3. `cmd_build` enters the `if [ "$agent" = "pi" ]` branch
4. Writes preflight JSON with `"agent": "pi"`, `"model": "gpt-5.5"`
5. Launches: `(cd "$WORKSPACE" && exec $PI_TASK build "$SPEC")`
6. `pi-task build` creates tmux session `pi-dashboard-<task-slug>`
7. Pi/Codex implements the SPEC, writes FINAL_REPORT

## Env vars

| Var | Default | Effect |
|-----|---------|--------|
| `PI_THINKING` | `medium` | `low|medium|high|xhigh` — reasoning effort |
| `PI_MODEL` | `gpt-5.5` | Model override |
| `PI_PROVIDER` | `openai-codex` | Provider for pi-task |

## Why `AGENT=pi` env var does NOT work

The `bob-dispatch` script initializes `AGENT=""` at line 475, overwriting any pre-existing `$AGENT` environment variable. The `--agent pi` CLI flag is the only reliable mechanism.

## Monitor

```bash
# Follow Pi session in tmux
tmux attach -t pi-dashboard-<task-slug>

# Or watch logs
pi-task follow pi-dashboard-<task-slug>

# Check status
pi-task status pi-dashboard-<task-slug>
```

## Log paths

- Session log: `~/agent-session-logs/pi/<session-name>.log`
- Preflight JSON: `~/logs/bob-dispatch-latest.json`
- Closeout: `~/swap/bob-dispatch-closeouts/bob-dispatch-closeout-<task-id>.md`
