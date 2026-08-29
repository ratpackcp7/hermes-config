# Pi Dispatch Routing — bob-dispatch

## How Pi routing works

The `bob-dispatch` script resolves the agent in this priority order:

1. **CLI `--agent`** (highest priority)
2. **`AGENT` env var**
3. **Spec hint** (`agent: pi` or `escalation: pi` via `spec_agent_hint`)
4. **Default** (`cursor` for build, `pi` for review/audit)

### `resolve_build_agent()` (for `build` task_class)

- Checks `$AGENT` (set from CLI or env)
- Then checks spec frontmatter via `spec_agent_hint`
- Defaults to `cursor`

### `resolve_review_agent()` (for `review`/`audit` task_class)

- Checks `$AGENT` (set from CLI or env)
- Then checks spec hint
- Defaults to `pi` for review/audit

## Correct Pi dispatch

```bash
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec <spec-path> \
  --workspace <project> \
  --task-id <task-id> \
  --agent pi \
  --final-report <path/to/FINAL_REPORT.md>
```

Alternatives:

```bash
# Env var
AGENT=pi /home/chris/bin/bob-dispatch build --spec ... --workspace ... --task-id ...

# Spec hint (add to spec body/frontmatter)
# agent: pi
/home/chris/bin/bob-dispatch build --spec ... --workspace ... --task-id ...
```

## Pi dispatch behavior

- No tmux session, no followable mode
- Runs: `(cd "$WORKSPACE" && exec $PI_TASK build "$SPEC")`
- Same dirty workspace gate as Cursor (fails closed)
- Same ntfy notifications

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `unknown agent: <name>` | Invalid `--agent` value | Use `cursor` or `pi` |
| `unknown argument: --agent` | Old bob-dispatch without parser fix | Update `/home/chris/bin/bob-dispatch` |
| Agent still cursor despite override | CLI/env/spec hint missing or wrong | Use `--agent pi`, `AGENT=pi`, or `agent: pi` in spec |
| `STOP_DIRTY_WORKSPACE` | Untracked files (e.g. `.playwright-mcp/`) | `rm -rf .playwright-mcp/` before dispatch |

## Fixed 2026-06-17

Parser now implements `--agent cursor|pi`. `AGENT="${AGENT:-}"` preserves env override. CLI `--agent` wins over env and spec hints.
