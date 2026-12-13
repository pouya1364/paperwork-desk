#!/usr/bin/env python3
"""Generate plugins/paperwork-desk-lite (the directory edition: Markdown, JSON and the icon only)
from the full edition in plugins/paperwork-desk plus the overlay files in tools/lite/.

  python3 tools/build_lite.py           # rebuild the folder
  python3 tools/build_lite.py --check   # exit 1 if the committed folder is out of date
"""
import filecmp
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, "plugins", "paperwork-desk")
FULL_SKILL = os.path.join(FULL, "skills", "paperwork-desk")
OVERLAY = os.path.join(ROOT, "tools", "lite")
LITE = os.path.join(ROOT, "plugins", "paperwork-desk-lite")
REFERENCES = ["explain-style.md", "draft-style.md", "unverified.md"]
EXAMPLES = ["steuerbescheid", "bussgeldbescheid", "kuendigung_vermieter"]  # synthetic letters for reviewers


def doctype_index(packs_dir):
    lines = []
    for cc in sorted(d for d in os.listdir(packs_dir) if not d.startswith("_")):
        ddir = os.path.join(packs_dir, cc, "doctypes")
        for fn in sorted(os.listdir(ddir)):
            with open(os.path.join(ddir, fn), encoding="utf-8") as f:
                doc = json.load(f)
            phrases = ", ".join(doc["recognize"]["phrases"][:4])
            lines.append("- `%s/%s`: %s. Look for: %s." % (cc, doc["id"], doc["name"], phrases))
    return "\n".join(lines)


URL_KEYS = {"source_url", "url"}  # the directory refuses web addresses in plugin files


def strip_urls(node):
    if isinstance(node, dict):
        return {k: strip_urls(v) for k, v in node.items() if k not in URL_KEYS}
    if isinstance(node, list):
        return [strip_urls(v) for v in node]
    return node


def build(out):
    if os.path.exists(out):
        shutil.rmtree(out)
    skill = os.path.join(out, "skills", "paperwork-desk-lite")
    os.makedirs(os.path.join(out, ".claude-plugin"))
    os.makedirs(os.path.join(skill, "references"))
    shutil.copy(os.path.join(OVERLAY, "plugin.json"), os.path.join(out, ".claude-plugin", "plugin.json"))
    shutil.copy(os.path.join(FULL, ".claude-plugin", "icon.png"), os.path.join(out, ".claude-plugin", "icon.png"))
    shutil.copy(os.path.join(FULL, "LICENSE"), os.path.join(out, "LICENSE"))
    for fn in ("README.md", "PRIVACY.md"):
        shutil.copy(os.path.join(OVERLAY, fn), os.path.join(out, fn))
    os.makedirs(os.path.join(out, "examples"))
    for name in EXAMPLES:
        with open(os.path.join(ROOT, "tests", "fixtures", "de_%s.txt" % name), encoding="utf-8") as f:
            letter = f.read()
        with open(os.path.join(out, "examples", name + ".md"), "w", encoding="utf-8") as f:
            quoted = "\n".join(("> " + l).rstrip() for l in letter.rstrip("\n").split("\n"))
            f.write("Sample letter, invented names and numbers.\n\n%s\n" % quoted)
    for fn in REFERENCES:
        shutil.copy(os.path.join(FULL_SKILL, "references", fn), os.path.join(skill, "references", fn))
    shutil.copytree(os.path.join(FULL_SKILL, "packs"), os.path.join(skill, "packs"),
                    ignore=shutil.ignore_patterns("_template", "*.py", "__pycache__", ".DS_Store", "sources.md"))
    for d, _, fs in os.walk(os.path.join(skill, "packs")):
        for fn in fs:
            if fn.endswith(".json"):
                p = os.path.join(d, fn)
                with open(p, encoding="utf-8") as f:
                    doc = strip_urls(json.load(f))
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(doc, f, ensure_ascii=False, indent=2)
                    f.write("\n")
    with open(os.path.join(OVERLAY, "SKILL.md"), encoding="utf-8") as f:
        text = f.read().replace("{{DOCTYPES}}", doctype_index(os.path.join(skill, "packs")))
    with open(os.path.join(skill, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(text)


def same_tree(a, b):
    cmp = filecmp.dircmp(a, b)
    if cmp.left_only or cmp.right_only or cmp.funny_files:
        return False
    _, mismatch, errors = filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)
    return not mismatch and not errors and all(same_tree(os.path.join(a, d), os.path.join(b, d)) for d in cmp.common_dirs)


def main(argv):
    if "--check" in argv:
        tmp = os.path.join(tempfile.mkdtemp(), "lite")
        build(tmp)
        ok = os.path.isdir(LITE) and same_tree(tmp, LITE)
        print("lite edition is up to date" if ok else "lite edition is OUT OF DATE: run python3 tools/build_lite.py")
        return 0 if ok else 1
    build(LITE)
    print("built %s" % LITE)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
