import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plugins", "paperwork-desk", "skills", "paperwork-desk", "scripts"))
import pack_lint as P  # noqa: E402

DE = os.path.join(P.PACKS, "de")
VERIFIED = date(2026, 12, 23)  # latest last_verified in the de pack


class Lint(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.join(tempfile.mkdtemp(), "de")
        shutil.copytree(DE, self.tmp)

    def edit(self, rel, fn):
        path = os.path.join(self.tmp, rel)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        fn(data)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def errors(self, today=VERIFIED):
        return P.lint_pack(self.tmp, today).errors

    def test_de_pack_is_clean(self):
        rep = P.lint_pack(DE, VERIFIED)
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])

    def test_missing_source_url(self):
        self.edit("doctypes/steuerbescheid.json", lambda d: d["deadlines"][0].pop("source_url"))
        self.assertTrue(any("source_url" in e for e in self.errors()))

    def test_missing_legal_basis(self):
        self.edit("doctypes/steuerbescheid.json", lambda d: d["deadlines"][0].pop("legal_basis"))
        self.assertTrue(any("legal_basis" in e for e in self.errors()))

    def test_unknown_rule(self):
        self.edit("doctypes/steuerbescheid.json", lambda d: d["deadlines"][0].update(rule="fortnights"))
        self.assertTrue(any("unknown rule type" in e for e in self.errors()))

    def test_staleness(self):
        self.assertTrue(any("older than 12 months" in e for e in self.errors(date(2028, 1, 1))))
        warns = P.lint_pack(self.tmp, date(2027, 10, 1)).warnings
        self.assertTrue(any("older than 9 months" in w for w in warns))

    def test_missing_disclaimer(self):
        os.remove(os.path.join(self.tmp, "disclaimer.md"))
        self.assertTrue(any("disclaimer" in e for e in self.errors()))

    def test_missing_template(self):
        os.remove(os.path.join(self.tmp, "templates", "einspruch_steuerbescheid.md"))
        self.assertTrue(any("template" in e for e in self.errors()))

    def test_rollover_needs_basis(self):
        self.edit("doctypes/bussgeldbescheid.json", lambda d: d["deadlines"][0]["rollover"].pop("legal_basis"))
        self.assertTrue(any("rollover" in e for e in self.errors()))

    def test_template_pack_shape(self):
        # the starter template is complete except for its placeholder verification dates
        rep = P.lint_pack(os.path.join(P.PACKS, "_template"), VERIFIED)
        self.assertEqual(len(rep.errors), 3, rep.errors)
        self.assertTrue(all("last_verified" in e for e in rep.errors), rep.errors)

    def test_cli(self):
        self.assertEqual(P.main(["de", "--today", "2026-12-23"]), 0)


if __name__ == "__main__":
    unittest.main()
