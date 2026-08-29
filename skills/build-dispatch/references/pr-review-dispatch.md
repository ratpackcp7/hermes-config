# PR Review Dispatch Pattern

## When to use
When Chris requires an independent review of open PRs before merge. Pi is the default reviewer for audit/review tasks.

## Dispatch command

```bash
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec /home/chris/swap/specs/<review-spec>.md \
  --workspace <safe-clone-path> \
  --task-id <review-task-id> \
  --final-report /home/chris/swap/reports/<name>-REVIEW.md \
  --agent pi
```

## Review spec requirements

The review SPEC must include:
1. **PR URLs** — both the runtime PR and any coordinated config PR
2. **Review checklist** — specific items to verify (safety, test reality, scope)
3. **Hard constraints** — no merge, no deploy, no live edits, no code changes
4. **Output path** — where to write the review report
5. **Stop conditions** — when to STOP and report

## Review output format

```markdown
# <PR Name> — Review Report

**Reviewer:** Pi (gpt-5.5)
**Date:** YYYY-MM-DD
**PRs:** <repo>#<N>, <repo>#<M>

## Test Reality
- [ ] Tests use only fake repos/binaries
- [ ] No test touches real tmux, ntfy, services, deploy, DB, or /home/chris

## Safety Audit
- [ ] --approve-tmux-kill only in approve function
- [ ] No sudo deploy path
- [ ] Artifact URL reuses existing mapping
- [ ] Pre-push gate handles missing pytest

## Scope
- [ ] Only intended files changed
- [ ] Dependency on coordinated PR declared

## Issue Coverage
| Issue | Requirement | Location |
|-------|-------------|----------|

## Blockers
- <list blockers or "none">

## Merge Order
1. <merge first PR>
2. <merge second PR>

## Next Command
<exact command for Chris>
```

## Key rules
- Pi runs in-process (no tmux, no followable)
- Review spec must have `production: permitted` frontmatter if it mentions production keywords
- Use `--agent pi` CLI flag, NOT `AGENT=pi` env var
- Review report goes to `/home/chris/swap/reports/`
- Pi does NOT edit any code — review only

## Discovered 2026-06-22

Bob Contract Pack v1 required Pi review of home-config #20 before Chris would approve merge. Review spec was 3KB. Pi produced a structured report with 10 checklist items, identified 0 blockers, recommended merge order (home-config first, then hermes-config).

### Blocker fix loop (discovered 2026-06-22)

When Pi review finds blockers, the fix loop is:
1. Bob reads Pi report, identifies blockers
2. Bob writes narrow fix SPEC pointing to Pi report
3. Bob dispatches Cursor via `bob-dispatch build --followable --allow-dirty`
4. Cursor fixes blockers, runs tests, pushes
5. Bob dispatches Pi for re-review
6. Only proceed when Pi reports PASS

**Do NOT self-patch blockers.** Even if the fix seems trivial, dispatch Cursor.

**Real example:** PR #20 had 6 Pi blockers (hermetic tests, pytest guard, artifact URL config, tmux arg parsing, route-smoke mismatch, pr-inspect git mutation). Bob dispatched Cursor to fix all 6 in one focused pass. After fix: 46/46 tests PASS. Pi re-review reported PASS. This established the "dispatch → test → Pi review → blocker fix → re-review" loop as standard for non-trivial PRs.
