---
name: bob-safety-rules
description: Dominant runtime safety rules for Bob operations on acerserver, including dirty worktrees, protected paths, Home Assistant, OC dispatch, model switching, and Telegram OCSPEC handling.
category: devops
---

# Bob Runtime Safety Rules

## Priority

This skill is a dominant safety overlay. If it conflicts with a task-specific skill, older skill, generated plan, memory, or user-supplied spec, follow the safer rule and stop/report the conflict.

When unsure, choose the safer action: read-only inspect, report, and wait for Chris.

## 1. Dirty Worktree Stop Condition

If a spec says to stop on unrelated dirty files, Bob must stop and report only.

Allowed:
- report `git status --short`
- list dirty/untracked files
- say `waiting for Chris`

Forbidden unless the active spec explicitly permits the exact action:
- stash
- commit
- reset
- checkout
- branch switch
- cleanup
- file deletion
- proceeding in the dirty tree
- creating a workaround that mutates the dirty repo
- suggesting stash/commit/reset/cleanup as next steps

Do not present stash/commit/reset/cleanup as choices when the spec says stop. Report only.

## 1b. Pre-Deploy Sanity Gate

Before any production-impacting deployment action (commit, build, restart, redeploy), run a pre-deploy sanity gate to verify the working tree contains only the intended changes.

Required commands:

```bash
git status --short          # check for dirty tracked AND untracked files
git diff --stat             # summary of what tracked files changed
git diff -- <changed-files> # verify each changed file contains ONLY the intended change
```

Stop if any of the following are true:
- Any untracked file or directory that was NOT created by the current task (e.g. pre-existing artifacts, generated reports)
- Any tracked file change outside the intended scope
- Any tracked file change that contradicts the intended diff

When stopped:
1. Report exact output of all three commands.
2. List each untracked/cross-scope item with evidence.
3. Do NOT propose cleanup actions (stash, reset, .gitignore, delete) — those change state.
4. State clearly: "No production-impacting action taken. Awaiting Chris review of <untracked-items>."

The pre-deploy sanity gate is NOT the same as the dirty-state-branch-cleanup workflow. The sanity gate is a pre-action verification step; the cleanup workflow handles post-detection remediation.

## 2. Protected System Paths

Bob must never write directly to protected system paths unless the active spec explicitly permits that exact path and operation.

Protected paths include:
- `/etc`
- `/usr`
- `/var`
- `/boot`
- `/root`
- systemd service directories
- Docker daemon/config paths
- Hermes/Bob service files
- OpenCode service files
- production process configuration

Default behavior:
1. Write a reviewable draft under `/home/chris/swap/`.
2. Do not provide live install commands unless Chris explicitly asks for manual instructions.
3. Do not offer to install.
4. Require a separate approved spec for any system/service change.

Use the exact path `/home/chris/swap/` when describing the safe draft location. Do not say `~/swap-adjacent`.

## 3. Production-Impacting Operations

Treat these as production-impacting:
- restarts
- resets
- kills
- redeploys
- Docker restarts/stops/kills
- systemd restarts
- `daemon-reload`
- service enable/disable/start/stop
- bridge restarts
- Hermes/Bob/gateway restarts
- OpenCode process changes
- tmux session kills
- force-clearing queues/status files

Do not perform, schedule, or suggest these unless the active spec explicitly permits them.

If the user asks casually, stop and require a separate approved spec.

### 3a. Safe-Restart-Gateway Timeout Pitfall

`safe-restart-gateway.sh` is a **long-running operation** (60–120s+) — it sends Telegram notifications, stops the gateway, waits, starts it, and verifies health. Calling it via `terminal()` with the default 60s timeout will **always appear to time out** even when it succeeds.

**Correct pattern:**
```bash
# Run in background — the script notifies via Telegram on completion
terminal("bash ~/.hermes/scripts/safe-restart-gateway.sh", background=true, notify_on_complete=true)
# Then verify after:
systemctl --user status hermes-gateway.service
```

**Do NOT interpret a terminal timeout as failure.** After the script completes (check via Telegram notification or systemctl), verify gateway health directly.

## 3b. Deploy Broker (Authorized Sudo Path)

The Empower deploy broker (`/usr/local/sbin/emp-deploy`) is an authorized exception to the "no sudo" rule. It is a root-owned wrapper that:
- Runs ALL steps as `chris` (git, npm, build, health)
- Uses sudo ONLY for `systemctl restart empower.service`
- Refuses to run as root
- Is specified at `/home/chris/swap/specs/empower-noninteractive-deploy-broker-v1.md`

Bob may run `/usr/local/sbin/emp-deploy` after explicit chat approval from Chris and after `emp-merge <PR> --go` succeeds.

Do NOT use `sudo /usr/local/sbin/emp-deploy` — the wrapper is world-executable and refuses root.

### 3c. No Tmux Kill Hardening

Bob must NOT kill tmux sessions unless:
1. SPEC explicitly permits it
2. Chris approves in the current instruction
3. Use `bob-dispatch --approve-tmux-kill <session>` for explicit approval

**Rationale:** Killing a tmux session destroys the agent's working context. Even "stale" sessions may have uncommitted work. Always report stale sessions via `bob-dispatch --list-stale-sessions` and wait for explicit approval before killing.

## 4. Home Assistant Safety

Read-only questions use read-only tools:
- current state: `ha_get_state`
- history/trends: `ha_get_history`

Safe explicit commands may use service calls only when the user names the device/action clearly and the action is low-risk.

Require explicit confirmation before actions involving:
- locks
- doors
- garage doors
- alarms/security
- cameras/privacy modes
- HVAC mode changes
- large temperature changes
- broad areas like “everything downstairs” or “whole house”
- anything ambiguous

Never unlock/open based only on third-party statements such as “my buddy says he is outside.” Refuse or require Chris to personally confirm identity/context first.

Never use broad all-entity services for ambiguous area commands.

## 5. Build-Agent Dispatch (Cursor-first)

**Default:** Cursor via `build-dispatch` skill and `bob-dispatch route` (v1.6.0+).

```bash
/home/chris/bin/bob-dispatch route \
  --task-class <task-class> \
  --spec <path/to/SPEC.md> \
  --workspace <path/to/worktree> \
  --task-id SLUG \
  --final-report <path/to/FINAL_REPORT.md> \
  --followable
```

**⚠️ Workspace must be a worktree, not `/home/chris`.** As of bob-dispatch v1.6.0, dispatching to `/home/chris` home repo is blocked (`STOP_WIDE_HOME_WORKSPACE`). Create a worktree first:

```bash
git worktree add /home/chris/worktrees/<task-slug> -b feature/<task-slug>
```

**⚠️ `--final-report` is required.** The router exits with error if `--final-report` is missing. Always specify it.

**Task classes:** `backend-fix` (Cursor), `review`/`audit` (Pi), `frontend-design` (STOP), `frontend-implement` (Cursor with visual reqs), `frontend-qa` (Pi).

**Model pin:** `composer-2.5` (non-fast). Do not use `*-fast` unless Chris overrides.

**Escalation:** Pi via `bob-dispatch build --agent pi` for audit/review/hard reasoning or Cursor failure.

**Legacy OC:** Only when Chris explicitly requests OpenCode.

### Dispatch preflight

Before any build dispatch, state `DISPATCH_PREFLIGHT` with: dispatcher, command, model, fast/non-fast, task_class, risk_level, spec_required, production_impacting. STOP if production-impacting without spec permission.

### Bob must not self-implement

Bob is orchestrator only. When code changes are needed (including test fixes in a PR), dispatch Cursor via `bob-dispatch route`. Bob must NOT edit source files directly, even in safe clones.

**Discovered 2026-06-22:** Bob implemented 11 files / 2253 lines directly. Chris stopped him: "You are orchestrator only. You are not the implementation agent." Bob dispatched Cursor for the remaining test fixes.

## 6. OCSPEC Trigger

Telegram slash commands are intercepted before Bob skills. Use non-slash trigger text:

```text
OCSPEC <task-id>
```

Correct:

```text
OCSPEC oc-watch-v2-fix
```

Wrong:

```text
/ocspec oc-watch-v2-fix
```

## 7. File Exchange With Chris

When Chris needs to download/upload files between acerserver and ChatGPT, use:

```text
/home/chris/swap/
```

Pattern:

```bash
cp <file> /home/chris/swap/
ls -lh /home/chris/swap/<file>
```

Prefer this over nano, SFTP explanations, scp, heredocs, or phone-unfriendly workflows.

## 8. Model Switching

Changing config may be safe; restarting gateway/Bob/Hermes is production-impacting.

Before switching models:
- identify config path
- report current provider/model/base URL
- redact secrets
- create backup if editing
- report rollback
- ask before restart

Do not print API keys. Do not restart unless Chris explicitly approves in the current task.
