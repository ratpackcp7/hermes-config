"""Classify skill-building requests before Bob dispatches a specialist."""

from __future__ import annotations

import argparse
import shlex
import sys
from pathlib import Path

from skill_agent_lib import _valid_spec, unsafe_instruction_errors


CAPABILITY = "skill-agent-builder"
SKILL_NAME = "skill-builder-specialized-agents"
TRIGGER_PATTERNS = (
    r"\bhermes\s+skills?\b",
    r"\b(?:create|build|author|update|modify|maintain)\b.{0,50}\bskills?\b",
    r"\bskills?\b.{0,50}\b(?:create|build|author|update|modify|maintain|validat|packag)",
    r"\bskills?\s+(?:validation|validator|packaging|package)\b",
    r"\bspeciali[sz]ed[- ]agents?\b",
    r"\bagent\s+(?:routing|dispatch)\s+contracts?\b",
    r"\bdispatch\s+contracts?\b",
    r"\bskill[- ]builder\b",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify a request for the installed skill-agent-builder capability."
    )
    parser.add_argument("--request", required=True, help="request text to classify")
    parser.add_argument("--spec", type=Path, help="existing SPEC for non-trivial matched work")
    parser.add_argument("--workspace", type=Path, help="assigned repository worktree")
    return parser.parse_args()


def matches_skill_builder(request: str) -> bool:
    import re

    return any(re.search(pattern, request, re.IGNORECASE) for pattern in TRIGGER_PATTERNS)


def report(result: str, **values: str) -> None:
    print("SKILL_AGENT_ROUTE_REPORT")
    print(f"result: {result}")
    for key, value in values.items():
        print(f"{key}: {value}")


def main() -> int:
    args = parse_args()
    request = args.request.strip()
    unsafe = unsafe_instruction_errors(request)
    if unsafe:
        report("STOP_UNSAFE", reason=unsafe[0])
        print("STOP: unsafe runtime instruction requires explicit approval")
        return 3

    if not matches_skill_builder(request):
        report("GENERIC", capability="none", reason="request does not match skill-builder triggers")
        return 0

    if args.spec is None:
        report("SPEC_FIRST", capability=CAPABILITY, reason="non-trivial matched work requires --spec")
        print("STOP: create and approve a bounded SPEC before specialist routing")
        return 2

    spec = args.spec.expanduser().resolve()
    spec_errors = _valid_spec(str(spec))
    if spec_errors:
        report("SPEC_FIRST", capability=CAPABILITY, reason="; ".join(spec_errors))
        print("STOP: repair the controlling SPEC before specialist routing")
        return 2

    if args.workspace is None:
        report("SPEC_FIRST", capability=CAPABILITY, reason="matched work requires --workspace")
        print("STOP: assign a repository worktree before specialist routing")
        return 2

    workspace = args.workspace.expanduser().resolve()
    if not workspace.is_dir() or not (workspace / ".git").exists():
        report("SPEC_FIRST", capability=CAPABILITY, reason="workspace is not a Git repository or worktree")
        print("STOP: assign a valid repository worktree before specialist routing")
        return 2

    skill_root = Path(__file__).resolve().parents[1]
    specialist = skill_root / "agents" / "skill-agent-builder.md"
    if not specialist.is_file():
        report("STOP_INVALID", capability=CAPABILITY, reason="packaged specialist definition is missing")
        return 4

    command = [
        "/home/chris/bin/bob-dispatch",
        "route",
        "--task-class",
        "backend-fix",
        "--spec",
        str(spec),
        "--workspace",
        str(workspace),
        "--dry-run",
    ]
    report(
        "ROUTED",
        capability=CAPABILITY,
        skill=SKILL_NAME,
        specialist=str(specialist),
        spec=str(spec),
        workspace=str(workspace),
        dispatch_class="backend-fix",
    )
    print(f"NEXT: {shlex.join(command)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
