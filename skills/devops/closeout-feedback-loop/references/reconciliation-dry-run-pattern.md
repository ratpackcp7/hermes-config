# Reconciliation Dry-Run Pattern

## When to use

When asked to run a reconciliation dry-run against a copied DB (no live writes). Common for Gmail evidence adapter, import pipeline verification, and similar data-import workflows.

## Preconditions

- Repo is on the correct branch/commit with the fix deployed
- Input file exists (JSONL or JSON)
- Output directory is under `/home/chris/swap/` (never write to live DB paths)
- `--dry-run` flag is always passed to the reconciler

## Workflow

### 1. Verify repo state

```bash
cd <project>
git log --oneline -3
git branch --show-current
# Confirm the expected commit is present
git log --oneline | grep -q '<expected-commit-fragment>'
```

### 2. Create dry-run DB copy

```bash
cp <project>/data/<db>.db /home/chris/swap/<run-dir>/<db>-<purpose>-v<N>.db
ls -la /home/chris/swap/<run-dir>/<db>-<purpose>-v<N>.db
```

Never run against the live DB. Always copy first.

### 3. Run adapter

```bash
cd <project>
python scripts/gmail_evidence_adapter.py \
  --input <input.jsonl> \
  --output <output-dir>/events-v<N>.json \
  --report-out <output-dir>/adapter-v<N>.md
```

Expected: adapter prints `wrote N events to <path>`.

### 4. Run reconciler (dry-run)

```bash
python scripts/import_reconcile.py \
  --db <dry-run-db> \
  --events-json <output-dir>/events-v<N>.json \
  --since <start-date> \
  --through <end-date> \
  --out-md <output-dir>/reconcile-v<N>.md \
  --out-json <output-dir>/reconcile-v<N>.json \
  --out-csv <output-dir>/reconcile-v<N>.csv \
  --dry-run
```

### 5. Verify event count independently

```bash
python3 -c "
import json
with open('<output-dir>/events-v<N>.json') as f:
    d = json.load(f)
events = d['events'] if isinstance(d, dict) else d
print(f'Total events: {len(events)}')
from collections import Counter
dirs = Counter(e['direction'] for e in events)
print(f'Directions: {dict(dirs)}')
amt = [e['amount'] for e in events]
print(f'Amount range: {min(amt):.2f} - {max(amt):.2f}')
"
```

Never trust the agent's summary count alone. Always run the verification command yourself.

### 6. Verify reconciler dispositions

```bash
python3 -c "
import json
from collections import Counter
with open('<output-dir>/reconcile-v<N>.json') as f:
    d = json.load(f)
decisions = d.get('decisions', [])
print(f'Total decisions: {len(decisions)}')
print(f'Dispositions: {Counter(x[\"disposition\"] for x in decisions)}')
print(f'Match reasons: {Counter(x.get(\"match_reason\",\"\") for x in decisions)}')
gaps = d.get('balance_gaps', [])
print(f'Balance gaps: {len(gaps)}')
print(f'Gap types: {Counter(g[\"gap_type\"] for g in gaps)}')
"
```

### 7. Summarize

Report must include:
- Raw emails/events processed
- Extracted event count
- Already matched vs missing candidates vs ambiguous
- Match reason breakdown (especially `account_unresolved` — indicates the adapter emits account hints but the reconciler can't map them to canonical DB account_ids)
- Balance warnings (stale transactions, unexplained deltas, no transactions on record)
- Top 20 actionable findings
- Duplicate/repeat handling (check for semantic duplicates across emails — same transaction in multiple daily emails has different source IDs)
- Report paths
- Final recommendation: `JUNE_READY_FOR_YTD` / `JUNE_NEEDS_PARSER_FIX` / `JUNE_NEEDS_RECONCILE_FIX` / `STOP_WITH_BLOCKER`

## Common failure modes

### `account_unresolved` (most common)

The adapter emits `account_hint` + `account_last4` but the reconciler can't resolve these to canonical `account_id` values in the DB. Fix is in the reconciler's account resolution logic or the adapter's account mapping — not the parser.

### `no_canonical_match`

The account was resolved but no matching transaction found in the DB. This means the transaction genuinely doesn't exist in the DB (missing data) rather than a resolution failure.

### Balance gaps: `balance_current_transactions_stale`

Account has a recent balance snapshot but the latest transaction is old. Indicates missing transactions in the DB.

### Balance gaps: `unexplained_balance_delta`

Balance moved but transactions don't explain the full delta. Could mean missing transactions or balance-only changes (interest, fees, market movements).

### Zero-amount events

Some parsers extract $0.00 autopay entries. These are noise — the parser should skip zero-amount events.

## Output files

All outputs go to `/home/chris/swap/<run-dir>/`:
- `events-v<N>.json` — adapter output
- `adapter-v<N>.md` — adapter human-readable report
- `reconcile-v<N>.md` — reconciler report
- `reconcile-v<N>.json` — reconciler structured data
- `reconcile-v<N>.csv` — reconciler CSV
- `<db>-<purpose>-v<N>.db` — dry-run DB copy (can be deleted after review)
