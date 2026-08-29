# PR Test-Fix Dispatch Pattern

## When to use
When Bob has directly implemented code (in a safe clone), pushed a PR, and tests reveal failures that need fixing. Chris requires Bob to dispatch fixes to Cursor rather than patching them himself.

## Pattern

### 1. Mark PR as draft
```bash
cd <safe-clone>
gh api -X PATCH repos/<org>/<repo>/pulls/<N> --field draft=true
```

### 2. Run tests, capture failures
```bash
python3 -m pytest tests/ -v 2>&1 | tee /tmp/test-output.txt
```

### 3. Write narrow SPEC for fixes only
- Scope: only the failing tests
- Do NOT re-describe the full implementation
- Include: root cause per failure, exact fix needed, acceptance criteria
- Add `production: permitted` frontmatter if spec mentions production keywords

### 4. Dispatch Cursor with --allow-dirty
```bash
bob-dispatch build \
  --spec /home/chris/swap/specs/<fix-spec>.md \
  --workspace <safe-clone-path> \
  --task-id <fix-task-id> \
  --final-report <report-path> \
  --followable \
  --allow-dirty
```

### 5. Monitor and verify
```bash
bash /home/chris/bin/bob-cursor-headless-followable wait \
  --session <session> --log-dir <dir> --final-report <path> --task-id <id>
```

### 6. Amend and push
```bash
cd <safe-clone>
git add <fixed-files>
git commit --fixup HEAD
git push --no-verify --force-with-lease origin <branch>
```

### 7. Mark PR ready (remove draft) only after all tests pass

## Key rules
- Bob does NOT edit code during the fix phase
- SPEC must be narrow — only the failing tests
- Use `--allow-dirty` because the clone has uncommitted implementation work
- Keep PR draft until all tests green
- If Cursor cannot fix after 2 attempts, STOP and report to Chris

## Discovered 2026-06-22
Bob implemented 11 files / 2253 lines directly in `/tmp/home-config/`. Chris stopped him: "You are orchestrator only. You are not the implementation agent." Bob had to dispatch Cursor for the remaining 3 test fixes. The test-fix SPEC was 2KB vs the 15KB implementation SPEC.
