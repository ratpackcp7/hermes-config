# Muse dispatch adapter (agent-dispatch-muse.sh)

Muse is a synchronous build adapter on this stack, distinct from Cursor (async,
`cursor-*` sessions) and Pi/Codex (escalation). Route to Muse with the public
facade exactly like other harnesses:

```bash
/home/chris/bin/agent-dispatch run \
  --to muse --mode build \
  --spec /home/chris/swap/specs/<task>/SPEC.md \
  --workspace /home/chris/worktrees/<slug> \
  --execute --task-id <slug>
```

- Default model: `muse-spark-1.2-contributor` (from `~/.config/cp7/agent-dispatch-defaults.json`).
- `resolve ... --json` (no writes, no launch) reports harness, model, plan_digest,
  bwrap isolation path, and `launch_allowed`. Run it before `--execute`.
- bwrap is REQUIRED (`execution_preflight.isolation.resolved=/usr/bin/bwrap`).
- Output/evidence: `agent-dispatch status <id>` / `result <id>`. The adapter writes
  a JSONL events log, a capture log, a `dispatch.log`, and a `meta.json` under
  `/home/chris/agent-runs/<task-id>/`; the FINAL_REPORT is anchored by a
  `FINAL_REPORT:` marker line in Muse's output deltas.
- Accepts `build | review | audit`; review/audit mount the workspace read-only
  (`--disable-write`), build binds it writable.

## Pitfall: injected dirty-classifier trips ACCEPTANCE_GATE / WORKTREE_DIRTY_AFTER_BUILD
Before dispatching to a worktree you copy `bob-dirty-workspace-classify.py` into
`<worktree>/scripts/` (the dispatch router requires it). That file shows up as an
UNTRACKED `scripts/` in the worktree once the build finishes, so the closeout
acceptance gate reports:

```
ACCEPTANCE_GATE_FAILED (exit 6): WORKTREE_DIRTY_AFTER_BUILD:
M HANDOFF.md M <target>.sh ?? scripts/bob-dirty-workspace-classify.py
```

This is a FALSE failure — the build itself succeeded; only the injected classifier
is "dirty". Do not treat it as a build failure. Distinguish a real failure from a
gate artifact:
- `git status --porcelain` differs from the intended state ONLY via the untracked
  `scripts/` classifier (possibly plus the intended modified files + HANDOFF.md)
  → build PASSED, gate tripped by the injected file.
- Read the FINAL_REPORT at `~/agent-runs/<task-id>/FINAL_REPORT.md` and diff the
  modified source to confirm the change is real before re-dispatching or merging.

Avoid the noise when you own the dispatch: pass `--allow-dirty` only if the
pre-existing dirt is environment artifacts (see `build-dispatch`), or clean/stash
the classifier before closeout. Core lesson: verify the build's real output, not
the gate string.
