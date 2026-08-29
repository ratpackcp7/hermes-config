# Dangling Reference Guard Pattern

**Discovered:** 2026-06-22 during PR #21 merge resolution

## Problem

When a file is deleted (e.g., `scripts/bob-dirty-workspace-classify.py` in PR #20) but still referenced by active scripts (e.g., `bin/bob-dispatch` line 18: `DIRTY_CLASSIFY="/home/chris/scripts/bob-dirty-workspace-classify.py"`), the reference becomes dangling. The script fails at runtime with "file not found."

## Detection

Before committing a merge that deletes files:
1. `git diff --name-status` — identify deleted files
2. For each deleted file, grep active scripts for references:
   ```bash
   grep -rn "deleted_file_name" bin/ scripts/ --include="*.py" --include="*.sh"
   ```
3. If references found → either restore the file or update the referencing script

## Resolution Options

1. **Restore the file** — if the referencing script still needs it
2. **Update the reference** — if the script can work without it (e.g., graceful fallback)
3. **Remove the reference** — if the feature is intentionally deprecated

## Common Dangling References in This Repo

| File | Referenced By | Variable |
|------|--------------|----------|
| `scripts/bob-dirty-workspace-classify.py` | `bin/bob-dispatch`, `bin/bob-cursor-headless-followable` | `DIRTY_CLASSIFY` |
| `scripts/bob-dispatch-validate-spec.py` | `bin/bob-dispatch` | `VALIDATOR` |
| `scripts/bob-dispatch-ntfy.sh` | `bin/bob-dispatch`, `bin/bob-cursor-headless-followable` | `NTFY_LIB` |
| `scripts/bob-dispatch-write-scratchpad.py` | `bin/bob-dispatch` | `SCRATCHPAD_WRITER` |

## Prevention

Add a pre-merge check script (`scripts/bob-merge-safety.sh`) that:
1. Lists files deleted by the merge
2. Cross-references against known script variable assignments
3. Reports dangling references before commit
