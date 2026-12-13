"""Guards for the privacy promises in the README: no network, no subprocesses, no writing document text."""
import ast
import glob
import os
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
SCRIPTS = glob.glob(os.path.join(ROOT, "plugins", "paperwork-desk", "skills", "paperwork-desk", "scripts", "**", "*.py"), recursive=True)
BANNED_MODULES = {"socket", "urllib", "http", "requests", "ftplib", "smtplib", "ssl", "asyncio", "subprocess",
                  "webbrowser", "xmlrpc", "telnetlib", "importlib", "ctypes", "multiprocessing"}
BANNED_CALLS = {"__import__", "eval", "exec"}
BANNED_OS = {"system", "popen", "fork", "execv", "execve", "execl", "execlp", "execvp", "spawnl", "spawnv",
             "startfile"}


def problems(src):
    """Return (forbidden constructs, write calls) found in Python source."""
    bad, writes = [], []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            bad += [a.name for a in node.names if a.name.split(".")[0] in BANNED_MODULES]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in BANNED_MODULES:
            bad.append(node.module)
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in BANNED_CALLS:
                bad.append(f.id)
            if isinstance(f, ast.Attribute):
                if f.attr in BANNED_OS and isinstance(f.value, ast.Name) and f.value.id == "os":
                    bad.append("os." + f.attr)
                if f.attr in ("write_text", "write_bytes"):
                    writes.append(f.attr)
            name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
            if name == "open":
                mode = node.args[1] if len(node.args) > 1 else next(
                    (k.value for k in node.keywords if k.arg == "mode"), None)
                if mode is not None and not (isinstance(mode, ast.Constant) and set(str(mode.value)) <= set("rbt")):
                    writes.append(ast.unparse(mode) if hasattr(ast, "unparse") else "mode")
    return bad, writes


class Privacy(unittest.TestCase):
    def test_no_network_subprocess_or_dynamic_code(self):
        self.assertTrue(SCRIPTS)
        for path in SCRIPTS:
            with open(path, encoding="utf-8") as f:
                self.assertEqual(problems(f.read())[0], [], path)

    def test_only_ledger_writes_files(self):
        for path in SCRIPTS:
            with open(path, encoding="utf-8") as f:
                writes = problems(f.read())[1]
            if os.path.basename(path) == "ledger.py":
                self.assertEqual(len(writes), 2, writes)  # ledger JSON (atomic temp file) and .ics export
            else:
                self.assertEqual(writes, [], path)

    def test_checker_catches_known_bad_code(self):
        for bad in ("import os, socket", "from urllib.request import urlopen", "__import__('http')",
                    "import os\nos.system('curl x')", "exec('x')", "import importlib"):
            self.assertTrue(problems(bad)[0], bad)
        for bad in ("open(p, 'a')", "open(p, 'wb')", "open(p, mode='w')", "Path(p).write_text(t)",
                    "open(p, 'x')", "open(p, 'r+')", "open(p, m)"):
            self.assertTrue(problems(bad)[1], bad)
        for ok in ("open(p, encoding='utf-8')", "open('pack.json')", "open(p, 'rb')", "re.compile('x')"):
            self.assertEqual(problems(ok), ([], []), ok)

    def test_no_system_files_in_repo(self):
        bad = [p for p in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True)
               if os.path.basename(p) in (".DS_Store", "Thumbs.db", "desktop.ini")]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
