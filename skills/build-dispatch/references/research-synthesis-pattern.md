# Research Synthesis Pattern

## When to use

- Multiple research sources (workers, skill files, wiki pages, session history) need to be consolidated into actionable recommendations
- Upstream research workers may not produce output on time — the existing skill corpus serves as the authoritative fallback
- Chris asks "what should we improve" across a broad domain

## The 4-Section Report Structure

Use this template when synthesizing findings from 3+ research areas:

```markdown
# [Domain] Improvement Recommendations — Consolidated Synthesis

**Date:** YYYY-MM-DD  
**Scope:** [what areas were researched]  
**Source material:** [skills, sessions, wiki pages consulted]

## 1. Key Findings Across All Research Areas

Organize by research area (A, B, C...). For each finding:
- **Finding N:** One-sentence summary
- **Evidence:** Which skill/pitfall/session demonstrated this
- **Impact:** What goes wrong if ignored

## 2. Specific Recommendations for Improving [Target Skill/System]

Numbered recommendations. Each includes:
- **Current state:** What exists today
- **Recommendation:** What to change
- **Concrete example:** Code snippet or command showing the fix

## 3. Prioritized Action Items Ranked by Impact

Use a 4-tier priority system:

### P0 — Critical (Fix Immediately)
Fix before any further work in this domain. Safety, correctness, or high-blast-radius issues.

### P1 — High (Next Sprint)
Important improvements that block or degrade current workflows.

### P2 — Medium (Backlog)
Nice-to-have improvements. Reduce friction but not blocking.

### P3 — Low (Nice to Have)
Minor improvements. Do when touching related code.

Each action item includes:
| # | Action | Impact | Effort |

## 4. Anti-Patterns to Avoid

Each anti-pattern follows this format:
- **Anti-Pattern N:** "What it is" — the wrong approach in one sentence
- **What it is:** Description of the mistaken behavior
- **Why it's dangerous:** What goes wrong
- **Correct approach:** What to do instead

## Appendix: Research File Status

| Research Area | File Path | Status |
Document which sources were available vs missing. When research workers haven't completed, note the fallback used.
```

## Fallback Strategy: Skill Corpus as Research Source

When research workers fail to produce output:

1. **Check skill directories** — `/home/chris/.hermes/skills/<category>/<skill-name>/SKILL.md` files encode 18+ months of discovered pitfalls
2. **Search for "Discovered YYYY-MM-DD"** — this prefix marks empirical findings in skill files
3. **Load related skills** — use `skill_view()` to read the full content of relevant skills
4. **Cross-reference pitfalls across skills** — the same pattern often appears in multiple skills (e.g., regex bugs in both build-dispatch and create-task-spec)

## Discovered 2026-06-22

The research workers for dispatch-orchestration, dispatch-decomposition, and dispatch-verification had not produced their output files at time of synthesis. The existing skill corpus (8 dispatch-related skills, ~15,000 lines) served as the authoritative fallback. All 15 findings in the synthesis report were extractable from skill-encoded pitfalls.

**Rule:** When research workers haven't completed, don't fabricate findings. Extract from the skill corpus, document the fallback in the appendix, and note which research areas remain incomplete.
