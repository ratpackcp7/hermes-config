# Hermetic Test Fixture Pattern

## Purpose
All tests in home-config must be fully hermetic — no live `/home/chris` binaries, no real tmux, no real deploy broker, no network.

## Autouse Fixture Pattern

```python
import os
import pytest
from pathlib import Path

@pytest.fixture(autouse=True)
def hermetic_bins(tmp_path, monkeypatch):
    """Fake validator, pi-task, tmux, and emp-deploy — no live binaries."""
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

    # Fake tmux: no sessions, no panes
    tmux = bin_dir / "tmux"
    tmux.write_text(
        "#!/usr/bin/env bash\n"
        "case \"$1\" in\n"
        "  list-sessions) echo '' ;;  # no sessions\n"
        "  has-session) exit 1 ;;\n"
        "  list-panes) echo 'bash' ;;\n"
        "  kill-session) echo 'fake kill' ;;\n"
        "esac\n"
        "exit 0\n"
    )
    tmux.chmod(0o755)

    # Fake emp-deploy: exists and is executable
    deploy = bin_dir / "emp-deploy"
    deploy.write_text("#!/bin/sh\necho fake deploy\n")
    deploy.chmod(0o755)

    # Override env so bob-dispatch finds fakes first
    monkeypatch.setenv("PATH", f"{bin_dir}:{str(tmp_path.parent / 'bin')}:{os.environ.get('PATH', '')}")
    monkeypatch.setenv("PI_TASK", str(pi_task))
    monkeypatch.setenv("BOB_DISPATCH_VALIDATOR", str(validator))
    monkeypatch.setenv("BOB_DISPATCH_LOG_DIR", str(logs_dir))
    monkeypatch.setenv("BOB_EMP_DEPLOY_BROKER", str(deploy))
```

## Key Env Overrides

| Env Var | What it overrides |
|---------|-------------------|
| `BOB_DISPATCH_VALIDATOR` | Path to spec validator script |
| `BOB_DISPATCH_LOG_DIR` | Directory for preflight JSON |
| `BOB_EMP_DEPLOY_BROKER` | Path to emp-deploy executable |
| `PI_TASK` | Path to pi-task executable |

## Discovered 2026-06-22
- Pi review caught that tests called real `/home/chris/scripts/bob-dispatch-validate-spec.py`
- After adding `hermetic_bins`, Pi confirmed tests were hermetic
- This pattern is now mandatory for all home-config PRs
