#!/usr/bin/env python3
"""Deterministic deadline math from pack rules. Standard library only, no network.

The model extracts inputs (dates, document type); this script computes the dates.

Example:
  python3 deadlines.py --country de --doctype steuerbescheid --document-date 2026-03-02 --state BE
"""
import argparse
import calendar
import json
import os
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
PACKS = os.path.join(os.path.dirname(HERE), "packs")

RULE_TYPES = {"days", "weeks", "months", "working_days", "fixed_date", "month_notice", "before"}
START_EVENTS = {"receipt", "service", "document_date", "period_end", "stated_date"}
EVENT_LABEL = {
    "receipt": "date of receipt",
    "service": "date of formal service (Zustellung, usually written on the envelope)",
    "document_date": "document date",
    "period_end": "end of the billing period",
    "stated_date": "date stated in the letter",
}


class InputError(ValueError):
    pass


# ---------- calendar helpers ----------

def easter(year):
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def add_months(d, n):
    """Same day number n months later; clamp to the month's last day (BGB 188(2),(3))."""
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year
    m += 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def month_end(y, m):
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return date(y, m, calendar.monthrange(y, m)[1])


class Holidays:
    """Holiday calendar from a pack's holiday file: federal plus one state (optional)."""

    def __init__(self, data, state=None):
        self.rules = list(data.get("federal", []))
        self.years = data.get("years")  # [first, last] for packs that list dated holidays
        self.state = None
        self.warnings = []
        states = data.get("states", {})
        if state:
            st = states.get(state.upper())
            if st is None:
                self.warnings.append(
                    "No verified holiday list for state '%s'. Only weekends and national holidays "
                    "were skipped; a local holiday could make the real deadline one working day "
                    "later, never earlier." % state)
            else:
                self.state = state.upper()
                self.rules += st["holidays"]
        elif states:
            self.warnings.append(
                "State not given: only weekends and national holidays were skipped. A state "
                "holiday could make the real deadline later, never earlier.")
        self._cache = {}

    def names(self, year):
        if year not in self._cache:
            if self.years and not self.years[0] <= year <= self.years[1]:
                self.warnings.append(
                    "The verified holiday list covers %d-%d only; holidays in %d were not skipped, so a "
                    "deadline that year could be one or more working days later, never earlier."
                    % (self.years[0], self.years[1], year))
            out = {}
            for r in self.rules:
                if r["rule"] == "dated":  # one-off date, e.g. a UK bank holiday set by proclamation
                    d = date.fromisoformat(r["date"])
                    if d.year == year:
                        out[d] = r["name"]
                    continue
                # Observed holidays can cross the year line (1 January on a Saturday is observed on
                # 31 December), so look at the neighbouring years too.
                for y in (year - 1, year, year + 1) if r.get("observed") else (year,):
                    d = self._date(r, y)
                    if r.get("observed") and d.weekday() >= 5:
                        obs = d - timedelta(days=1) if d.weekday() == 5 else d + timedelta(days=1)
                        if obs.year == year:
                            out.setdefault(obs, r["name"] + " (observed)")
                    if d.year == year:
                        out[d] = r["name"]
            self._cache[year] = out
        return self._cache[year]

    @staticmethod
    def _date(r, year):
        if r["rule"] == "fixed":
            return date(year, r["month"], r["day"])
        if r["rule"] == "easter":
            return easter(year) + timedelta(days=r["offset"])
        if r["rule"] == "wednesday_before":  # e.g. Buss- und Bettag: Wednesday before 23 Nov
            d = date(year, r["month"], r["day"]) - timedelta(days=1)
            while d.weekday() != 2:
                d -= timedelta(days=1)
            return d
        if r["rule"] == "nth_weekday":  # e.g. third Monday in January; n = -1 for the last one
            if r["n"] > 0:
                d = date(year, r["month"], 1)
                d += timedelta(days=(r["weekday"] - d.weekday()) % 7 + 7 * (r["n"] - 1))
            else:
                d = month_end(year, r["month"])
                d -= timedelta(days=(d.weekday() - r["weekday"]) % 7)
            return d
        raise ValueError("unknown holiday rule %r" % r["rule"])

    def holiday(self, d):
        return self.names(d.year).get(d)


def is_working_day(d, hol, saturday_is_working=False):
    if d.weekday() == 6 or (d.weekday() == 5 and not saturday_is_working):
        return False
    return hol.holiday(d) is None


def why_not_working(d, hol):
    name = hol.holiday(d)
    if name:
        return "%s (%s)" % (name, d.strftime("%A"))
    return d.strftime("%A")


# ---------- pack loading ----------

def load_pack(country):
    pdir = os.path.join(PACKS, country.lower())
    if not os.path.isdir(pdir) or country.startswith("_"):
        raise InputError("No pack for country '%s'. Run in generic mode: no deadlines computed." % country)
    with open(os.path.join(pdir, "pack.json"), encoding="utf-8") as f:
        pack = json.load(f)
    return pdir, pack


def load_doctype(pdir, doctype):
    path = os.path.join(pdir, "doctypes", doctype + ".json")
    if not os.path.isfile(path):
        raise InputError("Unknown document type '%s'. Available: %s" % (doctype, ", ".join(list_doctypes(pdir))))
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def list_doctypes(pdir):
    return sorted(f[:-5] for f in os.listdir(os.path.join(pdir, "doctypes")) if f.endswith(".json"))


def load_holidays(pdir, pack, state):
    with open(os.path.join(pdir, pack["holiday_file"]), encoding="utf-8") as f:
        return Holidays(json.load(f), state)


# ---------- core computation ----------

def _d(s):
    if s is None or isinstance(s, date):
        return s
    try:
        return date.fromisoformat(s)
    except ValueError:
        raise InputError("Bad date %r: use YYYY-MM-DD" % s)


def add_working_days(d, n, hol):
    while n:
        d += timedelta(days=1)
        if is_working_day(d, hol):
            n -= 1
    return d


def start_candidates(dl, inputs, hol):
    """Return (list of (date, explanation)), warnings. Several dates = receipt unknown."""
    warnings = []
    fic = dl.get("fiction")
    if fic:
        base = _d(inputs.get(fic["from"]))
        if base is None:
            raise InputError("'%s' needs the %s." % (dl["label"], EVENT_LABEL[fic["from"]]))
        if "working_days" in fic:
            deemed, step = add_working_days(base, fic["working_days"], hol), "%d working days" % fic["working_days"]
        else:
            deemed, step = base + timedelta(days=fic["days"]), "%d days" % fic["days"]
        expl = "deemed notification on %s (%s %s + %s, %s)" % (
            deemed, EVENT_LABEL[fic["from"]], base, step, fic["legal_basis"])
        actual = _d(inputs.get("receipt"))
        if actual and actual > deemed:
            warnings.append(
                "You received it on %s, after the deemed date %s. By law the later actual date can "
                "count, but the authority may dispute it; the safe deadline below uses the deemed date."
                % (actual, deemed))
        return [(deemed, expl)], warnings

    ev = dl["start_event"]
    exact = _d(inputs.get(ev))
    if exact:
        return [(exact, "%s %s" % (EVENT_LABEL[ev], exact))], warnings
    if ev in ("receipt", "service"):
        lo = _d(inputs.get("receipt_earliest")) or _d(inputs.get("document_date"))
        hi = _d(inputs.get("receipt_latest"))
        if lo is None:
            raise InputError("'%s' needs the %s (or at least the document date)." % (dl["label"], EVENT_LABEL[ev]))
        warnings.append("Exact %s unknown: computed from the earliest possible date %s. Use the "
                        "earliest result as your deadline." % (EVENT_LABEL[ev], lo))
        out = [(lo, "earliest possible %s %s" % (EVENT_LABEL[ev], lo))]
        if hi and hi != lo:
            if hi < lo:
                raise InputError("Latest receipt date is before the earliest one.")
            out.append((hi, "latest possible %s %s" % (EVENT_LABEL[ev], hi)))
        return out, warnings
    raise InputError("'%s' needs the %s." % (dl["label"], EVENT_LABEL[ev]))


def apply_rule(dl, start, inputs, hol, computed):
    rule, n = dl["rule"], dl.get("amount")
    p = dl.get("params", {})
    if rule == "days":
        if p.get("counting") == "beginning_with":  # UK wording: "period of n days beginning with" day 1
            return start + timedelta(days=n - 1), "period of %d days beginning with %s" % (n, start)
        return start + timedelta(days=n), "%d days after %s" % (n, start)
    if rule == "weeks":
        return start + timedelta(weeks=n), "%d week(s) after %s" % (n, start)
    if rule == "months":
        return add_months(start, n), "%d month(s) after %s (same day number; month end if missing)" % (n, start)
    if rule == "working_days":
        return add_working_days(start, n, hol), "%d working days after %s" % (n, start)
    if rule == "fixed_date":
        return start, "fixed date %s" % start
    if rule == "month_notice":
        # Notice valid for month M if received by the k-th working day of M; ends n months after M.
        k = p["karenz_working_days"]
        y, m = start.year, start.month
        while True:
            d, count = date(y, m, 1), 0
            while True:
                if is_working_day(d, hol, p.get("saturday_is_working", False)):
                    count += 1
                    if count == k:
                        break
                d += timedelta(days=1)
            if start <= d:
                break
            y, m = (y, m + 1) if m < 12 else (y + 1, 1)
        extra, note = 0, ""
        ts = _d(inputs.get("tenancy_start"))
        if p.get("extensions"):
            if ts is None:
                raise InputError("'%s' needs the tenancy start date (when you got the keys)." % dl["label"])
            years = (start.year - ts.year) - ((start.month, start.day) < (ts.month, ts.day))
            for ext in p["extensions"]:
                if years >= ext["after_years"]:
                    extra += ext["add_months"]
            note = "; tenancy %d full year(s) at receipt, +%d month(s)" % (years, extra)
        end = month_end(y, m + n + extra)
        return end, ("received %s, on or before working day %d of %s-%02d (%s), so the notice counts for "
                     "that month; ends at the end of month +%d%s") % (
            start, k, y, m, d, n, note)
    if rule == "before":
        ref = computed.get(p["ref"])
        if ref is None:
            raise InputError("'%s' depends on '%s', which could not be computed." % (dl["label"], p["ref"]))
        end = add_months(ref + timedelta(days=1), -n) - timedelta(days=1)
        return end, "%d month(s) before the end date %s (must arrive by then)" % (n, ref)
    raise ValueError("unknown rule type %r" % rule)


def roll(d, dl, hol):
    ro = dl.get("rollover", "none")
    if ro == "none" or ro.get("type") != "next_working_day":
        return d, None
    if is_working_day(d, hol):
        return d, None
    reasons = []
    while not is_working_day(d, hol):
        reasons.append("%s is %s" % (d, why_not_working(d, hol)))
        d += timedelta(days=1)
    return d, "%s, so it moves to the next working day %s (%s)" % ("; ".join(reasons), d, ro["legal_basis"])


def compute(country, doctype, inputs, state=None):
    pdir, pack = load_pack(country)
    doc = load_doctype(pdir, doctype)
    hol = load_holidays(pdir, pack, state)
    computed, results = {}, []
    for dl in doc.get("deadlines", []):
        res = {"name": dl["name"], "label": dl["label"], "legal_basis": dl["legal_basis"],
               "source_url": dl["source_url"], "can_be_extended": dl.get("can_be_extended", False),
               "notes": dl.get("notes", ""), "warnings": []}
        try:
            if dl["rule"] == "before":
                cands, w = [(None, "")], []
            else:
                cands, w = start_candidates(dl, inputs, hol)
            res["warnings"] += w
            outs = []
            for start, expl in cands:
                end, how = apply_rule(dl, start, inputs, hol, computed)
                final, rolled = roll(end, dl, hol)
                steps = [s for s in ("Start: " + expl if expl else "", "Rule: " + how,
                                     "Raw end date: %s" % end, rolled) if s]
                outs.append((final, steps))
            outs.sort(key=lambda t: t[0])
            res["date"] = outs[0][0].isoformat()
            res["how"] = outs[0][1]
            if len(outs) > 1:
                res["latest_date"] = outs[-1][0].isoformat()
            computed[dl["name"]] = outs[0][0]
        except InputError as e:
            res["date"] = None
            res["missing"] = str(e)
        res["warnings"] = list(hol.warnings) + res["warnings"]
        results.append(res)
    return {"country": pack["country"], "doctype": doctype, "doctype_name": doc["name"],
            "state": hol.state, "pack_version": pack["version"], "last_verified": doc["last_verified"],
            "deadlines": results}


def render(out):
    lines = ["%s (%s pack v%s, rules verified %s)" % (
        out["doctype_name"], out["country"], out["pack_version"], out["last_verified"])]
    for r in out["deadlines"]:
        lines.append("")
        if r["date"] is None:
            lines.append("- %s: NOT COMPUTED. %s" % (r["label"], r["missing"]))
            continue
        extra = " (latest possible: %s)" % r["latest_date"] if r.get("latest_date") else ""
        lines.append("- %s: %s%s" % (r["label"], r["date"], extra))
        lines += ["    " + s for s in r["how"]]
        lines.append("    Legal basis: %s  Source: %s" % (r["legal_basis"], r["source_url"]))
        if r["notes"]:
            lines.append("    Note: " + r["notes"])
        lines += ["    Warning: " + w for w in r["warnings"]]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--country", default="de")
    ap.add_argument("--doctype")
    ap.add_argument("--list-doctypes", action="store_true")
    ap.add_argument("--state", help="sub-national code for holidays, e.g. BE")
    for ev in ("document-date", "receipt", "receipt-earliest", "receipt-latest", "service",
               "period-end", "stated-date", "tenancy-start"):
        ap.add_argument("--" + ev)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.list_doctypes:
            pdir, _ = load_pack(a.country)
            print("\n".join(list_doctypes(pdir)))
            return 0
        if not a.doctype:
            ap.error("--doctype is required")
        inputs = {k: getattr(a, k) for k in ("document_date", "receipt", "receipt_earliest", "receipt_latest",
                                             "service", "period_end", "stated_date", "tenancy_start")
                  if getattr(a, k)}
        out = compute(a.country, a.doctype, inputs, a.state)
    except InputError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2, ensure_ascii=False) if a.json else render(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
