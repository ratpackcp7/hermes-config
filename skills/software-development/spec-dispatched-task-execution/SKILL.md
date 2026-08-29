---
name: spec-dispatched-task-execution
description: Execute spec-dispatched tasks (from DISPATCH-SPEC-TEMPLATE specs) — preflight, mapping discovery with exact evidence, implementation, tests, and final report.
version: 1
---

# Spec-Dispatched Task Execution

Use this skill when a user dispatches a task using the DISPATCH-SPEC-TEMPLATE format: "Task: <slug> Working dir: ... Read: ... Execute the spec exactly."

## Workflow

### 0. Verify the Spec File Exists First

Before reading anything:
- Run `ls -la` on the exact spec file path requested by the user
- If the file does **not** exist at the exact path: stop, report `STOP: requested spec missing: <path>`, and wait for the user
- Do **not** substitute a similar-named file (e.g. `proactive-v3` for `control-plane-v3`)
- Do **not** claim a different task's completion satisfies the current request

**Spec file creation from user-provided content:**
- If the user provides spec content to create the file, write it exactly as given
- If the content is truncated (stopped mid-section), write what you have, then report the line count and which sections are missing — ask for the rest
- After writing, verify: `wc -l <path>` and search for the last expected section header

### 1. Read Required Files
Read every file listed in the spec's "Read First" section in order, plus:
- The project's AGENTS.md
- The spec file itself
- The DISPATCH-SPEC-TEMPLATE.md
- Any referenced handoff/audit files

### 2. Model / Capability Preflight
Report before implementation:
- runtime (acerserver, direct, or subagent)
- model name
- provider
- capability tier: light / medium / heavy
- subagents available: yes / no
- chosen execution mode: direct / scout-first / stop-and-report
- reason for choice

If capability is weak, mapping is unclear, or the code path is ambiguous — choose `stop-and-report`.

### 3. Prove Mappings Before Coding
For any infrastructure mapping (served root → URL, port → service, process → config):
- Check Docker compose files for volume mounts and ports
- Check nginx/haproxy config for server blocks and roots
- Check Cloudflare tunnel routes (`cf-tunnel.sh list`)
- Check live ports (`ss -tlnp`) and what process owns them (`sudo ss -tlnp`)
- Cross-reference with existing docs (AGENTS.md, exposure-register.md, README.md)
- **Record exact commands and outputs** — don't summarize, paste verbatim

If the mapping cannot be proven, **stop and report** the blocking gap. Do not guess.

### 3a. Supervisor / Build-Agent Dispatch for Heavy Tasks

When the spec calls for a **heavy cross-repo coding task** (4+ step, multi-file, multi-repo):

1. **Do not implement the code yourself** — route to **Cursor** (default) per `build-dispatch` skill
2. **Dispatch via `bob-dispatch`** (not `cc-tasks` / cc-loop — retired 2026-06-23). Orchestrator `create-task-from-spec` only when Chris explicitly uses cp7-bridge orchestrator path.
3. **Run DISPATCH_PREFLIGHT** (dispatcher, command, model, fast/non-fast, task class, risk, spec required, production-impacting)
4. **Dispatch Cursor (default):**
   ```
   /home/chris/bin/cursorl --micro-dispatch \
     --final-report <project>/FINAL_REPORT.md \
     <project-workspace> <spec-path>
   ```
   Model pin: `composer-2.5` (non-fast).
5. **Escalate to Pi** (`pi-task review|audit|build`) if spec requires audit/review or Cursor fails
6. **OpenCode (legacy):** only if Chris explicitly requests OC — historical wrappers `oc-feed.sh` / `oc-dispatch-with-ntfy.sh`
7. **Supervise** — do NOT declare success without reviewing agent output:
   - Check logs (`~/agent-session-logs/cursor/` or project FINAL_REPORT)
   - Require exact verification output (test commands, build output)
   - Verify every acceptance gate from the spec
   - If agent stops/fails/requests unsafe actions: report clearly, do not proceed

### 3b. Task Identity Verification

A **critical recurring mistake**: finding a task with a similar name and claiming its completion satisfies the current request.

When the user says "task X" and you find "task X-prime":
- **Do not substitute** — they are different tasks
- Check: does the task's `state.json` show the expected status?
- Check: does the spec file exist at the **exact path** requested?
- Check: does the task match the user's stated objective, not just a similar name?

These are three independent checks. All three must pass before claiming completion.

### 4. Implementation
Follow these patterns:

**Utility/library functions**: Add to `agent/` (or appropriate project directory) as standalone modules. Make them importable, not auto-executing. Follow the module's existing conventions.

**Secret rejection patterns** (iterative, test-driven):
- Start with a list of regex patterns for: `.env`, `secret`, `token`, `credential`, `password`, `key.ext`, `id_rsa`, `private`
- Use word-boundary-aware matching to avoid false positives (`monkey_patch.py` should NOT match `key`)
- **TDD the regex**: write the test cases first (both positive matches and negative safe paths), then iterate the pattern until all pass
- Common gotchas:
  - `\b` word boundary doesn't work across `/` path separators — use `(?:^|[/\\])` or `[_\W]`
  - "credentials" contains "credential" + "s" — match `credential[s]?` with suffix boundary
  - "passwords.txt" needs both word start AND end-of-word matching

**Collision handling**:
- Counter-based (`name.txt` → `name_1.txt` → `name_2.txt`) is simpler and more predictable than content hashing
- Use `while True: if not candidate.exists(): ...` loop
- Deterministic per-session; resets when directory is cleaned

**File copy to served roots**:
- `shutil.copy2()` preserves metadata but also preserves source permissions
- If the source is a temp file with `600` permissions and the server runs as a different user (`www-data`), the served file will get `403 Forbidden`
- Add explicit mode or use `shutil.copy()` instead, or set umask before copy

**Telegram hyperlinks**:
- Standard markdown `[filename](url)` gets automatically converted to MarkdownV2 hyperlinks by `TelegramAdapter.format_message()` in the Hermes gateway
- No Telegram adapter changes needed — just return the markdown link as text
- The URL only needs `)` and `\` escaped; the display text needs standard mdv2 escaping

### 5. Tests
- Follow the project's existing test structure (pytest, xdist if configured)
- Cover: happy path, missing source, directory rejection, secret path rejection, traversal rejection, collision handling, display name variants
- Parameterized tests for secret pattern matching are effective (`@pytest.mark.parametrize`)
- Integration tests (real file creation + publish + verification) validate end-to-end

### 6. Final Report
Use the spec's required reporting format. Include:
- Preflight
- Discovered mappings with exact evidence
- Files changed (git status)
- Test results (exact command output)
- Acceptance gate pass/fail
- Activation status and reason
- Residual risks

### 7. Activation Assessment
- If no restart/redeploy is needed: say `ACTIVATION: no — ready to use`
- If a restart is needed but spec forbids it: say `ACTIVATION: blocked by spec — requires explicit approval for restart`
- If activation is safe and required: perform the exact permitted action and report pre/post/verification

### Pitfalls
- **Don't modify Hermes gateway transport code** unless the spec explicitly permits restarts — changes are dead code until the gateway restarts
- **Service restarts, redeploys, Docker changes** are always blocked unless explicitly permitted
- **Don't guess infrastructure mappings** — prove them with config files and live commands
- **Don't skip stop conditions** — if a stop condition is hit, stop and report. Do not proceed.
- **Don't replace exact telemetry with invented estimates** when generation IDs or other required identifiers are unavailable
- **Don't substitute similar spec files** — "control-plane-v3" is not "proactive-v3". Verify the exact path with `ls -la`.
- **Don't trust truncated content** — if a spec file ends mid-section, report the last line and ask for the missing sections by name. Never proceed with an incomplete spec.
- **Don't claim another task's success** — `orchestrator-proactive-v3` passing does not mean `orchestrator-control-plane-v3` is complete. They are different tasks with different specs.
