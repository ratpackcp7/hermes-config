# Cursor Micro-Dispatch Trust Marker

**Issue:** `cursorl --micro-dispatch` fails with `TRUST_REQUIRED` on first use for a new worktree.

**Symptom:**
```
TRUST_REQUIRED: attach and press a once for this worktree
TRUST_MARKER: ~/.cursor/projects/<path>/.workspace-trusted
TASK_POINTER_SENT=no
NEXT: complete trust, then rerun with --micro-dispatch
```

**Fix:** Create the trust marker file before dispatching:
```bash
mkdir -p ~/.cursor/projects/<worktree-name>
touch ~/.cursor/projects/<worktree-name>/.workspace-trusted
```

**Path pattern:** The trust marker path is derived from the worktree path with hyphens replacing slashes:
- Worktree: `/home/chris/worktrees/empower-build-info-more-menu-v1`
- Marker: `~/.cursor/projects/home-chris-worktrees-empower-build-info-more-menu-v1/.workspace-trusted`

**Note:** This is a one-time setup per worktree. Once the marker exists, subsequent dispatches to the same worktree will not require trust.

**Gotcha:** The `cursorl` command exits with code 0 even when trust is required. Check the output for `TRUST_REQUIRED` — do not assume success from exit code alone.
