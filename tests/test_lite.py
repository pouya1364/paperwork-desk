"""The directory edition must stay in sync with the full edition and hold only files the directory
accepts from non-Verified publishers: Markdown, JSON and LICENSE. No images or fonts: the directory refuses text updates
while the plugin holds any, since its review can't check them. No code, no commands."""
import json
import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_lite as B  # noqa: E402

ALLOWED_EXT = {".md", ".json"}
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

    def test_agents_only_read(self):
        agents = os.path.join(B.LITE, "agents")
        names = sorted(os.listdir(agents))
        self.assertTrue(names)
        for fn in names:
            with open(os.path.join(agents, fn), encoding="utf-8") as f:
                tools = [l for l in f if l.startswith("tools:")]
            self.assertEqual(tools, ["tools: Read\n"], fn)

    def test_text_is_utf8_without_shebang_or_commands(self):
        command = re.compile(r"\b(python3?|bash|sh|node|npx|uvx|pip)\s+\S|\.py\b|^\s*!`|```|~~~", re.M | re.I)
        total = 0
        for p in files(B.LITE):
            with open(p, "rb") as f:
                raw = f.read()
            total += len(raw)
            text = raw.decode("utf-8")
            self.assertNotIn("\x00", text, p)
            self.assertFalse(text.startswith("#!"), p)
            self.assertIsNone(command.search(text), "%s: %s" % (p, command.search(text)))
        self.assertLess(total, 500 * 1024)

    def test_no_web_addresses_or_install_words(self):
        # The directory's word check refuses these outside link fields of plugin.json.
        flagged = re.compile(
            r"https?://|www\.|\b[\w-]+\.(de|nl|uk|us|gov|com|org|net|io|eu|dev)\b|[\w.+-]+@[\w-]+\.\w|"
            r"\b(install\w*|download\w*|upload\w*|npm|pip|curl|wget|brew|marketplace|setup|repository|plugin.s listing)\b|"
            r"\$\{?[A-Za-z_]|settings(\.local)?\.json|\.mcp\.json|CLAUDE\.md|AGENTS\.md|"
            r"SessionStart|PreToolUse|PostToolUse|&#\w+;|(?<![\w-])--[a-z]|/plugin\b", re.I)
        link_fields = {"homepage", "repository", "url", "documentationUrl", "supportUrl", "privacyPolicyUrl"}
        for p in files(B.LITE):
            if os.path.basename(p) == "LICENSE":
                continue
            with open(p, encoding="utf-8") as f:
                text = f.read()
            if p.endswith("plugin.json"):
                text = json.dumps({k: v for k, v in json.loads(text).items() if k not in link_fields | {"author"}})
            m = flagged.search(text)
            self.assertIsNone(m, "%s: %r" % (p, m and text[max(0, m.start() - 40):m.end() + 20]))

    def test_skill_lists_every_doctype(self):
        with open(os.path.join(B.LITE, "skills", "paperwork-desk-lite", "SKILL.md"), encoding="utf-8") as f:
            skill = f.read()
        self.assertNotIn("{{", skill)
        for fn in os.listdir(os.path.join(B.FULL_SKILL, "packs", "de", "doctypes")):
            self.assertIn("`de/%s`" % fn[:-5], skill)
        self.assertLess(len(skill.splitlines()), 150)


if __name__ == "__main__":
    unittest.main()
