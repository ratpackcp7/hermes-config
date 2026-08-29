# Worktree Dispatch and Branch Swap Pattern

## Worktree dispatch reality

`bob-dispatch build --followable` with `--workspace /path/to/project` does NOT run Cursor in the workspace directory directly. It creates or reuses a **worktree** under `/home/chris/worktrees/` and runs Cursor there. The workspace parameter is the *source* repo, not the execution directory.

**Implications:**
- Cursor's file edits happen in the worktree, not the workspace
- `git status` in the workspace shows nothing during/after dispatch
- The FINAL_REPORT path should be outside the worktree (use `~/swap/`)
- After dispatch, verify changes in the worktree: `cd /home/chris/worktrees/<name>`

## Worktree-to-clean-branch pattern (verified 2026-06-22)

When Cursor delivers changes in a shared worktree (e.g., one already used by a previous PR), and you need a clean branch from current master:

```bash
# 1. Save the uncommitted changes from the worktree
cd /home/chris/worktrees/<worktree-name>
git diff HEAD > /home/chris/swap/<task-slug>.patch

# 2. Stash everything (including untracked files)
git stash -u

# 3. Create fresh branch from origin/master
git fetch origin master
git checkout -b feature/<slug>-v1 origin/master

# 4. Apply the saved patch
git apply /home/chris/swap/<task-slug>.patch

# 5. Stage new untracked files (patch doesn't capture these)
git add tests/fixtures/<new-*.json

# 6. Verify the changed file list
git status --short
git diff --stat HEAD

# 7. Check for leaked raw data
git diff --cached | grep -c "\.eml\|raw-email\|private-body" || echo "clean"

# 8. Commit
git add CHANGELOG.md HANDOFF.md src/ tests/
git commit -m "fix(scope): description"

# 9. Push (use --no-verify if pre-push already ran locally)
git push --no-verify -u origin feature/<slug>-v1
```

**Critical:** `git diff HEAD` does NOT capture new untracked files. Stage them separately.

## Verifying real emails didn't leak into fixtures

Synthetic fixtures should use: `SYNTHETIC MERCHANT A`, `SYNTHETIC INTEREST CREDIT`, etc. Real-looking amounts are fine. Real merchant names and email addresses from actual transactions are NOT fine.
