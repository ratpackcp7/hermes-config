# Bob Implemented Directly — Correction Narrative (2026-06-22)

## What happened
Bob implemented the entire Bob Contract Pack v1 (11 files, 2,274 lines) directly in `/tmp/home-config/` — a safe `gh repo clone`, not protected `/home/chris`. Bob wrote the code, committed it, pushed the branch, and opened PR #20.

## Chris's correction
Mid-session, Chris stopped Bob:
> "STOP direct coding now. Bob role boundary correction: You are orchestrator only. You are not the implementation agent. Do not edit, commit, or push any more code directly."

Then:
> "Do not proceed with hermes-config yet. Checkpoint decision: PR #20 must be treated as not ready until its own golden tests run."

Then:
> "STOP direct coding now. Do not edit, commit, or push hermes-config yourself. Dispatch Cursor for hermes-config only."

## Why it was wrong
Bob's reasoning was: "/tmp/home-config is a safe clone, not /home/chris, so it's OK to code directly." But the role boundary is **absolute**: Bob plans, routes, dispatches, monitors, verifies, reports. Implementation goes to Cursor/Pi **regardless of where the repo lives**. "Safe clone" ≠ "Bob can code."

## The fix pattern
1. **Stop immediately** when Chris says stop
2. **Leave uncommitted changes** uncommitted (unless explicitly approved)
3. **Report current state**: PR URL, branch, files changed, test results, what's blocked
4. **Dispatch Cursor** via `bob-dispatch route --task-class backend-fix --allow-dirty` for implementation fixes
5. **Dispatch Pi** via `bob-dispatch build --agent pi` for pre-merge review
6. **Produce reports** at each checkpoint
7. **Wait for Chris approval** before merge, deploy, or live pull

## What Bob should have done instead
1. Write SPEC only
2. Dispatch Cursor for all implementation (including the 11 files)
3. Monitor Cursor's output
4. Verify closeout report
5. Commit Cursor's changes (if authorized)
6. Push and open PR
7. Dispatch Pi for review
8. Report to Chris

## Key lesson
The role boundary is not about **where** the code lives. It's about **who** writes it. Bob never writes code. Cursor/Pi always writes code. This applies to:
- Safe clones in /tmp/
- Feature branches
- Test files
- Helper scripts
- Even "trivial" one-line fixes

Every time. No exceptions. Not even in /tmp.
