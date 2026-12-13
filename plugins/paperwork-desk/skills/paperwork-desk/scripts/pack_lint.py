#!/usr/bin/env python3
"""Validate country packs: required fields, sources, rule types, templates, staleness. No network.

  python3 pack_lint.py            # lint every pack (folders starting with _ are skipped)
  python3 pack_lint.py de         # lint one pack
Exit code 1 if any error. Warnings do not fail.
"""
import argparse
import json
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from deadlines import PACKS, RULE_TYPES, START_EVENTS  # noqa: E402

PACK_FIELDS = ["country", "languages", "version", "last_verified", "maintainers", "currency", "date_format",
               "holiday_file", "weekend_rule", "deadline_rollover", "free_help", "disclaimer_key"]
DOC_FIELDS = ["id", "name", "recognize", "languages_seen", "what_it_is", "what_it_wants",
              "typical_consequences_of_ignoring", "deadlines", "check_list", "common_errors",
              "documents_to_request", "documents_to_send", "reply_options", "refer_to", "risk_flags",
              "last_verified", "verified_by"]
AMOUNT_RULES = {"days", "weeks", "months", "working_days", "month_notice", "before"}
HOLIDAY_RULES = {"fixed", "easter", "wednesday_before", "dated", "nth_weekday"}
ERROR_DAYS, WARN_DAYS = 365, 274  # 12 and 9 months


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, where, msg):
        self.errors.append("%s: %s" % (where, msg))

    def warn(self, where, msg):
        self.warnings.append("%s: %s" % (where, msg))


def check_https(rep, where, url):
    if not isinstance(url, str) or not url.startswith("https://"):
        rep.err(where, "source_url missing or not https: %r" % (url,))


def check_age(rep, where, value, today):
    try:
        age = (today - date.fromisoformat(value)).days
    except (TypeError, ValueError):
        rep.err(where, "last_verified missing or not YYYY-MM-DD: %r" % (value,))
        return
    if age < 0:
        rep.err(where, "last_verified is in the future: %s" % value)
    elif age > ERROR_DAYS:
        rep.err(where, "last_verified %s is older than 12 months: re-verify" % value)
    elif age > WARN_DAYS:
        rep.warn(where, "last_verified %s is older than 9 months: re-verify soon" % value)


def load_json(rep, path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        rep.err(os.path.basename(path), "cannot read JSON: %s" % e)
        return None


def lint_deadline(rep, where, dl, earlier):
    for k in ("name", "label", "rule", "legal_basis"):
        if not dl.get(k):
            rep.err(where, "deadline missing %s" % k)
    check_https(rep, where, dl.get("source_url"))
    rule = dl.get("rule")
    if rule not in RULE_TYPES:
        rep.err(where, "unknown rule type %r (allowed: %s)" % (rule, ", ".join(sorted(RULE_TYPES))))
    if rule in AMOUNT_RULES and not isinstance(dl.get("amount"), int):
        rep.err(where, "rule %s needs an integer amount" % rule)
    if rule == "before":
        if dl.get("params", {}).get("ref") not in earlier:
            rep.err(where, "rule 'before' must reference an earlier deadline name in params.ref")
    elif dl.get("start_event") not in START_EVENTS:
        rep.err(where, "unknown start_event %r (allowed: %s)" % (dl.get("start_event"), ", ".join(sorted(START_EVENTS))))
    if rule == "month_notice" and not isinstance(dl.get("params", {}).get("karenz_working_days"), int):
        rep.err(where, "month_notice needs params.karenz_working_days")
    fic = dl.get("fiction")
    if fic is not None:
        steps = fic.get("days", fic.get("working_days"))
        if fic.get("from") not in START_EVENTS or not isinstance(steps, int) or not fic.get("legal_basis"):
            rep.err(where, "fiction needs from, days (or working_days) and legal_basis")
        check_https(rep, where + " fiction", fic.get("source_url"))
    ro = dl.get("rollover")
    if ro != "none":
        if not isinstance(ro, dict) or ro.get("type") != "next_working_day" or not ro.get("legal_basis"):
            rep.err(where, "rollover must be \"none\" or {type: next_working_day, legal_basis, source_url}")
        else:
            check_https(rep, where + " rollover", ro.get("source_url"))
    if "can_be_extended" not in dl:
        rep.warn(where, "can_be_extended not set")


def lint_pack(pdir, today=None):
    today = today or date.today()
    rep = Report()
    cc = os.path.basename(pdir.rstrip("/"))
    pack = load_json(rep, os.path.join(pdir, "pack.json"))
    if pack is None:
        return rep
    for k in PACK_FIELDS:
        if k not in pack or pack[k] in ("", [], None):
            rep.err("pack.json", "missing %s" % k)
    check_age(rep, "pack.json", pack.get("last_verified"), today)
    key = pack.get("disclaimer_key")
    dpath = os.path.join(pdir, "%s.md" % key) if key else None
    if not dpath or not os.path.isfile(dpath) or os.path.getsize(dpath) < 50:
        rep.err("pack.json", "disclaimer file %s.md missing or empty" % key)
    help_ids = set()
    for h in pack.get("free_help", []):
        help_ids.add(h.get("id"))
        if not h.get("id") or not h.get("name"):
            rep.err("pack.json free_help", "entry needs id and name")
        check_https(rep, "pack.json free_help %s" % h.get("id"), h.get("url"))

    hol = load_json(rep, os.path.join(pdir, pack.get("holiday_file", "holidays.json")))
    if hol is not None:
        check_age(rep, "holidays", hol.get("last_verified"), today)
        groups = [("federal", hol.get("federal", []), hol.get("federal", [{}])[0] if hol.get("federal") else {})]
        for code, st in hol.get("states", {}).items():
            check_https(rep, "holidays %s" % code, st.get("source_url"))
            check_age(rep, "holidays %s" % code, st.get("last_verified"), today)
            groups.append((code, st.get("holidays", []), st))
        for code, rules, _ in groups:
            for r in rules:
                if r.get("rule") not in HOLIDAY_RULES:
                    rep.err("holidays %s" % code, "unknown holiday rule %r" % r.get("rule"))
        for r in hol.get("federal", []):
            check_https(rep, "holidays federal %s" % r.get("name"), r.get("source_url"))

    ddir = os.path.join(pdir, "doctypes")
    files = sorted(f for f in os.listdir(ddir) if f.endswith(".json")) if os.path.isdir(ddir) else []
    if not files:
        rep.err(cc, "no doctypes")
    for fn in files:
        doc = load_json(rep, os.path.join(ddir, fn))
        if doc is None:
            continue
        where = "doctypes/" + fn
        for k in DOC_FIELDS:
            if k not in doc:
                rep.err(where, "missing %s" % k)
        if doc.get("id") != fn[:-5]:
            rep.err(where, "id %r does not match file name" % doc.get("id"))
        check_age(rep, where, doc.get("last_verified"), today)
        names = []
        for dl in doc.get("deadlines", []):
            lint_deadline(rep, "%s deadline %s" % (where, dl.get("name")), dl, names)
            names.append(dl.get("name"))
        if len(set(names)) != len(names):
            rep.err(where, "duplicate deadline names")
        for opt in doc.get("reply_options", []):
            t = opt.get("template")
            if not t or not os.path.isfile(os.path.join(pdir, "templates", t + ".md")):
                rep.err(where, "reply option %r: template %r missing" % (opt.get("id"), t))
        for ref in doc.get("refer_to", []):
            if ref not in help_ids:
                rep.err(where, "refer_to %r not in free_help" % ref)
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("packs", nargs="*", help="country codes or pack directories")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD) for staleness checks")
    a = ap.parse_args(argv)
    today = date.fromisoformat(a.today) if a.today else None
    targets = a.packs or sorted(d for d in os.listdir(PACKS)
                                if not d.startswith("_") and os.path.isdir(os.path.join(PACKS, d)))
    failed = False
    for t in targets:
        pdir = t if os.path.isdir(t) else os.path.join(PACKS, t)
        rep = lint_pack(pdir, today)
        for w in rep.warnings:
            print("WARN  %s: %s" % (t, w))
        for e in rep.errors:
            print("ERROR %s: %s" % (t, e))
        print("%s: %s (%d error(s), %d warning(s))" % (
            t, "FAIL" if rep.errors else "OK", len(rep.errors), len(rep.warnings)))
        failed |= bool(rep.errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
