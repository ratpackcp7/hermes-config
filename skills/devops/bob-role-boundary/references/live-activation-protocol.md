# Live Activation Protocol (Runtime Helpers)

After PR approval, runtime helpers must be activated in live `/home/chris/bin/`. This is a gated process requiring explicit Chris approval.

## Phase A: Runtime Helper Installation

### Pre-conditions
- PR merged to master in source repo (e.g., `ratpackcp7/home-config`)
- Chris explicitly approved Phase A

### Process

```bash
# 1. Create backup
BACKUP_DIR="/home/chris/swap/backups/bob-contract-pack-v1-$(date '+%Y%m%d%H%M%S')"
mkdir -p "$BACKUP_DIR"

# 2. For each approved file
FILES="bob-dispatch bob-spec-new bob-route-smoke pif bob-closeout-summary bob-dirty-report bob-artifact-url bob-pr-inspect bob-emp-deploy-check"

for f in $FILES; do
  if [ -f "/home/chris/bin/$f" ]; then
    cp -v "/home/chris/bin/$f" "$BACKUP_DIR/$f"
  fi
  cp -v "/tmp/<repo>/bin/$f" "/home/chris/bin/$f"
  chmod 0755 "/home/chris/bin/$f"
done
```

### Verification
```bash
# Syntax checks
bash -n /home/chris/bin/bob-dispatch && echo "OK" || echo "FAIL"
python3 -m py_compile /home/chris/bin/bob-dirty-report && echo "OK" || echo "FAIL"

# Smoke checks
/home/chris/bin/bob-dispatch --version
/home/chris/bin/bob-route-smoke --help
/home/chris/bin/bob-spec-new --help
/home/chris/bin/pif --help
```

## Phase B: Hermes SOUL Activation (Discovery Required)

### Key Infrastructure Fact
- `/home/chris/.hermes/` is a **git checkout** of `ratpackcp7/hermes-config`
- Remote: `https://github.com/ratpackcp7/hermes-config.git`
- Branch: `master`
- SOUL.md is loaded by Hermes gateway at startup

### Discovery Steps
```bash
# Confirm it's a git checkout
cd /home/chris/.hermes && git remote -v

# Check current state vs target
git log --oneline -1
git fetch origin --quiet
git log --oneline origin/master..HEAD  # what's ahead
git log --oneline HEAD..origin/master  # what's behind (needs pull)
```

### Activation Plan
```bash
# Backup
BACKUP_DIR="/home/chris/swap/backups/hermes-config-$(date '+%Y%m%d%H%M%S')"
mkdir -p "$BACKUP_DIR"
cp -a /home/chris/.hermes/SOUL.md "$BACKUP_DIR/SOUL.md"

# Apply (one option)
cd /home/chris/.hermes && git pull origin master
# OR selective copy if only SOUL.md change needed:
# cp /tmp/hermes-config/SOUL.md /home/chris/.hermes/SOUL.md
```

### Restart Required
Hermes gateway loads SOUL.md at startup. After SOUL.md changes:
```bash
/home/chris/.hermes/scripts/safe-restart-gateway.sh
```
This is the only approved restart method. Never `systemctl restart hermes-gateway` directly.

## Discovered 2026-06-22

During Bob Contract Pack v1 activation:
1. Phase A (runtime helpers) completed successfully — 9 files installed, all syntax/smoke checks pass
2. Phase B (SOUL activation) discovered that `/home/chris/.hermes/` is a live git checkout
3. The merged hermes-config master was 1 commit ahead of live
4. `git pull origin master` applies all 7 file changes (SOUL.md, HANDOFF.md, .gitignore, session-start.sh, 3 skill files)
5. Gateway restart required for SOUL.md changes to take effect
