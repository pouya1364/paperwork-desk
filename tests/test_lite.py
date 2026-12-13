"""The directory edition must stay in sync with the full edition and hold only files the directory
accepts from non-Verified publishers: Markdown, JSON, the PNG icon, LICENSE. No code, no commands."""
import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_lite as B  # noqa: E402

ALLOWED_EXT = {".md", ".json", ".png"}
FORBIDDEN_NAMES = {"claude.md", "claude.local.md", "agents.md", "hooks.json", ".mcp.json", ".lsp.json",
                   "monitors.json", "package.json", "requirements.txt"}


def files(top):
    for d, _, fs in os.walk(top):
        for f in fs:
            yield os.path.join(d, f)


class Lite(unittest.TestCase):
    def test_in_sync_with_full_edition(self):
        self.assertEqual(B.main(["--check"]), 0)

    def test_only_allowed_files(self):
        for p in files(B.LITE):
            name = os.path.basename(p)
            self.assertTrue(name == "LICENSE" or os.path.splitext(name)[1] in ALLOWED_EXT, p)
            self.assertNotIn(name.lower(), FORBIDDEN_NAMES, p)
            if name.endswith(".png"):
                self.assertEqual(p, os.path.join(B.LITE, ".claude-plugin", "icon.png"))

    def test_text_is_utf8_without_shebang_or_commands(self):
        command = re.compile(r"\b(python3?|bash|sh|node|npx|uvx|pip)\s+\S|\.py\b|^\s*!`", re.M | re.I)
        total = 0
        for p in files(B.LITE):
            if p.endswith(".png"):
                continue
            with open(p, "rb") as f:
                raw = f.read()
            total += len(raw)
            text = raw.decode("utf-8")
            self.assertNotIn("\x00", text, p)
            self.assertFalse(text.startswith("#!"), p)
            self.assertIsNone(command.search(text), "%s: %s" % (p, command.search(text)))
        self.assertLess(total, 500 * 1024)

    def test_skill_lists_every_doctype(self):
        with open(os.path.join(B.LITE, "skills", "paperwork-desk-lite", "SKILL.md"), encoding="utf-8") as f:
            skill = f.read()
        self.assertNotIn("{{", skill)
        for fn in os.listdir(os.path.join(B.FULL_SKILL, "packs", "de", "doctypes")):
            self.assertIn("`de/%s`" % fn[:-5], skill)
        self.assertLess(len(skill.splitlines()), 150)


if __name__ == "__main__":
    unittest.main()
