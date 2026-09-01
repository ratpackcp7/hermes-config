---
name: systemd-service-missing-env-file
description: Diagnose and fix a systemd service that fails because expected environment variables aren't loaded. Covers spec-first workflow, env variable name discovery from code, secure env file creation, systemd override without TTY, and verification.
category: devops
---

# Systemd Service Missing Env File

## Purpose

Fix a systemd service that starts but fails because it can't find the expected environment variable (e.g., API key, access URL, secret). The env var exists in another service's config or in a different path but isn't exposed to the failing service's systemd unit.

## Pattern

```
Service starts → logs "Error: No <THING> configured" or similar
             → code reads env var but systemd unit has no EnvironmentFile
             → env works when run manually (because shell has the var) but fails via systemd
```

## Step-by-Step

### 0. Check established secrets convention FIRST

Before creating any new directory, check for existing patterns:

```bash
# acerserver convention: /home/chris/.config/secrets/ (per-service .env, mode 600)
ls /home/chris/.config/secrets/*.env 2>/dev/null

# chad-secrets tool manages the central directory
ls /home/chris/bin/chad-secrets 2>/dev/null
```

On **acerserver**, the rule is: `/home/chris/.config/secrets/<service>.env` (mode 600), managed by `chad-secrets`. Do NOT create `/home/chris/.<project>/` directories — use the centralized location. See `~/cp7-bridge/docs/agent-standards/AGENT-OPERATING-STANDARD.md` and `~/.hermes/bob-principles.md` for the canonical reference.

### 1. Spec-first (if no spec exists)

If the user gives you a task description but no spec file, create the spec first:

```bash
# Create spec at the project root
/home/chris/projects/<project>/SPEC_<descriptive_name>.md
```

Include: objective, context, read-first files, model preflight, non-goals, safety rules, implementation requirements, failure tests, pass/fail gates, reporting format, stop conditions.

Then execute from that spec only. Do not jump ahead.

### 2. Determine the exact env variable name from source code

Search for the error message and env var usage:

```bash
cd /home/chris/projects/<project>
grep -RIn "<error message>" src
grep -RIn "<env_var_keyword>" src
```

For pydantic-settings projects (common pattern), the field name in the Settings class maps to an env var via standard Python name mangling:

```python
class Settings(BaseSettings):
    simplefin_access_url: str = ""   # → env var: SIMPLEFIN_ACCESS_URL
    model_config = {"env_file": _env_file}
```

The pydantic settings reads from the `.env` file specified in `model_config`, then falls back to process environment.

**Rule**: `field_name` → `FIELD_NAME` (uppercase) as the env var.

### 3. Inspect the systemd unit

Find the service name:

```bash
systemctl list-unit-files | grep -iE '<project>|<keyword>'
```

Read the full unit (including drop-ins):

```bash
systemctl cat <service-name>.service
```

Key things to look for:
- `EnvironmentFile=` — exists? Points to the right file?
- `WorkingDirectory=` — exists? Is it the project root?
- `Environment=` — any inline vars?

### 4. Check where the env var actually exists

```bash
# Check project .env
cd /home/chris/projects/<project>
if [ -f .env ]; then
  grep -E '^(VARIABLE_NAME)=' .env | sed 's/=.*/=<set>/'
else
  echo "project .env missing"
fi

# Check other known config locations (ledger, hermes, etc.)
if [ -f /home/chris/.<other>/<file>.env ]; then
  grep -E '^(VARIABLE_NAME)=' /home/chris/.<other>/<file>.env | sed 's/=.*/=<set>/'
fi
```

The `sed 's/=.*/=<set>/'` pattern confirms existence without printing the secret value.

### 5. Create private secret path at established convention

Use the centralized secrets directory:

```bash
SECRET_FILE="/home/chris/.config/secrets/<project>.env"
touch "$SECRET_FILE"
chmod 600 "$SECRET_FILE"
chown chris:chris "$SECRET_FILE"
```

If no convention exists on the server, create one at `/home/chris/.config/secrets/` (matching the acerserver pattern).

### 6. Transfer the secret without printing it

If the source uses the **same** key name:

```bash
grep -E '^VARIABLE_NAME=' /home/chris/.source/source.env > /home/chris/.project/project.env
```

If the source uses a **different** key name, transform it:

```bash
SRC_KEY="SOURCE_VAR"
DST_KEY="DEST_VAR"
awk -F= -v src="$SRC_KEY" -v dst="$DST_KEY" '$1==src {sub(src,dst); print}' /home/chris/.source/source.env > /home/chris/.project/project.env
```

Then set permissions:

```bash
chmod 600 /home/chris/.project/project.env
chown chris:chris /home/chris/.project/project.env
```

**Never print the secret value.** Use `wc -c` to confirm non-empty, `grep | sed` to confirm key is present.

### 6a. Migrating legacy secrets to centralized convention

When moving an existing secret from a legacy location (e.g., `~/.ledger/simplefin.env` or `~/.service/service.env`) to the centralized convention:

1. **Copy** the secret to the new location (without printing it):
   ```bash
   cp /home/chris/.legacy/service.env /home/chris/.config/secrets/<project>.env
   chmod 600 /home/chris/.config/secrets/<project>.env
   chown chris:chris /home/chris/.config/secrets/<project>.env
   ```

2. **Update all systemd references** — both canonical source files AND installed copies:
   ```bash
   # If project has deploy/systemd/ canonical units:
   for f in deploy/systemd/*.service; do
     sed -i 's|/home/chris/.legacy/service.env|/home/chris/.config/secrets/<project>.env|g' "$f"
   done
   # Then install to /etc/systemd/system/
   cd deploy/systemd/
   sudo cp *.service /etc/systemd/system/
   sudo systemctl daemon-reload
   ```

3. **Update Python script defaults** — if scripts have hardcoded default paths:
   ```bash
   grep -rn 'default.*Path.*\.service\.env\|default.*expanduser.*service\.env' src/
   # Patch each to point to /home/chris/.config/secrets/<project>.env
   ```

4. **Update documentation** — AGENTS.md, README.md, deploy docs, docstrings:
   ```bash
   grep -rn '\.legacy/service\.env\|\.service\.env' AGENTS.md README.md deploy/systemd/ docs/
   ```

5. **Remove the old file**:
   ```bash
   rm /home/chris/.legacy/service.env
   ```

6. **Verify** all services still work with the new path.

### 7. Add systemd override

`sudo systemctl edit <service>` requires a TTY and will fail in non-interactive contexts.

**Manual drop-in approach** (works without TTY):

```bash
sudo mkdir -p /etc/systemd/system/<service>.service.d

# Write the override file
echo -e '[Service]\nEnvironmentFile=/home/chris/.config/secrets/<project>.env' | sudo tee /etc/systemd/system/<service>.service.d/envfile.conf
sudo chmod 644 /etc/systemd/system/<service>.service.d/envfile.conf
```

Then:

```bash
sudo systemctl daemon-reload
```

### 8. Verify the override is active

```bash
systemctl cat <service>.service
```

Should show both the main unit file and the drop-in file with `EnvironmentFile=/home/chris/.config/secrets/<project>.env`.

### 9. Test with one manual run

```bash
sudo systemctl start <service>.service
sleep 5  # wait for oneshot completion
systemctl status <service>.service --no-pager
journalctl -u <service>.service -n 120 --no-pager
```

Expected: No missing env error, exit code 0, successful execution.

### 10. Verify the app's data state

Check that the service actually advanced the app's state:

```bash
# List existing runs in journal
journalctl -u <service>.service --since "2026-05-07" --no-pager

# Check app's data store (adapt to schema)
cd /home/chris/projects/<project>
python3 -c "
import sqlite3
db = sqlite3.connect('data/<db>.db')
dates = db.execute(\"SELECT DISTINCT effective_date FROM transactions WHERE source='<source>' AND effective_date > '2026-05-06' ORDER BY effective_date\").fetchall()
print('Dates after May 6:', [r[0] for r in dates])
"
```

## Non-Goals

- Do NOT create `/home/chris/.<project>/` directories for secrets — use `/home/chris/.config/secrets/` convention
- Do NOT modify the app's source code (unless the env lookup itself is broken)
- Do NOT restart Docker, reboot, kill tmux, or restart Hermes/OC/bridge
- Do NOT commit secrets to git
- Do NOT use `systemctl edit` (requires TTY — use manual drop-in instead)
- Do NOT change `Environment=` in the main unit file (use drop-in override instead)

## Failure Tests

| Test | Check |
|------|-------|
| Secret file missing/empty | `wc -c <file>` returns 0 → fail |
| Wrong env var name | Code defines `foo_bar` but you set `FOO_BAR` correctly? Check mapping |
| Override not visible | `systemctl cat` doesn't show drop-in → fail |
| Manual sync still errors | Journal shows same error → fail |
| Exit non-zero | `systemctl status` shows non-zero exit → fail |

## Pitfalls

- **`systemctl edit` needs a TTY.** Always use manual drop-in at `/etc/systemd/system/<service>.service.d/<name>.conf` instead.
- **Permission mismatch.** The env file must be readable by the user the service runs as (`User=` in the unit). If the service runs as `chris`, the file must be readable by chris (mode 600 owned by chris works).
- **pydantic-settings field name mapping.** `simplefin_access_url` → env var `SIMPLEFIN_ACCESS_URL`. The field name is NOT the env var name — Python uppercase-mangles it.
- **Multiple env files.** If the main unit already has `EnvironmentFile=` pointing to a project `.env`, check whether that file contains the needed key. If it doesn't, add a new env file rather than modifying the existing one.
- **Oneshot services complete quickly.** `systemctl start` returns immediately; check status after a short sleep.
