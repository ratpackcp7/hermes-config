---
name: closeout-feedback-loop
description: Verify dispatch acceptance gates, update scratchpad, append lessons, propose skill/spec fixes.
category: devops
status: active
---

# Closeout Feedback Loop

## When to use

After Cursor or Pi reports done — **before** telling Chris the task is complete.

## HANDOFF.md staging (CP7 pre-commit hook)

CP7 projects have a pre-commit hook that **requires HANDOFF.md to be staged** alongside code changes. After every dispatch that modifies code:

```bash
cd <project>
# Update HANDOFF.md to reflect current state
git add <changed-files> HANDOFF.md
git commit -m "<task>: <summary>"
```

If you forget and the hook blocks the commit:
```bash
git add HANDOFF.md
git commit --amend --no-edit
```

**Never commit code changes without HANDOFF.md in the same commit.** The hook will reject it.

## Workflow

### 0. Scratchpad state (mechanical)

As of bob-dispatch v1.1.0, scratchpad is updated **mechanically** when `--task-id` is provided:
- `bob-dispatch preflight|build|review|audit --task-id <slug>` → writes `~/bob-scratchpad.md` automatically
- No need to call `update-scratchpad` manually for dispatch lifecycle events
- If `--task-id` is missing, scratchpad is NOT updated (warning emitted)

### 1. Collect artifacts

```bash
cat ~/logs/bob-dispatch-latest.json
# Closeout report: <workspace>/bob-dispatch-closeout-<task_id>.md
# Cursor: latest log in ~/agent-session-logs/cursor/
# Pi: pi-task status latest (ntfy now sent automatically on completion — fixed 2026-06-17)
# Project: FINAL_REPORT.md if specified
```

### 2. Independent verification (do not trust agent summary)

Per spec acceptance gates:

```bash
cd <project> && git status --short
# run spec failure-tests verbatim
# curl health URLs if specified
```

### 3. Gate decision

| Outcome | Action |
|---------|--------|
| All gates PASS | Update scratchpad → `completed`, move to Last completed |
| Gate FAIL | scratchpad → `failed`, append lesson, do NOT declare done |
| Agent stopped early | lesson + offer escalation to Pi |

### 4. Update scratchpad

`~/bob-scratchpad.md`:
- Clear Active task or set status `completed`/`failed`
- Record verification commands run (not just PASS/FAIL label)

### 5. Append lesson (on failure or correction)

`~/bob-lessons.md`:

```markdown
## YYYY-MM-DD — <task-id>
**failure:** <what went wrong>
**root_cause:** <evidence-backed>
**lesson:** <actionable rule>
**follow-up:** <skill/spec/wiki update needed>
```

Dedupe: grep bob-lessons for similar lesson before appending.

### 6. Promote recurring lessons

If same lesson class appears 2+ times:
- Create stub `~/wiki/runbooks/lessons/<slug>.md`
- Propose skill patch in `~/swap/skill-drafts/`
- Append `~/wiki/log.md`

### 7. Honcho (optional)

For process-discipline lessons, mirror to Honcho:
```python
# [LESSON] prefix per nightly-retrospective pattern
```

### 8. Chris report

```text
CLOSEOUT:
  task_id: <id>
  agent: cursor|pi
  gates: <list with evidence>
  outcome: PASS|FAIL|PARTIAL
  files_touched: <git status summary>
  lesson_written: yes|no
  next: <none|escalate|chris_review>
```

## Skill update obligation

**Every session must produce at least one skill update opportunity review.** Before closing out, scan for:

- Cron jobs that own business logic → should be orchestrator-only (see `bob-cron-rundown` skill)
- Wrapper scripts without hard verification → add nonzero exit on failure
- Cron prompts > 500 chars → extract logic to wrapper
- User corrections to style, tone, format, or workflow → update the relevant skill
- New techniques, workarounds, or tool-usage patterns → capture in the relevant skill
- Skills that were loaded but turned out wrong or incomplete → patch them now
- Overlapping skills → note for curator consolidation

This is not optional. A session that runs with no corrections and produces no new technique is the only case where "Nothing to save" is acceptable. Even small corrections (e.g., "stop chaining extra work after STOP") are worth embedding.

**User-preference embedding:** When the user expresses a style/format/workflow preference, update the SKILL.md body — not just memory. Memory captures state; skills capture how to do the class of task.

**After successful closeout:** Even when everything went right, check for new patterns worth capturing. A dispatch that hit a preflight gate, required `--allow-dirty`, or revealed a `bash -n` vs Python issue is a learning opportunity. Add pitfalls to the relevant skill (`build-dispatch`, `create-task-spec`, etc.) as `## Pitfall:` sections or as new files under `references/`.

## Closeout file format

The closeout report at `~/swap/bob-dispatch-closeouts/bob-dispatch-closeout-<task_id>.md` should contain:
- **Timestamp, agent, model, task class, spec path, workspace, status**
- **Commit SHA** and push confirmation
- **Changed files summary** (from `git show HEAD --stat`)
- **Verification output** (test results, settings checks)
- **Acceptance criteria checklist** (all items marked PASS/FAIL)
- **Remaining risks** (known issues that don't block merge but should be noted)

Update the closeout file after Cursor completes — the initial file written by bob-dispatch only has dispatch metadata. Add the final results.

- Never say "done" before verification commands run in current session
- Never repeat a corrected failure without updating lesson or skill
- Failed gate → revert agent changes if spec requires (`git checkout -- <files>`)
- Run `session-save.sh` after behavior-changing closeout
- **Never weaken a smoke test or verification gate to pass broken behavior.** If the system can't meet the acceptance criteria, fix the system. A test that always passes tells you nothing.

## Pre-push / verification script pitfalls

### `bash -n` vs Python entrypoints
- `bash -n` on a Python file (e.g. `bin/cp7-notify`, `bin/cp7-artifact-server`) produces false syntax errors — the file is valid Python but invalid bash.
- **Fix:** Separate loops: `bash -n` for `scripts/*.sh` only; `python3 -m py_compile` for Python entrypoints (`bin/*` `.py` files, `scripts/*.py`).
- When writing `.pre-push-test.sh` or similar gates, always check which language each file is in before choosing the syntax checker.

### swap/ test dirs and gitignored runtime artifacts
- Test suites under `swap/specs/` are runtime artifacts (gitignored). In a fresh clone they won't exist.
- **Fix:** Use `[ -d "swap/specs/<dir>" ]` guards. When absent, print `--- SKIP: swap/specs/<dir> not present (gitignored runtime dir) ---` — do not silently skip (hides real failures) and do not fail (not an error condition).
- Count SKIP separately from PASS/FAIL. Script should only FAIL if a *present* check fails.

### `--allow-dirty` with sparse home-dir repos
- `bob-dispatch` dirty workspace check fires on hundreds of untracked files in sparse repos (e.g. home-config tracking select files in `/home/chris`).
- **Fix:** Use `--allow-dirty` when the untracked files are pre-existing environment artifacts, not task-generated changes. Verify with `git status --short` that no *staged* or *unstaged tracked* changes exist before overriding.

## PR hardening pattern

When the task is reviewing/hardening an agent-built PR, the acceptance gates are:
1. `.claude/settings.json` has no wildcard `(*)` entries in allow
2. `skipDangerousModePermissionPrompt` is `false`
3. Generated artifacts are gitignored and removed from index
4. PR title/body describe the actual repo (no cross-project claims)
5. Pre-push gate exists and passes
6. HANDOFF.md updated with latest commit + verification
7. `mergeable=MERGEABLE`, `mergeStateStatus=CLEAN`
8. PR is NOT merged (unless explicitly authorized)

See `github-pr-workflow/references/pr-hardening-checklist.md` for the full checklist.

### Reconciliation dry-run pattern

For data-import reconciliation dry-runs (adapter → reconciler → summarize), see `references/reconciliation-dry-run-pattern.md` for the full workflow, verification commands, and common failure modes including `account_unresolved`.

### Independently verify extraction/match counts

When a dispatch report claims an extraction or match count (e.g., "104 events from 20 emails"), verify independently:

```bash
python3 -c "
import json
with open('<output>.json') as f:
    d = json.load(f)
print(f'Events: {len(d[\"events\"])}')
# Spot-check a known sample
sample = [e for e in d['events'] if e.get('source_message_id') == '<known-id>']
print(f'Sample events: {len(sample)}')
for e in sample:
    print(f'  {e[\"merchant_raw\"]:30s} \${e[\"amount\"]:>10.2f} {e[\"direction\"]}')
"
```

Never trust the agent's summary count alone. Always run the verification command yourself.

## Stop-and-stabilize protocol

When implementation is halted mid-work (user says STOP, or verification fails and further progress is blocked):

1. **Preserve evidence** — copy all modified files and logs to `/home/chris/swap/<project>-stop-YYYYMMDD-HHMMSS/`
2. **Check for backups** — git, harness copies, `.bak` files, other repos
3. **Rollback what you can** — restore from verified backups only
4. **Syntax check** — `bash -n` on all modified scripts
5. **Clean up test artifacts** — only kill test-named sessions, never production
6. **Write RUN_REPORT** — STATUS STOP/REVIEW_REQUIRED, files modified, rollback status, syntax results, smoke failures, logs preserved, next step

Do not continue patching until Chris reviews.

## PR readiness checkpoint (binding for PR-dispatched work)

When the task involves pushing a PR and the implementation was dispatched to Cursor/Pi, the PR is NOT ready until golden tests pass AND a review phase completes. This prevents the "implement → push → come back" loop where broken code sits in open PRs.

**Protocol (mechanical):**
1. Mark PR as draft immediately after push
2. Run `python3 -m pytest tests/ -v` in the workspace
3. If failures → dispatch Cursor for fixes via narrow SPEC (do NOT self-patch)
4. Run `./.pre-push-test.sh`
5. Produce self-review report (test results, safety audit, file list)
6. **Dispatch Pi for pre-merge review** (see `build-dispatch` → `references/pr-review-dispatch.md`)
7. Pi produces review report at `/home/chris/swap/reports/<name>-REVIEW.md`
8. Only mark PR ready (remove draft) when BOTH self-review and Pi review pass

**Self-review report must include:**
- Exact pass/fail count
- Verification that tests use only fake repos/binaries (no live tmux, ntfy, services, deploy, DB, or `/home/chris`)
- Safety audit of new helpers (no auto-kill, no sudo, no deploy)
- Files changed with line counts
- Whether `--approve-tmux-kill` only approves/reporting and never kills automatically
- Whether `bob-artifact-url` reuses existing served paths or invented a new mapping
- Whether `.pre-push-test.sh` handles missing pytest gracefully
- Whether any new helper uses unsafe `set -euo pipefail` in phone-paste-facing scripts

**Pi review report must include:**
- All safety checklist items from `build-dispatch` → `references/pr-review-dispatch.md`
- Issue coverage matrix
- Blocker identification
- Merge order recommendation

**Discovered 2026-06-22:** PR #20 (Bob Contract Pack) was pushed as OPEN with 41/46 tests passing. Chris required: "PR #20 must be treated as not ready until its own golden tests run." Bob had to mark draft, dispatch Cursor for the 3 remaining fixes, run both test suites, audit safety, produce self-review report, then dispatch Pi for independent review. Only after Pi's review passed did Chris approve.
## PR self-review report format (required after golden tests)

When Chris requires a self-review before PR is marked ready, produce a report at `/home/chris/swap/reports/<name>-self-review.md` with these sections:

1. **Test results** — exact pass/fail count, test names
2. **Fake-only verification** — confirm no test touches real tmux, ntfy, services, deploy, DB, or `/home/chris`
3. **Safety audit** — verify: no auto-kill, no sudo, no deploy, no live file edits
4. **Artifact URL reuse** — confirm new helpers use existing mappers, not invented mappings
5. **Pre-push dependency** — confirm pre-push script handles missing pytest gracefully (skip, not fail)
6. **set -euo pipefail audit** — confirm phone-paste-facing scripts don't use unsafe shell options
7. **Files changed** — list exact files with line counts
8. **Next command** — exact command for Chris to merge or continue

**Discovered 2026-06-22:** PR #20 self-review required by Chris before marking ready. Report format established during Contract Pack v1 closeout.

## Failure test (meta)

If Bob skips verification and says done → nightly-retrospective should flag as process violation.
