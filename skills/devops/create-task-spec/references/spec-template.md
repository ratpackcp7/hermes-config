# SPEC Template — Passes Validator First Time

Use this template as a starting point for any spec that will go through `bob-dispatch-validate-spec.py`.

```markdown
# SPEC: <Title>

## Objective

<One paragraph: what this spec accomplishes. Include safety frontmatter lines.>

production-impacting actions allowed: no
live DB writes allowed: no
service restart allowed: no
production data mutation allowed: no

## Context

<Why this spec exists. What came before. What the agent needs to know.>

## Requirements

<Functional requirements. What to build. What to avoid.>

## Acceptance

A. <Criterion 1>
B. <Criterion 2>
...

## Safety

- No deploy or service restart.
- No docker restart.
- Do not kill running processes.
- Do NOT <forbidden action 1>
- Do NOT <forbidden action 2>

## Non-goals

- <Out of scope 1>
- <Out of scope 2>

## Worktree / Branch

- **Branch:** `feature/<slug>`
- **Worktree:** `/home/chris/worktrees/<project>-<slug>`
- **Base:** `origin/master` @ `<sha>`
```

## Key rules

1. **Always use `## Objective`** — never `## This Slice`, `## Goal` works but `Objective` is canonical
2. **Always use `## Context`** — never `## Background` alone (both work, but `Context` is canonical)
3. **Always use `## Acceptance`** — `## Requirements` also matches the acceptance pattern, but `Acceptance` is clearer
4. **Always use `## Safety`** — `## Stop Conditions` and `## Non-Goals` also match the safety pattern
5. **Production keywords in action context require `production: permitted`** — but natural denial language in Safety is safe (`No deploy`, `Do not restart`, `No docker restart`, etc.). The validator excludes Safety/Non-goals/Stop Conditions/Forbidden sections from keyword scanning.
6. **`service restart allowed: no`** in frontmatter is still valid but no longer required as a workaround — you can use natural denial language in Safety instead of awkward phrasing like `deploy/restart allowed: no`
7. **Use `production: permitted`** only when the spec genuinely requires production actions (deploy, restart, kill, etc.)

## Validator command

```bash
python3 /home/chris/scripts/bob-dispatch-validate-spec.py /path/to/SPEC.md
```

Expected output: `PASS: /path/to/SPEC.md`

Run built-in test fixtures:

```bash
python3 /home/chris/scripts/bob-dispatch-validate-spec.py --test
```
