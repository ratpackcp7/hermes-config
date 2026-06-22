---
name: financial-report-generation
category: devops
description: Generate comprehensive weekly financial reports from Empower (source of truth) via its REST API. No direct DB SQL.
---

# Financial Report Generation Skill

Skill for generating comprehensive weekly financial reports from **Empower** — the source of truth for all financial data on acerserver.

## ⚠️ CRITICAL: Data Source

**DO NOT use `finance-hub-db` (Postgres) or `finance.db` (SQLite) directly.** The only source of truth is the **Empower API** at `http://localhost:8610`.

Direct DB access causes: schema drift, stale data, duplicate business logic, and silent mismatches between what the report claims and what it shows.

## Overview

Generates interactive HTML reports with Chart.js visualizations showing income, expenses, savings, category breakdowns, recurring expenses, and merchant analysis.

## Prerequisites

- Empower service running at `http://localhost:8610`
- Health check: `curl http://localhost:8610/health`
- Chart.js available locally: `cd /tmp && npm install chart.js@4.4.7 2>/dev/null || true`

## Data Source: Empower API

```
Base URL: http://localhost:8610
Health:   GET /health
Summary:  GET /api/dashboard/summary  → { total_income, total_expenses, direct_spend, debt_service, loans, net, avg_monthly_spend, month_count }
Merchants: GET /api/spending/merchants → { items: [{ merchant, count, total, date_from, date_to }] }
Transactions: GET /api/transactions → [{ id, effective_date, merchant_clean, amount, direction, category, parent_category, is_transfer, transaction_class }]
Categories: GET /api/categories → [{ name, slug, parent_slug, color }]
Planning: GET /api/planning/summary → { recurring: [{ name, amount, cadence, next_date }] }
```

## Empower API Reference

For full endpoint shapes and response examples, see `references/empower-api-reference.md`.

## Workflow

### 1. Check Data Currency First
```bash
curl -s http://localhost:8610/health
# Check transaction_count and open_issues
```

### 7. Build HTML Report

Create interactive HTML with Chart.js:
- Summary cards (income, net expenses, net savings, avg monthly spend)
- Monthly income vs expenses bar chart
- Net spending by category (horizontal bar + table)
- Doughnut chart (top 8 categories)
- Income sources chart
- Monthly category heatmap
- Top 15 merchants table
- Key insights callout boxes
- Recurring expenses table

## HTML Report Structure

### CSS Requirements
- Dark theme: `#0f1117` background, `#1a1d27` cards
- Color scheme: Green (#3fb950) for positive, Red (#f78166) for negative, Blue (#58a6ff) for neutral
- **ZERO border-radius anywhere** (sharp corners only)
- Mobile responsive with media queries
- Use `-A -F,` flags for CSV output from psql

### Chart.js Integration
**Option 1: Local install (recommended for acerserver)**
```bash
# Install Chart.js locally to avoid TIRITH security scanner blocking CDN
cd /tmp && npm install chart.js@4.4.7
# Reference in HTML: <script src="/tmp/node_modules/chart.js/dist/chart.umd.js"></script>
```

**Option 2: CDN (may be blocked by TIRITH)**
```html
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>
```

**Chart Configuration:**
- Use `responsive: true, maintainAspectRatio: false`
- Dark theme colors for text and grid lines (`#c9d1d9`, `#21262d`)
- Custom callbacks for currency formatting in tick labels
- Use `Math.abs()` in tooltips since expenses are stored as negative
- See "Security scanner blocks CDN URLs" in Common Issues for TIRITH workaround

### Data Templates

#### Summary Cards
```javascript
const summary = {
    income: 56333.18,
    netExpenses: 33329.30,
    netSavings: 23003.88,
    avgMonthlySpend: 11109.77
};
```

#### Monthly Chart
Bar chart with three datasets: Income (green, positive), Expenses (red, negative), Net (blue)

#### Category Charts
- Horizontal bar chart: top 12 categories by net spend (calculated as outflow - refunds)
- Doughnut chart: top 8 categories by expense amount

## Critical Data Format Notes

### Amount Storage Format
**IMPORTANT:** Amounts in the database are stored as:
- **Negative numbers** for outflows (expenses, transfers out)
- **Positive numbers** for inflows (income, refunds, transfers in)

This is critical for calculations:
```python
# WRONG - will give wrong results
total_expenses = abs(amount)  # if amount is already negative

# CORRECT - handle sign properly
total_expenses = abs(amount) if amount < 0 else amount  # or use ABS() in SQL
net_expenses = abs(outflow_amount) - abs(refund_amount)  # both negative, refunds are positive inflow
```

In SQL queries, use `ABS()` function:
```sql
SUM(CASE WHEN direction = 'outflow' THEN ABS(amount) ELSE 0 END) as expenses
```

## Common Issues and Solutions

### Issue: Empower API unreachable
**Cause:** Empower service not running or crashed
**Symptoms:** `curl http://localhost:8610/health` fails
**Diagnosis:** `systemctl status empower` or `docker ps | grep empower`
**Action:** Do NOT generate a report with stale/guesstimated data. Fail with exact error.

### Issue: Chart.js CDN blocked by security scanner
**Cause:** TIRITH blocks CDN downloads
**Solution:** Use local npm install: `cd /tmp && npm install chart.js@4.4.7`, reference `/tmp/node_modules/chart.js/dist/chart.umd.js`

### Issue: Report covers wrong period
**Cause:** Agent invents date windows instead of computing them
**Rule:** Weekly report = last 7 days. MTD = 1st of current month. YTD = Jan 1 current year. Labels MUST match actual data period.

### Issue: Data seems incomplete
**Cause:** Empower may not have synced recently
**Solution:** Check `open_issues` and `unclassified` in health endpoint. Warn in report if stale.

## Time Range Parameters

### Year-to-Date Report
```sql
WHERE effective_date >= '2026-01-01' 
  AND effective_date <= CURRENT_DATE
```

### Weekly Report
```sql
WHERE effective_date >= CURRENT_DATE - INTERVAL '7 days'
  AND effective_date <= CURRENT_DATE
```

### Monthly Report
```sql
WHERE effective_date >= '2026-03-01' 
  AND effective_date <= '2026-03-31'
```

## Reporting Frequency

Use this skill to generate:
- **Weekly reports** (last 7 days for changes, YTD for full context)
- **Monthly reports** (calendar month)
- **Quarterly reports** (quarter to date)
- **Year-to-date reports** (Jan 1 to current)

## Output File and Delivery

```bash
# File location
/tmp/finance_report_2026.html

# After generating, send file to user via Telegram/Discord
# Include brief text summary of notable changes:
# - New large transactions
# - Category trends  
# - Unusual spending patterns
# - Data currency warning if >30 days stale
```

## Cron Integration

The Weekly Finance Report cron (`a63dab0e21e4`) does NOT use this skill directly. Instead it calls a deterministic wrapper:

```bash
bash ~/.hermes/scripts/run-empower-weekly-finance-report.sh
```

The wrapper:
- Calls Empower API for weekly (last 7 days) and MTD windows
- Generates verified HTML to `~/.hermes/cron/output/weekly-finance-report-YYYY-MM-DD.html`
- Exits nonzero on: API unreachable, empty report, period mismatch
- Prints `WEEKLY_FINANCE_REPORT_OK` + `REPORT_PATH=...` on success

**Cron prompt (do NOT change to SQL-generating prompt):**
> Run ONLY: `bash ~/.hermes/scripts/run-empower-weekly-finance-report.sh`. Do NOT generate SQL. Do NOT query finance-hub-db. Empower API is the sole source of truth. If script exits nonzero, report exact error. If exit 0, send HTML at REPORT_PATH to user.

For the general pattern of restructuring cron jobs from agent-SQL to deterministic wrappers, see `references/cron-restructure-pattern.md`.

## Dependencies

- Empower service running at `http://localhost:8610`
- Python 3 with json, urllib, datetime (stdlib only — no pip installs)
- Chart.js 4.4.7 (local: `/tmp/node_modules/chart.js/dist/chart.umd.js`)
- Local storage for temporary HTML file

## Author

Generated for acerserver operations (Chris Pack)

## Last Updated

2026-06-21
