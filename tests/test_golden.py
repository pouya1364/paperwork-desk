"""Golden tests: synthetic letters -> hand-computed deadlines (see fixtures/golden.json)."""
import json
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "plugins", "paperwork-desk", "skills", "paperwork-desk", "scripts"))
import deadlines as D  # noqa: E402
import redact as R  # noqa: E402

FIX = os.path.join(os.path.dirname(__file__), "fixtures")
with open(os.path.join(FIX, "golden.json"), encoding="utf-8") as f:
    GOLDEN = json.load(f)

SENSITIVE = ["DE89 3704 0044 0532 0130 00", "4111 1111 1111 1111", "65095742711", "27/815/08154",
             "T22000129", "12345678", "98765432", "abrechnung@hausverwaltung.example", "96301//0012345",
             "111222333", "1112.22.333", "NL91 ABNA 0417 1643 00",
             "QQ 12 34 56 C", "QQ 65 43 21 A", "12345 67890",
             "123-45-6789", "912-70-1234", "12-3456789"]


def text(case):
    with open(os.path.join(FIX, case["fixture"]), encoding="utf-8") as f:
        return f.read()


class Golden(unittest.TestCase):
    def test_every_doctype_has_a_golden_case(self):
        for cc in sorted(d for d in os.listdir(D.PACKS) if not d.startswith("_")):
            covered = {c["doctype"] for c in GOLDEN if c.get("country", "de") == cc}
            self.assertEqual(covered, set(D.list_doctypes(os.path.join(D.PACKS, cc))), cc)

    def test_deadlines_match_hand_computation(self):
        for case in GOLDEN:
            with self.subTest(case["fixture"]):
                out = D.compute(case.get("country", "de"), case["doctype"], case["inputs"], case["state"])
                got = {r["name"]: r["date"] for r in out["deadlines"]}
                self.assertEqual(got, case["expected"])
                for r in out["deadlines"]:
                    self.assertTrue(r["source_url"].startswith("https://"))
                    self.assertTrue(r["legal_basis"])

    def test_recognition_phrases_present(self):
        for case in GOLDEN:
            with self.subTest(case["fixture"]):
                doc = D.load_doctype(os.path.join(D.PACKS, case.get("country", "de")), case["doctype"])
                self.assertTrue(any(p.lower() in text(case).lower() for p in doc["recognize"]["phrases"]))

    def test_redaction_removes_identifiers_from_fixtures(self):
        for case in GOLDEN:
            with self.subTest(case["fixture"]):
                out, _ = R.redact(text(case))
                for s in SENSITIVE:
                    self.assertNotIn(s, out)
                # dates must survive redaction so deadlines can still be extracted
                for v in case["inputs"].values():
                    y, m, d = v.split("-")
                    for shown in ("%s.%s.%s" % (d, m, y), "%s-%s-%s" % (d, m, y), "%s/%s/%s" % (d, m, y), "%s/%s/%s" % (m, d, y)):
                        if shown in text(case):
                            self.assertIn(shown, out)


if __name__ == "__main__":
    unittest.main()
