# Checkpoint Review Dispatch Pattern

After implementation is "done" and Chris says "stop implementation, move to review-only phase," Bob must dispatch an independent review before any merge.

## Dispatch Shape

```bash
PI_THINKING=high /home/chris/bin/bob-dispatch build \
  --spec <review-spec-path> \
  --workspace <workspace> \
  --task-id <review-task-id> \
  --final-report /home/chris/swap/reports/<name>-REVIEW.md \
  --agent pi
```

## Review SPEC Requirements

The review SPEC must include:
1. Objective: "Independent review of PR #X"
2. Context: PR URL, branch, commits, what was implemented
3. Safety: "Review only — do NOT edit code, merge, deploy, restart, sudo, kill tmux"
4. Review requirements: numbered list of specific checks
5. Output path for review report
6. Stop conditions

## Review Report Format

Pi produces a report at `/home/chris/swap/reports/<name>-REVIEW.md` with:
- Overall verdict: PASS / BLOCKED
- Each requirement addressed (PASS / FAIL / PARTIAL)
- Blocker identification with exact file/line references
- Merge order recommendation
- Safety confirmation

## After Pi Review

1. Bob reads Pi report
2. Bob reports to Chris: blockers found, recommended next action
3. If PASS: Chris approves merge
4. If BLOCKED: Bob dispatches Cursor to fix blockers, then re-reviews

## Review-Fix-Review Loop (Expected, Not Exceptional)

For non-trivial PRs, budget for **at least two Pi review passes**. The first review commonly finds 3–6 blockers. After fixing, a second review validates the fixes and catches regressions.

### Full Loop Shape

```
Implement → Self-review (tests + pre-push) → Pi review (round 1) →
  BLOCKED: Cursor fixes blockers → Self-review → Pi review (round 2) →
    PASS: Chris approves merge
```

### Blocker Fix Dispatch

When Pi returns BLOCKED:
1. Write a narrow SPEC listing only the blockers to fix
2. Dispatch Cursor via `bob-dispatch route --task-class backend-fix --allow-dirty`
3. Cursor commits fix as fixup or amend
4. Re-run tests + pre-push
5. Dispatch Pi for re-review with a SPEC scoped to "confirm blocker N is fixed"
6. Pi produces updated report: PASS or BLOCKED

### Multi-PR Dependencies

When PR #2 depends on PR #1 (e.g., skills/config depends on runtime):
- Review PR #1 first
- After PR #1 passes review, review PR #2 (which depends on PR #1)
- Merge order: PR #1 first, then PR #2
- If PR #1 has blockers that change APIs PR #2 references, re-review PR #2 after PR #1 is fixed

## Discovered 2026-06-22

PR #20 (Bob Contract Pack v1) was pushed as OPEN with 41/46 tests passing. Chris required:
> "PR #20 must be treated as not ready until its own golden tests run."

Bob had to:
1. Mark PR as draft
2. Run tests to identify 3 failures
3. Dispatch Cursor for fixes via narrow SPEC
4. Run both test suites (46/46 PASS)
5. Run `.pre-push-test.sh` (PASS)
6. Produce self-review report
7. Dispatch Pi for independent review
8. Pi found 6 blockers
9. Dispatch Cursor for blocker fixes
10. Re-run tests (46/46 PASS)
11. Dispatch Pi for re-review
12. Pi reported BLOCKED (1 remaining gap: missing hermetic test)
13. Dispatch Cursor for final test-only fix
14. Re-run tests (47/47 PASS)
15. Dispatch Pi for final re-review
16. Pi reported PASS

Only after Pi's final re-review passed did Chris approve proceeding to hermes-config PR #1.
