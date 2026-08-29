# PR Review and Harden — Dispatch Pattern

## When to use

- Chris asks to "review and harden" a GitHub PR
- PR has dangerous permissions, generated artifacts in repo, or missing verification gates
- Goal is to fix issues without merging (review/fix only)

## Workflow

1. **Read the PR**: `gh pr view <number>` and `gh pr diff <number> --name-only`
2. **Identify issues**: Dangerous permissions, wrong artifacts, missing gates, incorrect PR body
3. **Write a spec**: Use `create-task-spec` skill format with `## Objective`, `## Context`, `## Safety`, `## Acceptance`
   - Include specific file changes needed
   - Include verification steps
   - Safety section must say "Do NOT merge" and "Do NOT push to master/main"
4. **Dispatch to Cursor**: `bob-dispatch build --task-id <id> --spec <path> --workspace <repo> --followable --allow-dirty`
5. **Monitor**: `tail -f <log_path>` or wait for ntfy notification
6. **Verify**: Check commit, run tests, verify PR state is OPEN and not merged
7. **Closeout**: Update scratchpad, write closeout report, append to changelog

## Key constraints

- **Do NOT merge** the PR — only fix and push to the feature branch
- **Do NOT push to master/main** — only push to the feature branch
- **Do NOT use --no-verify** — let pre-commit hooks run
- **Do NOT restart services** — this is a code-only change
- **--allow-dirty** is usually needed because the workspace git root has many untracked files

## Common fixes

### Narrow `.claude/settings.json` permissions
Remove from allow list:
- `Bash(*)`, `Read(*)`, `Edit(*)`, `Write(*)`, `MultiEdit(*)`, `Glob(*)`, `Grep(*)`, `LS(*)`
- Set `skipDangerousModePermissionPrompt: false`
- Keep deny list, `ask: []`, `disableBypassPermissionsMode: "disable"` as-is

### Remove generated artifacts from repo
- Add artifact directories to `.gitignore` (e.g., `swap/`, `.playwright-mcp/`)
- `git rm -r --cached <dir>` to remove from index (files stay on disk)
- Commit the `.gitignore` and removal

### Create pre-push gate
Create `.pre-push-test.sh` that runs:
- Contract tests (pytest)
- Bash syntax checks (`bash -n`) — skip Python files in `bin/`
- Python syntax checks (`python3 -m py_compile`) for `.py` scripts
- Use `[ -d ... ]` guards for test dirs that may not exist in fresh clones

### Fix PR body
Use `gh pr edit <number> --body "..."` to replace with accurate summary:
- Remove claims about unrelated services/ports
- List only verification that exists in this repo
- Keep it concise

### Fix PR title
Use `gh pr edit <number> --title "..."` if the title references the wrong project.
Example: "Dashboard: ..." → "Home config: ..."

## Verification checklist

After Cursor completes:
- [ ] `.claude/settings.json`: No wildcard `(*)` entries in allow list
- [ ] `.claude/settings.json`: No generic `Bash(git push -u origin *)` or `Bash(git push origin *)` — only explicit branch patterns (feature/*, fix/*, bugfix/*, docs/*, chore/*, spec/*)
- [ ] `rg 'git push.*origin \*|HEAD:master|HEAD:main' .claude/settings.json` → no matches
- [ ] `.claude/settings.json`: `skipDangerousModePermissionPrompt` is `false`
- [ ] `.gitignore` has artifact directories
- [ ] Artifact dirs removed from git index
- [ ] `.pre-push-test.sh` exists and is executable
- [ ] `.pre-push-test.sh`: `bash -n` only on `scripts/*.sh`, `python3 -m py_compile` on Python entrypoints (`bin/cp7-notify`, `bin/cp7-artifact-server`, key `scripts/*.py`)
- [ ] `.pre-push-test.sh`: swap/ test dirs print SKIP when missing (gitignored), do not imply pass
- [ ] `.pre-push-test.sh` exits PASS with all present checks passing
- [ ] Pre-push tests pass (or skip gracefully)
- [ ] PR body updated (no unrelated claims)
- [ ] PR title updated if it referenced wrong project
- [ ] PR state: OPEN, not merged
- [ ] `gh pr view <N> --json mergeable,mergeStateStatus` → MERGEABLE / CLEAN
- [ ] Branch pushed to origin

## Example spec path
`/home/chris/swap/specs/pr-<number>-harden.md`

## Discovered 2026-06-17
PR #1 harden in ratpackcp7/home-config — full pattern executed successfully.
Three passes needed: (1) narrow permissions + gitignore swap/, (2) fix pre-push gate, (3) remove generic push wildcards.
