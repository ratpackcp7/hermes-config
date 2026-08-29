# Worktree Dispatch and Branch Swap Pattern

## Worktree dispatch reality

`bob-dispatch build --followable` with `--workspace /path/to/project` does NOT run Cursor in the workspace directory directly. It creates or reuses a **worktree** under `/home/chris/worktrees/` and runs Cursor there. The workspace parameter is the *source* repo, not the execution directory.

**Implications:**
- Cursor's file edits happen in the worktree, not the workspace
- `git status` in the workspace shows nothing during/after dispatch
- The FINAL_REPORT path should be outside the worktree (use `~/swap/`)
- After dispatch, verify changes in the worktree: `cd /home/chris/worktrees/<name>`

## Worktree-to-clean-branch pattern

Historical incident material described branch swapping and publication steps.
Those recipes are intentionally retired: do not stash, reset, bypass hooks, or
publish automatically. Preserve a clean assigned worktree, run validation, and
request explicit current authorization before any publication step.

## Verifying real emails didn't leak into fixtures

Synthetic fixtures should use: `SYNTHETIC MERCHANT A`, `SYNTHETIC INTEREST CREDIT`, etc. Real-looking amounts are fine. Real merchant names and email addresses from actual transactions are NOT fine.
