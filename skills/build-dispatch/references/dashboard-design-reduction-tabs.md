# Dashboard Design Reduction — Tab Restructure Reference

## Approved Brief Decisions (Chris)

| Question | Answer |
|----------|--------|
| Honcho tab | Hide — move to "More" sub-page |
| Container detail | Grouped — grouped counts with click-to-expand |
| OpenRouter credits | Keep on Home |
| Terminal tab | Hide — move to "More" sub-page |
| Batch A first | Confirmed — design language before layout |

## Tab Inventory (Post-Batch B)

| Tab | Label | Nav Position | Data Source |
|-----|-------|--------------|-------------|
| Home | Home | Primary | `/api/home`, `/api/status`, `/api/openrouter` |
| Tasks | Tasks (renamed from OC) | Primary | `/api/orchestrator` |
| Finance | Finance (renamed from Empower) | Primary | `/api/finance`, `/api/spending` |
| Work | Work | → More sub-page | `/api/gateway/sessions`, `/api/workspace/*` |
| Term | Term | → More sub-page | `/ws/terminal` |
| Cron | Cron | → More sub-page | `/api/cron` |
| Honcho | Honcho | → More sub-page | `/api/honcho` |

## Batch C Scope (Written, Pending Approval)

**SPEC:** `/home/chris/swap/specs/dashboard-design-reduction-batch-c-SPEC.md`

### Requirements
- R1: "More" sub-page (route `/more` or slide-out) listing Work, Term, Cron, Honcho
- R2: Main nav reduced to 3 primary (Home, Tasks, Finance) + More button
- R3: Mobile nav: 4 items (3 primary + More), no horizontal scroll
- R4: Cron card groups by schedule + Bob Maintenance compact
- R5: Work slim (today's sessions only, not full archive)
- R6: Terminal and Honcho preserved via More (no feature reduction)

### Non-Goals
- No new features, no API changes, no Home/Tasks/Finance modifications
- No animations/transitions (Batch D polish)

### Files Likely Touched
- `app/page.tsx` — main nav reduction + More button
- `app/more/page.tsx` — new More sub-page
- `components/cron-panel.tsx` — card groups, Bob Maintenance compact
- `components/workspace/workspace-panel.tsx` — slim session list

### Stop Conditions
- Build fails, data regression, new API endpoints, new dependencies, Home/Tasks/Finance modified

## Implementation Notes

### More Sub-Page Pattern
- Use Next.js route group or parallel route for `/more`
- Each secondary tab as a card with: label, icon, brief description, click to navigate
- Active state shows which sub-tab is selected
- Mobile: bottom sheet or full-screen list

### Cron Card Groups
- Group by schedule type (hourly, daily, weekly, monthly) or by category
- Each group: name, job count, status summary (all up / partial / attention)
- Bob Maintenance: compact card with key stats only (enabled count, failed count, never-run count)

### Work Slim
- Show today's sessions only (or last 5)
- Session cards: title, timestamp, message count — compact
- File browser: secondary, not default view
- "Resume session" preserved

## Commit History (Local, Not Pushed)

| SHA | Message | Files |
|-----|---------|-------|
| `1afa087` | dashboard: batch a design language foundation | 12 files (globals.css, layout.tsx, page.tsx, components/ui/*, theme-toggle.tsx, dashboard.tsx, orchestrator-panel.tsx, cron-panel.tsx, terminal-panel.tsx) |
| `50accfe` | dashboard: batch b home restructure | 3 files (page.tsx, dashboard.tsx, finance-panel.tsx) + HANDOFF.md |

## Build Status
- Batch A: PASS
- Batch B: PASS
- Overall: PASS (both batches committed locally)

## Next Steps
1. Chris reviews Batch B FINAL_REPORT
2. Chris approves Batch C SPEC
3. Dispatch Batch C via `bob-dispatch build --followable`
4. After Batch C: Batch D (polish — loading skeletons, empty states, animations, mobile tap targets)
