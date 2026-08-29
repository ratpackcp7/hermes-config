---
name: create-task-spec
description: Expand OCSPEC-SHORT, validate, and write dispatch specs before any non-trivial agent launch.
category: devops
status: active
---

# Create Task Spec

## When to use

- Chris sends vague one-liner ("fix the dashboard bug")
- OCSPEC-SHORT with missing fields
- Non-trivial work without on-disk spec
- Before **any** `bob-dispatch` call for non-trivial tasks

## Do not dispatch until

- Spec file exists at approved path
- Validation passes
- Chris approved spec (for high-risk) OR routine OCSPEC-SHORT with all 5 required fields

## Paths

| Input | Output |
|-------|--------|
| OCSPEC `<task-id>` | `/home/chris/oc-specs/<task-id>.md` or `/home/chris/swap/specs/<task-id>.md` |
| OCSPEC-SHORT | `/home/chris/swap/specs/<task-id>.md` (preferred) or `<project>/plans/SPEC-<task-id>.md` |
| User-provided path | Exact path if under allowed roots |

Allowed roots: `swap/specs/`, `oc-specs/`, `projects/*/plans/`, `projects/*/specs/`, `cp7-bridge/specs/`

## Required sections (MUST use these exact headings)

The validator (`bob-dispatch-validate-spec.py`) uses strict regex matching: `^#+\s*{pattern}\b`.
**Heading names below are non-negotiable — use them exactly.**

| Required heading | Validator patterns | Notes |
|------------------|-------------------|-------|
| `## Objective` | `objective`, `goal`, `purpose` | What the spec accomplishes |
| `## Context` | `context`, `background` | Why this spec exists, prerequisites |
| `## Acceptance` | `acceptance`, `pass/fail gates`, `requirements` | Pass/fail criteria |
| `## Safety` | `safety`, `non-goals?`, `forbidden`, `stop conditions?`, `explicitly permitted` | What this spec must NOT do |

## Recommended sections (not validated, expected for non-trivial specs)

| Heading | Purpose |
|---------|---------|
| `## Requirements` | Functional and non-functional requirements |
| `## Failure Tests` | How to verify failure modes are handled |
| `## Reporting` | Closeout report format and delivery |
| `## Stop Conditions` | When to abort mid-execution |
| `## Read-First Files` | Source files to read before implementing |
| `## Files Touched` | Expected file read/write list |

## ⚠️ Validator heading pitfall (strict)

The validator regex `^#+\s*{pat}\b` matches heading text at a word boundary. In practice:

- `## Acceptance` → PASS
- `## Acceptance Criteria` → PASS (the `\b` matches at the space boundary after "Acceptance")
- `## Safety` → PASS
- `## Stop Conditions` → PASS (matches `stop conditions` pattern under Safety)

**However**, relying on multi-word matches is fragile. Future regex changes could tighten matching. **Always use the canonical single-word heading names from the required table above.**

**Hard rule:** Never use variant headings as replacements for the four required headings. If you need sub-headings, nest them under the canonical heading:

```markdown
## Acceptance

### Criteria
- [ ] TC-1: ...
- [ ] TC-2: ...

## Safety

### Stop Conditions
- Any test requires launching an external agent → STOP
```

## ⚠️ Regex dot-matching pitfall (strict)

When writing grep patterns in bash to match keywords in specs, **the `.` metacharacter matches ANY character including spaces**. This causes false positives.

**Discovered 2026-06-22:** In `route_task_class()`, the pattern `visual.requirement` matched "No visual requirements specified" because `.` matched the space between "visual" and "requirement". This caused a spec that should have STOPped to be incorrectly routed to Cursor.

**Fix:** Use `[[:space:]]` (or `[[:space:]]*`) instead of `.` when matching multi-word patterns:

```bash
# WRONG — dot matches any character including space
grep -iE 'visual.requirement' spec.md  # matches "visual requirements"

# CORRECT — explicit space matching
grep -iE 'visual[[:space:]]requirement' spec.md  # only matches "visual requirement"
```

**Rule:** When building grep patterns for spec keyword detection, never use bare `.` as a wildcard. Use `[[:space:]]` for spaces, `\.` for literal dots, and `[^-]` when you need "not followed by hyphen" (e.g., `git merge[^-]` to exclude `git merge-tree`).

## ⚠️ Scope-confirmation pitfall (strict)

When Chris asks for a report, diagnostic, or classification, **do not expand into implementation**. Produce the requested artifact first. If implementation seems like the natural next step, state it as a recommendation and wait for explicit approval before dispatching.

**Discovered 2026-06-22:** Chris asked for a "simple June evidence report." Bob was about to dispatch a large implementation spec (account resolver + dedupe + zero-amount filter) when Chris said "pause implementation expansion" and "do not continue turning this into a larger system." The correct response was to produce the report, not to build infrastructure.

**Rule:** Report/diagnostic/classification tasks end with the report. Implementation is a separate task that requires separate approval.

## ⚠️ Validator production keyword gate (strict)

The validator (`bob-dispatch-validate-spec.py`) scans spec files for production keywords. If found, it requires `production: permitted` or validation fails.

**Production keywords (exact regex):**
- `systemctl restart` — exact phrase
- `docker restart` — exact phrase
- `\bkill\b` — word boundary: matches "kill", "killed", "killing"
- `\bdeploy\b` — word boundary: matches "deploy", "deployment", "deployed", "deploying"
- `gateway restart` — exact phrase
- `hermes-gateway` — exact phrase

**Critical details:**
1. The scan covers the ENTIRE file — including `## Objective`, `## Safety`, `## Non-goals`.
2. No `## Requirements` section means the whole file is scanned.
3. `\bdeploy\b` is very broad — matches "deploy", "deployment", "deployed", etc.

**Fix dispatched 2026-06-22:** Validator now handles safety-denial language. "No deploy/restart", "Do not deploy", "No docker restart", "Do not kill processes", "No systemctl restart" no longer trigger the gate. The fix adds denial-context detection and excludes Safety/Non-goals sections from keyword scanning.

**Safe phrasing (still valid, no longer required):**
```
service restart allowed: no
DB writes allowed: no
canonical inserts: no
backfill: no
```

**`production: permitted` placement:** Put it in the Objective/frontmatter as a standalone line:
```
production-impacting actions allowed: no
live DB writes allowed: no
service restart allowed: no
production data mutation allowed: no
```

## ⚠️ Ntfy notification library (infrastructure)

The ntfy notification functions (`bob_ntfy_completed`, `bob_ntfy_failed`, `bob_ntfy_blocked`) are defined in `/home/chris/scripts/bob-dispatch-ntfy.sh`.

If ntfy pings stop working:
1. Check `bob-dispatch-ntfy.sh` exists and has content
2. Check `BOB_NTFY_URL` env var (default: `http://100.101.249.113:8085/chris`)
3. Test: `curl -s "$BOB_NTFY_URL" -d "test from bob"`

## ⚠️ Cursor micro-dispatch timeout

Headless micro-dispatch (`cursorl --micro-dispatch`) has a 90s timeout. For complex tasks (multi-file edits, test runs), this may not be enough. Use `--followable` for tasks that need more time — it runs in tmux with no timeout and produces structured logs + final report.

## ⚠️ Merge safety / dangling reference guard

When resolving merge conflicts that delete files, check if any deleted file is still referenced by active scripts. Common dangling references:

| File | Referenced by |
|------|--------------|
| `scripts/bob-dirty-workspace-classify.py` | `bin/bob-dispatch` (`DIRTY_CLASSIFY`), `bin/bob-cursor-headless-followable` |
| `scripts/bob-dispatch-ntfy.sh` | `bin/bob-dispatch` (`NTFY_LIB`), `bin/bob-cursor-headless-followable` |
| `scripts/bob-dispatch-write-scratchpad.py` | `bin/bob-dispatch` (`SCRATCHPAD_WRITER`) |

**Rule:** If a merge deletes a file that is referenced by an active script, either:
1. Restore the file (even if untracked), or
2. Update the referencing script to handle the missing file gracefully

Do NOT leave dangling references — they cause silent failures at dispatch time.

**Pre-merge check script:** `scripts/bob-merge-safety.sh` scans for dangling references before merge. Run it before committing merge resolutions.

## ⚠️ Worktree isolation enforcement

`bob-dispatch route` enforces worktree isolation:
- When `--workspace` is set, all file operations must stay within that workspace
- Editing files outside the workspace (e.g., `/home/chris/.*`) is blocked unless `--allow-live-edits` is passed
- The workspace check runs before dispatch — if violated, dispatch fails with a clear message

**For Bob (dispatcher):** Always use `--workspace` pointing to a worktree, never dispatch to `/home/chris` directly.

**For Cursor (implementer):** Stay within the assigned workspace. Do not edit files in `/home/chris` unless the SPEC explicitly allows it.

## ⚠️ Worktree dirty classifier requirement

When dispatching to a worktree, `bob-dirty-workspace-classify.py` must exist in the worktree's `scripts/` directory. The dirty check runs against the workspace path, and if the classifier is missing, dispatch fails with "dirty classifier missing."

**Fix:** Before dispatch, copy the classifier into the worktree:
```bash
cp /home/chris/scripts/bob-dirty-workspace-classify.py <worktree>/scripts/
```

This file is NOT tracked in git (it was deleted on master in PR #20 but restored manually). Always verify it exists in the worktree before dispatching.

## ✅ cmd_route ntfy notifications (fixed 2026-06-22)

`cmd_route()` now calls `load_ntfy` and fires `bob_ntfy_completed`/`bob_ntfy_failed`/`bob_ntfy_blocked` at the appropriate exit points. The ntfy library lives at `scripts/bob-dispatch-ntfy.sh`.

## Plan-first workflow (discovered 2026-06-21)

When Chris says "give me a plan" or "what's the approach", the FIRST output is always the plan — not the implementation. Do not start writing code until the plan is explicitly approved.

**Required pattern:**
1. Write the SPEC as a plan with clear sections (Objective, Context, Approach, Acceptance, Safety)
2. Ask Chris to approve the SPEC
3. After approval, dispatch to Cursor (or implement if directly capable)
4. Do NOT implement before approval even if the plan seems obvious

**Write the SPEC to disk before presenting it.** Never present only a verbal plan.

1. Parse objective, context, files, requirements, acceptance
2. If any missing → ask Chris (no placeholders)
3. If non-trivial → ask for full safety/failure/stop sections
4. Fill safe defaults only for routine tasks
5. Write with `write_file` — never heredoc/tee
6. Run contradiction checks (no restart in impl if safety forbids)

## Non-trivial signals

- 3+ files, multi-service, infrastructure, restart/deploy, "production", "risky"

## After write

1. Run validator: `python3 /home/chris/scripts/bob-dispatch-validate-spec.py <spec-path>`
2. If FAIL → fix headings, re-validate
3. Update `~/bob-scratchpad.md` with spec path, status `spec_ready`
4. Present spec path to Chris (not full body on Telegram unless asked)
5. Proceed to `dispatch-cursor` or `dispatch-pie`

## Reference files

- `references/validator-patterns.md` — exact regex patterns, trigger words, safe replacements
- `references/spec-template.md` — copy-paste template that passes validator first time
- `references/validator-headings.md` — heading name reference
- `references/validator-denial-patterns.md` — denial-context patterns, safety section exclusion, test fixtures (added 2026-06-22)

If `bob-dispatch-validate-spec.py` is missing (file not found error), it can be recreated from the patterns in `references/validator-patterns.md`.

## Rejection format

```text
SPEC_REJECTED:
  task_id: <id>
  reason: <missing_fields|contradiction|unsafe_path>
  action: not_dispatched
```
