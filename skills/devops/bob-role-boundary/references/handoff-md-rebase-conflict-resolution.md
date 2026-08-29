# HANDOFF.md Rebase Conflict Resolution Pattern

## When it happens

When a PR branch has been pushed, then master advances (new commits that also modify HANDOFF.md), GitHub marks the PR as `mergeStateStatus: DIRTY` / `mergeable: CONFLICTING`. The rebase conflict is almost always in HANDOFF.md because both sides prepend new session entries at the top.

## Resolution pattern

```bash
cd <worktree>
git fetch origin
git rebase origin/master
# Conflict in HANDOFF.md is expected
```

The conflict looks like:
```
<<<<<<< HEAD (origin/master)
## <master's new session entries>
=======
## <branch's PR session entry>
>>>>>>> <branch commit>
```

**Resolution:** Keep BOTH. The branch's PR entry goes at the very top (it's the most recent work), followed by master's new entries, then the shared history.

```bash
# After editing HANDOFF.md to resolve:
git add HANDOFF.md
GIT_EDITOR=true git rebase --continue
```

## Verification

```bash
# No conflict markers remain
grep -n "<<<<<<\|======\|>>>>>>" HANDOFF.md  # should return nothing

# Both entries present
head -30 HANDOFF.md  # should show PR entry + master entries

# Push (force-with-lease since we rebased)
git push --force-with-lease origin <branch>
```

## After push

Wait for CI to re-run, then verify:
```bash
gh pr view <N> --json mergeStateStatus,mergeable
# Should show: CLEAN / MERGEABLE
```

## Key insight

The pre-push hook runs the full test gate (~200s). Don't kill the push — wait for it. If the hook reuses exact-tree evidence from a prior pass, it completes in <1s.

**Discovered 2026-06-22:** PR #303 went DIRTY after master advanced with 3 new HANDOFF.md entries. Rebase + conflict resolution + force-push resolved it. All 3 CI checks re-passed.
