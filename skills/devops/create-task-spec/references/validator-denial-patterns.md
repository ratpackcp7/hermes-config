# Validator Denial-Context Patterns

**File:** `/home/chris/scripts/bob-dispatch-validate-spec.py`

## Denial Prefixes

When a production keyword is preceded by any of these prefixes on the same line, it is treated as a safety denial (not a production action):

| Prefix | Example |
|--------|---------|
| `no\s+` | "no deploy", "no docker restart" |
| `do\s+not\s+` | "do not deploy", "do not kill" |
| `don['']t\s+` | "don't deploy" |
| `never\s+` | "never restart" |
| `without\s+` | "without deploying" |
| `avoid\s+` | "avoid docker restart" |
| `must\s+not\s+` | "must not kill" |
| `shall\s+not\s+` | "shall not deploy" |

## Frontmatter Denial

Lines containing `allowed: no` or `performed: no` are treated as denials:
```
service restart allowed: no
DB writes allowed: no
```

## Safety Section Exclusion

Content under these headings is excluded from keyword scanning:
- `## Safety`
- `## Non-goals`
- `## Stop Conditions`
- `## Forbidden`

## H1 Slug Stripping

Title lines starting with `# ` are stripped to avoid false positives from spec slugs like `denial-no-deploy`.

## Test Fixtures

Run with `--test`:

| Fixture | Expected | Tests |
|---------|----------|-------|
| denial-no-deploy | PASS | Safety section with "No deploy/restart", "Do not deploy", etc. |
| denial-frontmatter | PASS | Frontmatter with `service restart allowed: no` |
| true-positive-deploy | FAIL | "Deploy the service to production" in Requirements |
| true-positive-restart | FAIL | "Run systemctl restart hermes-gateway" in Requirements |
| permitted-deploy | PASS | "Deploy the service" + `production: permitted` |

## Production Keywords (unchanged)

- `systemctl restart`
- `docker restart`
- `\bkill\b`
- `\bdeploy\b`
- `gateway restart`
- `hermes-gateway`

## Production Permitted (unchanged)

- `production: permitted`
- `production-impacting.*permit`
