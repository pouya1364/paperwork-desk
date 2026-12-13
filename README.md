# Paperwork Desk

![Paperwork Desk icon](icon.png)

A Claude plugin that helps you understand and act on official, financial and contractual paperwork: tax notices, benefit decisions, fines, court payment orders, service charge statements, a landlord's notice, debt collection letters.

Attach or paste a letter and the skill will:

1. Identify the country, document type, sender, document date and date of receipt (and ask if one is unknown).
2. Explain in plain language what it says and what it wants from you.
3. Extract amounts, dates and obligations.
4. Compute deadlines **with a script, not by guessing**, citing the legal basis and an official source link.
5. List what to check, what to request and what to send.
6. Draft a reply or objection from a template for you to review, sign and send yourself.
7. Add the deadline to a local ledger and export it as an `.ics` calendar file, if you want.

It explains and prepares. **It does not give legal, tax, medical or financial advice, and it never sends anything.**

## Supported countries and document types

| Country | Pack version | Document types |
|---|---|---|
| Germany (`de`) | 1.0.0, rules verified 2026-12-13 | Steuerbescheid (tax assessment), Bescheid from Krankenkasse / Jobcenter / Rentenversicherung (social law), Bußgeldbescheid (fine), Mahnbescheid (court payment order), Vollstreckungsbescheid (enforcement order), Betriebskostenabrechnung (service charges), Kündigung by the landlord, Mahnung / Inkasso (payment reminder, debt collection) |
| Any other country | generic mode | Explanation, extraction and questions to ask. No deadlines are computed, and the skill says so. |

German public holidays are verified for **Berlin** plus the national holiday on 3 October. For other states the script skips weekends and 3 October only and prints a warning. A missing state holiday can only make the computed date earlier than the real deadline, never later.

## Privacy and data handling

- **Everything runs locally.** The scripts (`redact.py`, `deadlines.py`, `ledger.py`, `pack_lint.py`) use the Python standard library only and make **no network calls**. The plugin sends nothing anywhere and fetches nothing.
- Your document is processed only inside your own Claude session.
- **Redaction:** before quoting, drafting or saving anything, the skill masks IBANs (mod-97 check), card numbers (Luhn check), German tax IDs (checksum), tax numbers, social insurance and health insurance numbers, Jobcenter case numbers, US SSNs, passport or ID card numbers (after a keyword), phone numbers and email addresses. The mapping from placeholder to original stays in memory only. Note: once you attach a document, Claude has already seen it; redaction protects what gets repeated, drafted, stored or exported.
- **The original document is never written to disk** by the plugin.
- **The ledger** stores only a short title (max 80 characters), country, document type, sender category, document date, deadline name and date, amount category and status. Never document text. It is a JSON file in a folder you choose (`--ledger PATH` or the `PAPERWORK_LEDGER` variable; default `./paperwork-desk-ledger.json`). On claude.ai the sandbox is per conversation, so download the ledger or the `.ics` file if you want to keep it.

## Install

In Claude Code:

```
/plugin marketplace add pouya1364/paperwork-desk
/plugin install paperwork-desk@paperwork-desk
```

Or load a local copy for testing with `claude --plugin-dir ./paperwork-desk`. The skill lives in `skills/paperwork-desk/` and can also be zipped and uploaded as a custom skill on claude.ai (needs code execution enabled for the scripts). Requires Python 3.9 or later; nothing to install.

## How it computes deadlines

Each document type in a pack lists its deadlines: the start event (receipt, formal service, document date, end of billing period), the rule (days, weeks, months, working days, fixed date, month-based notice period, "N months before"), any deemed-receipt rule (for example the 4th day after posting under § 122 AO), and how a deadline that ends on a weekend or holiday moves. Every rule carries its legal basis and an official source URL. `deadlines.py` applies the rules and prints exactly how it got each date. When the date of receipt is unknown, it computes the earliest and latest possible deadline and tells you to use the earliest.

Try it:

```
python3 skills/paperwork-desk/scripts/deadlines.py --country de --doctype steuerbescheid --document-date 2026-03-02 --state BE
```

## Add a country

Copy `skills/paperwork-desk/packs/_template/` to `packs/<country code>/`, fill in `pack.json`, `holidays.json`, the disclaimer and one JSON file per document type, verify every rule against an official source, add golden tests, and run `python3 skills/paperwork-desk/scripts/pack_lint.py <cc>`. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Limitations

- **Not advice.** General information applied to the dates you provide. It does not judge whether you are right, whether you owe money, or what you should decide. For court papers, eviction, enforcement, criminal matters or large sums, get professional help; the skill names free and low-cost advice services.
- **Check the dates on the document itself:** the delivery date on the envelope, the date of the letter, the Rechtsbehelfsbelehrung. Wrong inputs give wrong deadlines.
- **Rules change.** Each pack has a `last_verified` date; the linter fails a pack whose rules were not re-verified within 12 months. Known gaps are listed in `skills/paperwork-desk/references/unverified.md`.
- Some edge cases are computed on the safe (earlier) side and say so, for example deemed receipt falling on a weekend.

## Development

```
python3 -m unittest discover -s tests            # all tests
python3 skills/paperwork-desk/scripts/pack_lint.py
claude plugin validate .
```

Test fixtures are synthetic letters only. Never commit a real document.

## License

MIT, see [LICENSE](LICENSE).
