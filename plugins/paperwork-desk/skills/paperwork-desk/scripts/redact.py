#!/usr/bin/env python3
"""Mask personal identifiers in document text before analysis. Standard library only, no network.

Reads text from a file argument or stdin, prints the redacted text to stdout.
The placeholder-to-original mapping stays in memory and is never written anywhere.

  python3 redact.py letter.txt
  python3 redact.py --skip phone,email < letter.txt
  python3 redact.py --list

Categories: iban, card, tax_id_de, tax_number_de, svnr_de, bg_number_de, kvnr_de, bsn_nl, nino_uk, utr_uk, itin_us, ein_us, ssn_us, id_document, phone, email.
"""
import argparse
import re
import sys


def iban_ok(s):
    s = re.sub(r"\s", "", s).upper()
    if not 15 <= len(s) <= 34:
        return False
    n = "".join(str(int(c, 36)) for c in s[4:] + s[:4])
    return int(n) % 97 == 1


def luhn_ok(s):
    digits = [int(c) for c in re.sub(r"\D", "", s)]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def tax_id_de_ok(s):
    """German Steuer-ID: 11 digits, first not 0, check digit ISO 7064 MOD 11,10."""
    d = re.sub(r"\D", "", s)
    if len(d) != 11 or d[0] == "0":
        return False
    product = 10
    for c in d[:10]:
        total = (int(c) + product) % 10 or 10
        product = (total * 2) % 11
    check = 11 - product
    return (0 if check == 10 else check) == int(d[10])


def bsn_nl_ok(s):
    """Dutch citizen service number: 9 digits passing the eleven test (weights 9..2, last digit -1)."""
    d = [int(c) for c in re.sub(r"\D", "", s)]
    if len(d) != 9 or not any(d):
        return False
    return (sum(w * x for w, x in zip(range(9, 1, -1), d)) - d[8]) % 11 == 0


# (category, compiled regex, optional validator). Order matters: specific before generic.
PATTERNS = [
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), None),
    ("iban", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,4})?\b"), iban_ok),
    ("card", re.compile(r"\b\d(?:[ -]?\d){12,18}\b"), luhn_ok),
    ("tax_id_de", re.compile(r"\b\d{2} ?\d{3} ?\d{3} ?\d{3}\b"), tax_id_de_ok),
    ("tax_number_de", re.compile(r"\b\d{2,3}/\d{3,4}/\d{4,5}\b"), None),
    ("svnr_de", re.compile(r"\b\d{2} ?\d{6} ?[A-Z] ?\d{3}\b"), None),
    ("bg_number_de", re.compile(r"\b\d{5}//\d{7}\b"), None),  # Jobcenter Bedarfsgemeinschaft number
    ("kvnr_de", re.compile(r"\b[A-Z]\d{9}\b"), None),
    # Also catches the BSN at the start of a Dutch tax assessment number (1234.56.789.H.01).
    ("bsn_nl", re.compile(r"\b\d{4}[ .]?\d{2}[ .]?\d{3}\b"), bsn_nl_ok),
    # UK National Insurance number: 2 letters, 6 digits, suffix A-D; prefixes are not validated (mask more, not less).
    ("nino_uk", re.compile(r"\b[A-Z]{2} ?\d{2} ?\d{2} ?\d{2} ?[A-D]\b"), None),
    # UK Unique Taxpayer Reference: 10 digits, often written 5 + 5.
    ("utr_uk", re.compile(r"\b\d{5} ?\d{5}\b"), None),
    # US ITIN (starts with 9, which the SSN pattern excludes) and employer identification number.
    ("itin_us", re.compile(r"\b9\d{2}-\d{2}-\d{4}\b"), None),
    ("ein_us", re.compile(r"\b\d{2}-\d{7}\b"), None),
    ("ssn_us", re.compile(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"), None),
    # Passport / ID card numbers look like ordinary codes, so only mask them after a keyword.
    ("id_document", re.compile(
        r"(?i)\b(?:ausweis|ausweisnummer|personalausweis|reisepass|passnummer|pass-nr\.?|passport|"
        r"passport no\.?|id card|id no\.?|dokumentennummer)[:\s]{1,3}(?P<v>[A-Z0-9]{8,10})\b"), None),
    ("phone", re.compile(r"(?<![\w/])(?:\+\d{1,3}[ \-/]?|\b0)(?:\(?\d{2,5}\)?[ \-/]?)\d{3,}(?:[ \-]?\d{2,})*\b"),
     lambda s: 8 <= len(re.sub(r"\D", "", s)) <= 15),
]
CATEGORIES = [p[0] for p in PATTERNS]


def redact(text, skip=()):
    """Return (redacted_text, mapping). mapping: placeholder -> original. Keep it in memory only."""
    mapping, seen, counters = {}, {}, {}
    for cat, rx, ok in PATTERNS:
        if cat in skip:
            continue

        def sub(m, cat=cat, ok=ok):
            whole = m.group(0)
            s = m.groupdict().get("v") or whole  # patterns with a keyword mask only group "v"
            if "[" in s or (ok and not ok(s)):
                return whole
            if s not in seen:
                counters[cat] = counters.get(cat, 0) + 1
                ph = "[%s_%d]" % (cat.upper(), counters[cat])
                seen[s] = ph
                mapping[ph] = s
            return whole.replace(s, seen[s])

        text = rx.sub(sub, text)
    return text, mapping


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--skip", default="", help="comma-separated categories to leave unmasked")
    ap.add_argument("--list", action="store_true", help="list categories")
    ap.add_argument("--summary", action="store_true", help="also print counts per category to stderr")
    a = ap.parse_args(argv)
    if a.list:
        print("\n".join(CATEGORIES))
        return 0
    skip = {s.strip() for s in a.skip.split(",") if s.strip()}
    unknown = skip - set(CATEGORIES)
    if unknown:
        ap.error("unknown categories: %s" % ", ".join(sorted(unknown)))
    if a.file:
        with open(a.file, encoding="utf-8") as f:
            text = f.read()
    else:
        text = sys.stdin.read()
    out, mapping = redact(text, skip)
    sys.stdout.write(out)
    if a.summary:
        counts = {}
        for ph in mapping:
            cat = ph[1:].rsplit("_", 1)[0]
            counts[cat] = counts.get(cat, 0) + 1
        print("\nredacted: %s" % (", ".join("%s=%d" % kv for kv in sorted(counts.items())) or "nothing"),
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
