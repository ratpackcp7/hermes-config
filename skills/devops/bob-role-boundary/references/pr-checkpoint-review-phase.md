# PR Checkpoint-Review Phase

## When to use
When Chris says "stop implementation, move to review-only phase" or after a blocker-fix pass before any merge. Bob stops all coding and dispatches an independent review (Pi/Codex) to produce a checkpoint report.

## Trigger signals from Chris
- "Stop implementation. Move to review-only phase."
- "Do not proceed to hermes-config yet."
- "Checkpoint required."
- "Do not merge, deploy, restart, sudo, kill tmux, or touch live /home/chris."

## Pattern

### 1. Stop all direct coding
- No more edits, commits, or pushes by Bob
- Leave uncommitted changes uncommitted (unless Chris explicitly approves)
- State current state clearly: what's done, what's uncommitted, what's blocked

### 2. Dispatch Pi for independent review
```bash
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec /home/chris/swap/specs/<review-spec>.md \
  --workspace <safe-clone-path> \
  --task-id <review-task-id> \
  --final-report <review-report-path> \
  --agent pi \
  --followable
```

### 3. Review SPEC must cover
- Test reality (fake repos/binaries only, no live paths)
- Safety audit (tmux, deploy, sudo, services)
- Config/helper correctness (correct keys, no new dependencies)
- Scope compliance (only intended files changed)
- Issue coverage matrix
- Blocker identification
- Merge order recommendation
- Reload/restart requirements

### 4. Pi review report must include
- Overall verdict (STOP / GO / CONDITIONAL)
- Per-requirement pass/fail with evidence
- Blocker list with exact file:line references
- Merge order recommendation
- Safety confirmation (no live systems touched)

### 5. Bob's checkpoint report
After Pi finishes, Bob produces a checkpoint report at `/home/chris/swap/reports/<project>-CHECKPOINT.md`:
- PR URLs and branch names
- Test results (pass/fail/skip counts)
- Pi review verdict and blockers
- What Bob did vs what was dispatched to agents
- Whether live systems were touched (must be: no)
- Exact next command for Chris

### 6. STOP for Chris approval
Bob does NOT:
- Merge
- Deploy
- Pull into live /home/chris
- Restart gateway/Hermes
- Proceed to next PR
- Edit either PR

Bob waits for Chris to review the checkpoint report and give next instructions.

## Key rules
- Pi review is independent — Bob does not guide or influence the review
- Review SPEC must include explicit stop conditions (live touch, deploy, merge, etc.)
- If Pi finds blockers, Bob dispatches another Cursor fix pass (not self-codes)
- If Pi says GO, Bob reports to Chris and waits for merge approval
- The checkpoint phase is a hard gate — not optional

## Discovered 2026-06-22
Bob implemented Contract Pack v1 (11 files, 2253 lines) directly, then dispatched Cursor for blocker fixes, then dispatched Pi for independent review. Chris explicitly stopped Bob from coding: "STOP direct coding now. Do not edit, commit, or push hermes-config yourself." The checkpoint phase produced 6 blockers that Cursor then fixed in a second pass. Only after Pi review says GO should PRs be merged.
