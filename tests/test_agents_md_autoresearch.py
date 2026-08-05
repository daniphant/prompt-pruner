from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

SCRIPT_DIR = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "agents-md-autoresearch"
    / "scripts"
)
sys.path.insert(0, str(SCRIPT_DIR))

from agents_md_autoresearch import (  # noqa: E402
    apply_candidate,
    discover_agents_file,
    imported_policy_lines,
    normalize_markdown_literals,
    parse_args,
    protected_literals_from_generation,
    select_shorter_candidate,
    validate_candidate,
    word_count,
)


class AutoresearchTests(unittest.TestCase):
    def test_discovers_nearest_override(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "AGENTS.md").write_text("root\n", encoding="utf-8")
            nested = root / "a" / "b"
            nested.mkdir(parents=True)
            override = root / "a" / "AGENTS.override.md"
            override.write_text("nested\n", encoding="utf-8")
            self.assertEqual(discover_agents_file(nested), override.resolve())

    def test_preserves_imported_policies(self) -> None:
        original = "# Rules\n\n@RTK.md\n@security.md\n"
        candidate = "# Short rules with enough words to be plausible here now\n\n@RTK.md\n"
        self.assertEqual(imported_policy_lines(original), ["@RTK.md", "@security.md"])
        self.assertIn("missing imported policy: @security.md", validate_candidate(original, candidate))

    def test_apply_creates_backup_and_replaces_target(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "AGENTS.md"
            target.write_text("old policy\n", encoding="utf-8")
            backup = apply_candidate(target, "new policy", "20260805-120000")
            self.assertEqual(target.read_text(encoding="utf-8"), "new policy\n")
            self.assertEqual(backup.read_text(encoding="utf-8"), "old policy\n")

    def test_word_count(self) -> None:
        self.assertEqual(word_count("one  two\nthree"), 3)

    def test_never_selects_a_longer_candidate(self) -> None:
        original = "short policy with enough stable words"
        longer = original + " and unnecessary extra prose"
        selected, improved = select_shorter_candidate(original, longer, True)
        self.assertEqual(selected, original)
        self.assertFalse(improved)

    def test_selects_a_shorter_passing_candidate(self) -> None:
        original = "one two three four five six"
        selected, improved = select_shorter_candidate(original, "one two three", True)
        self.assertEqual(selected, "one two three")
        self.assertTrue(improved)

    def test_default_allows_two_repairs(self) -> None:
        self.assertEqual(parse_args([]).max_revisions, 2)

    def test_normalizes_json_escaped_quotes_inside_inline_code(self) -> None:
        escaped_inline = r'fork_turns = \\\"none\\\"'
        outside_inline = r'\\"prose\\"'
        source = f"Use `{escaped_inline}` but leave {outside_inline} alone."
        expected = f'Use `fork_turns = "none"` but leave {outside_inline} alone.'
        original = 'Use `fork_turns = "none"`.'
        self.assertEqual(normalize_markdown_literals(source, original), expected)

    def test_requires_literals_from_must_pass_requirements(self) -> None:
        generation = {
            "requirements": [
                {
                    "must_pass": True,
                    "protected_literals": ["agents-sync", "gpt-5.6-luna"],
                },
                {"must_pass": False, "protected_literals": ["optional"]},
            ]
        }
        literals = protected_literals_from_generation(generation, "agents-sync gpt-5.6-luna")
        self.assertEqual(literals, ["agents-sync", "gpt-5.6-luna"])
        candidate = "A plausible candidate with agents-sync and enough words to pass length."
        problems = validate_candidate("original", candidate, literals)
        self.assertIn("missing protected literal: gpt-5.6-luna", problems)


if __name__ == "__main__":
    unittest.main()
