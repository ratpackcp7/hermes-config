# Cursor Micro-Dispatch Timeout

**Issue:** Headless micro-dispatch (`cursorl --micro-dispatch`) has a 90s timeout. For complex tasks (multi-file edits, test runs, skill doc updates), this is not enough.

**Symptom:** `MICRO_DISPATCH_RC=124` in the dispatch log. The task was sent to Cursor but it didn't complete within the window.

**Fix:** Use `--followable` for tasks that need more time. Followable mode runs in tmux with no timeout and produces structured logs + final report.

**When to use followable vs micro-dispatch:**
- **Micro-dispatch:** Quick single-file edits, simple fixes, tasks that should complete in <90s
- **Followable:** Multi-file edits, test runs, skill doc updates, any task where you need to monitor progress or where the agent needs more than 90s

**Command:**
```bash
bob-dispatch route \
  --task-class backend-fix \
  --spec <spec-path> \
  --workspace <worktree> \
  --task-id <task-id> \
  --final-report <path> \
  --followable
```

**Note:** `--final-report` is required for followable dispatch. Without it, the router exits with error.
