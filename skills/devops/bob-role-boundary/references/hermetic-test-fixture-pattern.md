# Hermetic Test Fixture Pattern (home-config)

Tests in `tests/test_contract_pack.py` must be fully hermetic — no live `/home/chris` binaries, no real tmux, no real deploy broker, no network.

## The `hermetic_bins` Autouse Fixture

```python
@pytest.fixture(autouse=True)
def hermetic_bins(tmp_path, monkeypatch):
    """Fake validator, pi-task, tmux, and emp-deploy — no live /home/chris binaries."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    scripts_dir = tmp_path / "scripts"
    scripts_dir.mkdir()
    logs_dir = tmp_path / "logs"
    logs_dir.mkdir()

    # Fake validator: accepts any spec with required sections
    validator = scripts_dir / "bob-dispatch-validate-spec.py"
    validator.write_text(
        "#!/usr/bin/env python3\n"
        "import sys\n"
        "REQUIRED = ['## Objective', '## Context', '## Safety', '## Acceptance']\n"
        "content = open(sys.argv[1]).read()\n"
        "missing = [s for s in REQUIRED if s not in content]\n"
        "sys.exit(1 if missing else 0)\n"
    )
    validator.chmod(0o755)

    # Fake pi-task: returns idle status
    pi_task = bin_dir / "pi-task"
    pi_task.write_text(
        "#!/usr/bin/env bash\n"
        "echo 'Pi task status: idle (fake)'\n"
        "exit 0\n"
    )
    pi_task.chmod(0o755)

    # Fake tmux: no sessions, no kill
    tmux = bin_dir / "tmux"
    tmux.write_text(
        "#!/usr/bin/env bash\n"
        "case \"$1\" in\n"
        "  list-sessions) echo '' ;; \n"
        "  has-session) exit 1 ;;\n"
        "  list-panes) echo 'bash' ;;\n"
        "  kill-session) echo 'fake kill' ;;\n"
        "esac\n"
        "exit 0\n"
    )
    tmux.chmod(0o755)

    # Fake deploy broker
    deploy = bin_dir / "emp-deploy"
    deploy.write_text("#!/bin/sh\necho fake deploy\n")
    deploy.chmod(0o755)

    # Override environment
    monkeypatch.setenv("PATH", f"{bin_dir}:{REPO_BIN}:{os.environ.get('PATH', '')}")
    monkeypatch.setenv("PI_TASK", str(pi_task))
    monkeypatch.setenv("BOB_DISPATCH_VALIDATOR", str(validator))
    monkeypatch.setenv("BOB_DISPATCH_LOG_DIR", str(logs_dir))
    monkeypatch.setenv("BOB_EMP_DEPLOY_BROKER", str(deploy))
```

## Key Principles

1. **Autouse** — applies to all tests automatically, no opt-in needed
2. **tmp_path** — all files in isolated temp dir, cleaned up after test
3. **monkeypatch env** — subprocess calls pick up fakes via PATH/env vars
4. **No real binaries** — tests never call `/home/chris/...` executables
5. **No real tmux** — fake `tmux` never kills anything
6. **No real deploy** — fake `emp-deploy` just echoes
7. **No network** — fake `gh` exits 1 for all subcommands

## Env Overrides Used in home-config

| Env Var | Purpose |
|---------|---------|
| `BOB_DISPATCH_VALIDATOR` | Path to fake validator script |
| `BOB_DISPATCH_LOG_DIR` | Isolated logs dir for dry-runs |
| `BOB_EMP_DEPLOY_BROKER` | Path to fake deploy broker |
| `PI_TASK` | Path to fake pi-task binary |
| `PATH` | Prepends fake bin dir |

## Tests That Need Extra Faking

- **bob-pr-inspect**: needs fake `gh` in PATH. Add to `hermetic_bins` or create separate fixture.
- **bob-route-smoke**: calls `bob-dispatch` which calls validator — covered by `hermetic_bins` if PATH is set correctly.
- **pif**: calls `pi-task` — covered by `PI_TASK` env override.

## Discovered 2026-06-22

Pi review of PR #20 found tests were NOT hermetic — they called real `/home/chris/scripts/bob-dispatch-validate-spec.py`, real tmux, real `/usr/local/sbin/emp-deploy`. The `hermetic_bins` fixture was added as a blocker fix. After the fix, Pi confirmed: "tests use fake repos/binaries only."
