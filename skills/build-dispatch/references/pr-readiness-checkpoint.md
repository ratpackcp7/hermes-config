# PR Readiness Checkpoint Protocol

## Purpose
After pushing a PR, it is NOT ready until golden tests pass and review is complete.

## Protocol
1. **Mark PR as draft** — `gh api -X PATCH repos/<org>/<repo>/pulls/<N> --field draft=true`
2. **Run golden tests** — `python3 -m pytest tests/ -v`
3. **If failures** → dispatch Cursor for fixes via narrow SPEC
4. **Run pre-push gate** — `./.pre-push-test.sh`
5. **Only mark ready** when both pass
6. **Produce self-review report** — test results, safety audit, file list

## Safety Checklist
- No live `/home/chris` files touched by tests
- No deploys, restarts, sudo, tmux kills
- Tests use fake repos/binaries only
- `.pre-push-test.sh` guards for missing pytest
- PR stays draft until Chris approval

## Merge Order
1. Runtime/home-config PR first (enforcement)
2. Skills/config/hermes-config PR second (behavior)
3. After both merges: pull into live `/home/chris`
4. Hermes gateway reload if SOUL.md changed — requires Chris approval + safe-restart-gateway.sh

## Discovered 2026-06-22
- Pi review caught 6 blockers that passed tests but had hidden defects
- Tests must be hermetic (no real `/home/chris` binaries)
- `.pre-push-test.sh` must guard for missing pytest or the gate breaks normal workflow
- `bob-artifact-url` must use existing config keys, not invent new ones
- `bob-pr-inspect` must use disposable clone, not worktree in caller workspace
- `bob-route-smoke` must not call `preflight` with route task classes
- Substring matching in tests produces false positives (`kill` in comments, `git merge` matching `git merge-tree`)
