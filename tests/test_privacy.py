"""Guards for the privacy promises in the README: no network, no writing document text."""
import glob
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
SCRIPTS = glob.glob(os.path.join(ROOT, "skills", "paperwork-desk", "scripts", "*.py"))
NETWORK = re.compile(r"^\s*(?:import|from)\s+(socket|urllib|http|requests|ftplib|smtplib|ssl|asyncio|subprocess)\b", re.M)


class Privacy(unittest.TestCase):
    def test_no_network_or_subprocess_imports(self):
        self.assertTrue(SCRIPTS)
        for path in SCRIPTS:
            with open(path, encoding="utf-8") as f:
                self.assertIsNone(NETWORK.search(f.read()), path)

    def test_only_ledger_writes_files(self):
        for path in SCRIPTS:
            with open(path, encoding="utf-8") as f:
                src = f.read()
            writes = re.findall(r"open\([^)]*['\"]w['\"]", src)
            if os.path.basename(path) == "ledger.py":
                self.assertEqual(len(writes), 2)  # ledger JSON (atomic temp file) and .ics export
            else:
                self.assertEqual(writes, [], path)

    def test_no_system_files_in_repo(self):
        bad = [p for p in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True)
               if os.path.basename(p) in (".DS_Store", "Thumbs.db", "desktop.ini")]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
