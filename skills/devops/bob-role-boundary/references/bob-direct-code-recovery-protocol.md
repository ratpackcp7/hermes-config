# Bob Direct Code Recovery Protocol

**When Bob directly edits project code on master and is stopped.**

This protocol applies when Bob has committed code to a local master branch that should have been dispatched to Cursor/Pi. The commit exists locally but should NOT be pushed directly.

## Step 1: Verify whether the bad commit reached the remote

```bash
cd <project>
git rev-parse HEAD
git rev-parse origin/master
git ls-remote origin refs/heads/master
```

If local HEAD matches `origin/master` → the commit is already on remote. Go to Step 4 (corrective branch).

If local HEAD is ahead of `origin/master` → push did NOT complete. Proceed to Step 2.

## Step 2: Save the work before touching history

```bash
cd <project>
git format-patch -1 HEAD --stdout > /home/chris/swap/<slug>-<short-sha>.patch
git log -1 --format="%H %s%n%an %ae%n%ad%n%b" HEAD > /home/chris/swap/<slug>-<short-sha>.txt
```

## Step 3: Reset master and create clean worktree

```bash
cd <project>
git reset --hard origin/master
git worktree add /home/chris/worktrees/<slug> -b feature/<slug>
cd /home/chris/worktrees/<slug>
git am /home/chris/swap/<slug>-<short-sha>.patch
```

Write SPEC to `/home/chris/swap/specs/<slug>.md` with:
- Objective, Context, What was done, Visual Requirements (if UI), Safety, Acceptance, Files touched, E2E notes

Dispatch Cursor:
```bash
cd /home/chris/worktrees/<slug>
bob-dispatch route --task-class <class> --spec /home/chris/swap/specs/<slug>.md \
  --workspace /home/chris/worktrees/<slug> --task-id <slug>
```

## Step 4: If bad commit IS already on remote (STOP — do not rewrite)

Do NOT force-push or rewrite remote master. Instead:
1. Create a new branch from origin/master
2. Write a corrective SPEC (HANDOFF update, gate fixes, any missing work)
3. Dispatch Cursor to apply the corrective work
4. Open a new PR for the corrective branch

## Step 5: Cursor scope

- Verify the reapplied patch is correct
- Update HANDOFF.md with session entry
- Run `./pre-push-test.sh` (full gate)
- Push branch to origin
- Open PR
- Do NOT deploy, do NOT merge without Chris approval

## Step 6: Final report

Write to `/home/chris/swap/<slug>-FINAL_REPORT.md`:
- Whether bad commit reached remote
- Patch path, reset action taken
- SPEC path, worktree path, branch
- Cursor dispatch details (task ID, tmux session, follow command)
- What Bob did wrong

## Key rules

- Do not push master
- Do not deploy
- Do not merge
- Do not use `--no-verify`
- Do not lose the bad commit (save patch first)
- Do not continue coding — dispatch Cursor for everything
