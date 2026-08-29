# PR Blocker Review Dispatch Pattern

When Pi/Codex review finds blockers in a PR, Bob must dispatch Cursor to fix them via a narrow SPEC.

## Dispatch Shape

```bash
/home/chris/bin/bob-dispatch build \
  --spec <blocker-fix-spec-path> \
  --workspace <workspace> \
  --task-id <blocker-fix-task-id> \
  --final-report /home/chris/swap/reports/<name>-FINAL_REPORT.md \
  --followable \
  --allow-dirty
```

## Blocker Fix SPEC Requirements

1. Objective: "Fix N Pi review blockers in PR #X"
2. Context: Pi review report path, PR URL, branch
3. Safety: "Do NOT modify bin/ files unless Pi explicitly flagged them" / "Do NOT touch live /home/chris"
4. Numbered list of exact blockers from Pi report
5. Acceptance: tests pass, pre-push passes, scope not broadened
6. Stop conditions: any fix needs live /home/chris → STOP

## After Blocker Fix

1. Re-run tests: `python3 -m pytest tests/ -v`
2. Re-run pre-push: `./.pre-push-test.sh`
3. Commit amended changes
4. Push updated branch
5. Dispatch Pi for re-review (second review pass)
6. Only proceed when Pi reports PASS

## Discovered 2026-06-22

PR #20 (Bob Contract Pack v1) had 6 Pi review blockers after initial implementation:
1. Tests not hermetic
2. Missing pytest guard
3. bob-artifact-url wrong config key + PyYAML
4. --approve-tmux-kill arg parsing broken
5. bob-route-smoke preflight mismatch
6. bob-pr-inspect mutates git state

Bob dispatched Cursor to fix all 6 in one focused pass. After fix: 46/46 tests PASS, pre-push PASS. Pi re-review reported PASS. This established the "dispatch → test → Pi review → blocker fix → re-review" loop as standard.
