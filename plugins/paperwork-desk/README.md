# Paperwork Desk

A Claude plugin that helps you understand official, financial and contractual paperwork: tax notices, benefit decisions, fines, court payment orders, service charge statements, a landlord's notice, debt collection letters.

Attach or paste a letter and the skill will:

1. Identify the country, document type, sender, document date and date of receipt (and ask if one is unknown).
2. Explain in plain language what it says and what it wants from you.
3. Extract amounts, dates and obligations.
4. Compute deadlines **with a script, not by guessing**, citing the legal basis and an official source link.
5. List what people commonly check in this kind of letter, what can be requested and what is usually sent. For an itemised statement (for example a Betriebskostenabrechnung), the `line-item-reviewer` agent goes through it line by line: it recomputes each share, the total and the balance, and matches each line to the pack's checks or marks it "not covered by the pack".
6. Show the reply options the law provides and a **blank** reply template (in the local language, with English explanation), and explain its parts. You fill it in yourself or with an adviser; the skill does not write your reply.
7. On request, add the deadline to a local ledger and export it as an `.ics` calendar file.

A code-free edition for the Claude plugin directory, Paperwork Desk Lite, is built from the same rules; it shows deadline rules but does not compute dates.

It explains and informs, and it tells you its explanation was produced with AI. **It does not give legal, tax, medical or financial advice, does not prepare documents for you to sign or file, and never sends anything.**

## Supported countries and document types

| Country | Pack version | Document types |
|---|---|---|
| Germany (`de`) | 1.3.0, rules verified 2026-12-13 (service charges 2026-12-23) | Steuerbescheid (tax assessment), Bescheid from Krankenkasse / Jobcenter / Rentenversicherung (social law), Bußgeldbescheid (fine), Mahnbescheid (court payment order), Vollstreckungsbescheid (enforcement order), Betriebskostenabrechnung (service charges), Kündigung by the landlord, Mahnung / Inkasso (payment reminder, debt collection) |
| Netherlands (`nl`) | 1.0.0, rules verified 2026-12-13 | Aanslag from the Belastingdienst (tax assessment), CJIB traffic fine (Wet Mulder), Dienst Toeslagen decision (allowances), decision of UWV / SVB / gemeente / DUO (bezwaar), aanmaning / incasso (payment reminder, debt collection, the 14-day letter), dagvaarding before the kantonrechter (court summons) |
| UK: England and Wales (`uk`) | 1.0.0, rules verified 2026-12-13 | HMRC late filing penalty (appeal), DWP decision on Universal Credit / Personal Independence Payment / ESA / JSA (mandatory reconsideration), council penalty charge notice (parking, bus lane, moving traffic), private parking charge (notice to keeper), council tax reminder, debt Letter of Claim (Pre-Action Protocol), county court money claim, landlord possession notice (explained, no dates) |
| USA: federal letters (`us`) | 1.0.0, rules verified 2026-12-13 | IRS notice of deficiency (Tax Court petition), IRS CP2000 (proposed changes), IRS balance due (CP14), Social Security / SSI decision (reconsideration, continued benefits), debt collector validation notice (Regulation F) |
| Any other country | generic mode | Explanation, extraction and questions to ask. No deadlines are computed, and the skill says so. |

German public holidays are verified for **Berlin** plus the national holiday on 3 October. For other states the script skips weekends and 3 October only and prints a warning. A missing state holiday can only make the computed date earlier than the real deadline, never later. Dutch holidays are national (Algemene termijnenwet), so no region is needed.

## Privacy and data handling

Full text: [PRIVACY.md](PRIVACY.md).


- **Everything runs locally.** The scripts (`redact.py`, `deadlines.py`, `ledger.py`, `pack_lint.py`) use the Python standard library only and make **no network calls**. The plugin sends nothing anywhere and fetches nothing.
- Your document is processed only inside your own Claude session.
- **Redaction:** before quoting or saving anything, the skill masks IBANs (mod-97 check), card numbers (Luhn check), German tax IDs (checksum), Dutch citizen service numbers (BSN, eleven test), UK National Insurance numbers and UTRs, US ITINs and EINs, tax numbers, social insurance and health insurance numbers, Jobcenter case numbers, US SSNs, passport or ID card numbers (after a keyword), phone numbers and email addresses. The mapping from placeholder to original stays in memory only. Note: once you attach a document, Claude has already seen it; redaction protects what gets repeated, stored or exported.
- **The original document is never written to disk** by the plugin.
- **The ledger** stores only a short title (max 80 characters), country, document type, sender category, document date, deadline name and date, amount category and status. Never document text. It is a JSON file in a folder you choose (`--ledger PATH` or the `PAPERWORK_LEDGER` variable; default `./paperwork-desk-ledger.json`). On claude.ai the sandbox is per conversation, so download the ledger or the `.ics` file if you want to keep it.

## Install

In Claude Code:

```
/plugin marketplace add pouya1364/paperwork-desk
/plugin install paperwork-desk@paperwork-desk
```

Or load a local copy for testing with `claude --plugin-dir ./plugins/paperwork-desk`. The skill lives in `skills/paperwork-desk/` and can also be zipped and uploaded as a custom skill on claude.ai (needs code execution enabled for the scripts). Requires Python 3.9 or later; nothing to install.

## How it computes deadlines

Each document type in a pack lists its deadlines: the start event (receipt, formal service, document date, end of billing period), the rule (days, weeks, months, working days, fixed date, month-based notice period, "N months before"), any deemed-receipt rule (for example the 4th day after posting under § 122 AO), and how a deadline that ends on a weekend or holiday moves. Every rule carries its legal basis and an official source URL. `deadlines.py` applies the rules and prints exactly how it got each date. When the date of receipt is unknown, it computes the earliest and latest possible deadline and tells you to use the earliest.

Try it:

```
python3 plugins/paperwork-desk/skills/paperwork-desk/scripts/deadlines.py --country de --doctype steuerbescheid --document-date 2026-03-02 --state BE
```

## Add a country

Copy `plugins/paperwork-desk/skills/paperwork-desk/packs/_template/` to `packs/<country code>/`, fill in `pack.json`, `holidays.json`, the disclaimer and one JSON file per document type, verify every rule against an official source, add golden tests, and run `python3 plugins/paperwork-desk/skills/paperwork-desk/scripts/pack_lint.py <cc>`. See [CONTRIBUTING.md](https://github.com/pouya1364/paperwork-desk/blob/main/CONTRIBUTING.md).

## Example prompts

The repository's `tests/fixtures/` folder (https://github.com/pouya1364/paperwork-desk/tree/main/tests/fixtures) holds synthetic German, Dutch, UK and US letters (invented names and numbers) you can attach to try these:

1. Attach `de_steuerbescheid.txt`: "I live in Berlin and got this letter on 05.03.2026. What does it mean and what is my deadline?" → explanation, Einspruch deadline Tuesday 07.04.2026 with § 355 / § 122 / § 108 AO and source link.
2. Attach `de_bussgeldbescheid.txt`: "What happens if I ignore this? How would I object?" → explanation, Einspruch deadline Monday 28.12.2026 (two weeks from service, moved past Christmas and the weekend), the blank Einspruch template with its parts explained.
3. Attach `de_kuendigung_vermieter.txt`: "My landlord gave me notice. When do I have to move out and by when can I object?" → earliest end of tenancy 30.06.2026, hardship objection by 30.04.2026, and a clear pointer to the Mieterverein.
4. Attach `de_betriebskostenabrechnung.txt`: "Track the deadline for objecting to this in a ledger in this folder." → objection deadline 09.03.2026 added to the local ledger; `.ics` export on request.
5. Attach `nl_cjib_verkeersboete.txt`: "Can I still appeal this fine?" → appeal to the officier van justitie by Tuesday 28.04.2026 (six weeks, moved past Koningsdag), the payment date printed on the decision, and the blank appeal template.
6. Attach `uk_county_court_claim.txt`: "I got this from the court. What do I need to do and by when?" → a stop-and-get-help warning, the response deadline Tuesday 30.03.2027 (deemed service on the second business day after issue, 14 days, moved past Easter Monday, CPR 6.14, 10.3, 2.8(5)), the 28-day defence date after an acknowledgment of service, and Citizens Advice and MoneyHelper.
7. Paste a letter from a country without a pack: "What does this mean?" → generic mode: explanation and questions to ask, with a clear note that no deadline was computed.

## For reviewers

No account or credentials are needed. The sample data are the synthetic letters in the repository's `tests/fixtures/` with hand-computed expected deadlines in `tests/fixtures/golden.json`. From the repository root, `python3 -m unittest discover -s tests` runs all checks, including that no script imports network or subprocess modules and that only the ledger writes files.

## Troubleshooting

- **A deadline says "NOT COMPUTED":** an input is missing (for example the delivery date on the envelope, or for a landlord's notice the date you moved in). Give it and ask again.
- **Warning about the state:** for Germany, tell the skill which state you live in. Only Berlin's holidays are verified so far; elsewhere the date may be one working day too early, never too late.
- **"python3: command not found":** the scripts need Python 3.9 or later. On claude.ai, enable code execution so the skill can run them.
- **Wrong document type:** say what the letter is (for example "this is a Bescheid from the Jobcenter"), and the skill uses that type.
- **The ledger is empty in a new chat on claude.ai:** the claude.ai sandbox is per conversation. Download the ledger file or the `.ics` export to keep it.
- **Questions or bugs:** open an issue at https://github.com/pouya1364/paperwork-desk/issues. Security issues: see [SECURITY.md](SECURITY.md).

## Limitations

- **Not advice.** General information, produced with AI, applied to the dates you provide. It does not judge whether you are right, whether you owe money, or what you should decide. For court papers, eviction, enforcement, criminal matters or large sums, get professional help; the skill names free and low-cost advice services.
- **Check the dates on the document itself:** the delivery date on the envelope, the date of the letter, the Rechtsbehelfsbelehrung. Wrong inputs give wrong deadlines.
- **Rules change.** Each pack has a `last_verified` date; the linter fails a pack whose rules were not re-verified within 12 months. Known gaps are listed in `skills/paperwork-desk/references/unverified.md` inside this plugin.
- Some edge cases are computed on the safe (earlier) side and say so, for example deemed receipt falling on a weekend.

## Development

From the repository root:

```
python3 -m unittest discover -s tests            # all tests
python3 plugins/paperwork-desk/skills/paperwork-desk/scripts/pack_lint.py
claude plugin validate plugins/paperwork-desk
```

Test fixtures are synthetic letters only. Never commit a real document.

## License

MIT, see [LICENSE](LICENSE).
