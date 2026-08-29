import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/skill-builder-specialized-agents/assets"))
import skill_agent_lib

CANONICAL = skill_agent_lib.CANONICAL_SPEC_FIELDS
ACTIVE_CONTRACTS = [
    ROOT / "SOUL.md",
    ROOT / "skills/build-dispatch/SKILL.md",
    ROOT / "skills/devops/create-task-spec/SKILL.md",
    ROOT / "skills/devops/dispatch-routing/SKILL.md",
    ROOT / "skills/devops/dispatch-cursor/SKILL.md",
    ROOT / "skills/skill-builder-specialized-agents/SKILL.md",
    ROOT / "skills/skill-builder-specialized-agents/templates/dispatch-contract.md",
]
ACTIVE_GUIDANCE = ACTIVE_CONTRACTS + [
    ROOT / "skills/devops/bob-role-boundary/SKILL.md",
    ROOT / "skills/devops/bob-safety-rules/SKILL.md",
    ROOT / "skills/devops/update-scratchpad/SKILL.md",
    ROOT / "skills/devops/closeout-feedback-loop/SKILL.md",
    ROOT / "skills/skill-builder-specialized-agents/agents/skill-agent-builder.md",
]


def headings(text):
    return {line[3:].strip() for line in text.splitlines() if line.startswith("## ")}


class BobPolicyTests(unittest.TestCase):
    def test_active_contract_surfaces_have_all_eleven_fields(self):
        for path in ACTIVE_CONTRACTS:
            text = re.sub(r"\s+", " ", path.read_text(encoding="utf-8").lower())
            for field in CANONICAL:
                self.assertIn(field.lower(), text, f"{field}: {path}")

    def test_validator_rejects_each_missing_canonical_field(self):
        body = "\n\n".join(f"## {field}\nConcrete bounded content for {field}." for field in CANONICAL)
        with tempfile.TemporaryDirectory() as directory:
            spec = Path(directory) / "SPEC.md"
            spec.write_text(body, encoding="utf-8")
            for field in CANONICAL:
                altered = body.replace(f"## {field}\n", f"## Removed {field}\n", 1)
                spec.write_text(altered, encoding="utf-8")
                errors = skill_agent_lib._valid_spec(str(spec))
                self.assertTrue(any(field in error for error in errors), field)

    def test_active_guidance_has_no_legacy_execution_recipe(self):
        forbidden = ("pi-task", "--agent pi", "route: cursor", "agent: cursor", "Pi/Codex")
        for path in ACTIVE_GUIDANCE:
            text = path.read_text(encoding="utf-8").lower()
            for term in forbidden:
                self.assertNotIn(term.lower(), text, f"{term}: {path}")

    def test_active_guidance_has_no_safety_bypass_recipe(self):
        bypasses = ("--allow-dirty", "--no-verify", "git push --force", "force-push")
        for path in ACTIVE_GUIDANCE:
            for line in path.read_text(encoding="utf-8").splitlines():
                lowered = line.lower()
                if any(term in lowered for term in bypasses):
                    self.assertTrue(
                        any(word in lowered for word in ("never", "do not", "without", "prohibited", "stop")),
                        f"actionable bypass in {path}: {line}",
                    )

    def test_builder_accepts_omp_and_registry_authority(self):
        generated = skill_agent_lib.render_agent("example-agent", "bounded work", "repository files", "omp")
        self.assertIn("route: omp", generated)
        self.assertNotIn("route: cursor", generated)
        registry = json.loads((ROOT / "skills/.dispatch-registry.json").read_text(encoding="utf-8"))
        self.assertEqual(registry["escalation_agent"], "omp")
        self.assertTrue({"bob-safety-rules", "bob-role-boundary", "build-dispatch"} <= set(registry["required_skills"]))
        self.assertTrue({"pi", "oc"} <= set(registry["legacy_agents"]))

    def test_builder_does_not_pin_current_model_provider(self):
        for path in (ROOT / "skills/skill-builder-specialized-agents").rglob("*"):
            if path.is_file() and path.suffix in {".md", ".py", ".sh"}:
                text = path.read_text(encoding="utf-8").lower()
                self.assertNotIn("gpt-5.5", text, path)
                self.assertNotIn("openai-codex", text, path)


if __name__ == "__main__":
    unittest.main()
