import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plugins", "paperwork-desk", "skills", "paperwork-desk", "scripts"))
import ledger as L  # noqa: E402


def run(*args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = L.main(list(args))
    return code, buf.getvalue()


class Ledger(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "ledger.json")

    def add(self, **kw):
        args = ["--ledger", self.path, "add", "--title", kw.get("title", "Tax notice 2025"),
                "--deadline", kw.get("deadline", "2026-04-07"), "--doctype", "steuerbescheid",
                "--deadline-name", "einspruch", "--country", "de", "--sender-category", "tax_office",
                "--amount-category", "100_1000"]
        return run(*args)

    def entries(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)["entries"]

    def test_add_list_complete_delete(self):
        self.add()
        self.add(title="Fine", deadline="2026-01-10")
        es = self.entries()
        self.assertEqual(len(es), 2)
        _, out = run("--ledger", self.path, "list")
        self.assertLess(out.index("Fine"), out.index("Tax notice"))  # sorted by deadline
        run("--ledger", self.path, "complete", es[0]["id"])
        _, out = run("--ledger", self.path, "list")
        self.assertNotIn("Tax notice", out)
        _, out = run("--ledger", self.path, "list", "--all")
        self.assertIn("Tax notice", out)
        run("--ledger", self.path, "delete", es[1]["id"])
        self.assertEqual(len(self.entries()), 1)
        self.assertEqual(run("--ledger", self.path, "delete", "nope")[0], 1)

    def test_only_whitelisted_fields_stored(self):
        self.add()
        e = self.entries()[0]
        self.assertEqual(set(e), set(L.FIELDS))

    def test_rejects_long_title(self):
        with self.assertRaises(SystemExit):
            L.make_entry("x" * 81, "2026-01-01", "d")
        with self.assertRaises(SystemExit):
            L.make_entry("ok", "01.01.2026", "d")

    def test_days_left(self):
        e = L.make_entry("t", "2026-04-07", "d")
        self.assertEqual(L.days_left(e, date(2026, 4, 1)), 6)
        self.assertIn("OVERDUE by 1", L.describe(e, date(2026, 4, 8)))
        self.assertIn("TODAY", L.describe(e, date(2026, 4, 7)))

    def test_ics(self):
        self.add(title="Rent, statement; 2025")
        out = os.path.join(self.dir, "x.ics")
        run("--ledger", self.path, "ics", "--out", out)
        with open(out, encoding="utf-8", newline="") as f:
            ics = f.read()
        self.assertTrue(ics.startswith("BEGIN:VCALENDAR\r\n"))
        self.assertIn("DTSTART;VALUE=DATE:20260407", ics)
        self.assertIn("Rent\\, statement\\; 2025", ics)
        self.assertEqual(ics.count("BEGIN:VEVENT"), 1)

    def test_env_path(self):
        os.environ["PAPERWORK_LEDGER"] = self.path
        try:
            self.assertEqual(L.ledger_path(), self.path)
        finally:
            del os.environ["PAPERWORK_LEDGER"]


if __name__ == "__main__":
    unittest.main()
