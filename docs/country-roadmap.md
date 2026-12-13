# Country roadmap

Each country is a pack under `plugins/paperwork-desk/skills/paperwork-desk/packs/<cc>/`, in the same shape as `de`:

- `pack.json` with the counting rules and free-help contacts
- `holidays.json`
- about 6–8 document types, each rule with an official source and a `last_verified` date
- blank templates in the local language with an English explanation
- `disclaimer.md`
- synthetic sample letters with hand-checked dates in `tests/fixtures/golden.json`

The core engine stays the same: a country adds data, and an engine change is made only when a pack needs it. The lite edition rebuilds from the packs (`python3 tools/build_lite.py`).

Periods named below are planning notes, not verified law. Each one is checked against the official text before it goes into a pack, and anything that cannot be verified goes to `references/unverified.md`.

## Order

| # | Country | Version | Why this position | Official law source | Engine work |
|---|---|---|---|---|---|
| 1 | Netherlands | 0.2.0 | One general administrative law (Awb) covers objections to most government letters; one rollover law (Algemene termijnenwet) | wetten.overheid.nl | None needed (a moved Koningsdag always falls on a Saturday); BSN masking (eleven test). Done in 0.2.0 |
| 2 | UK (England & Wales first) | 0.3.0 | Large user base, one language; Scotland and Northern Ireland differ in law and bank holidays | legislation.gov.uk, gov.uk | Dated bank-holiday list with a coverage warning (holidays are set by proclamation); deemed service counted in working days; "beginning with" day counting; NI number and UTR masking. `--state` kept, no regions: the pack covers England and Wales only. Done in 0.3.0 |
| 3 | USA (federal first, then one state) | 0.4.0 | Moved ahead of Austria on request; federal letters work the same in every state | govinfo.gov (US Code), ecfr.gov, irs.gov, DC Code | Holidays by weekday rule (third Monday) with Saturday/Sunday observed days, from the DC Code used by 26 U.S.C. § 7503; ITIN and EIN masking; separate legal-framing note. Federal part done in 0.4.0; one state later |
| 4 | Austria | 0.5.0 | German-speaking, administrative law close to Germany's; templates carry over | ris.bka.gv.at | Austrian holidays and counting rules (AVG, ZPO) |
| 5 | France, Spain | 0.6.0+ | Big populations; new languages and counting rules | legifrance.gouv.fr, boe.es | Working-day setting with Saturday excluded (Spain); NIR, DNI/NIE masking |

## Planned document types

- **Netherlands:**
  - Belastingdienst tax assessment (aanslag)
  - CJIB traffic fine (WAHV)
  - toeslagen (benefit allowances) decision
  - UWV / SVB / gemeente decision
  - incasso letter (the 14-day letter)
  - kantonrechter summons (dagvaarding)
  - Later: rent increase, servicekosten.
- **UK:**
  - HMRC decision
  - parking charge or penalty notice
  - council tax
  - Universal Credit mandatory reconsideration
  - county court claim
  - landlord possession notice (rules changed recently)
  - debt collection
- **Austria:**
  - Steuerbescheid (tax assessment)
  - Strafverfügung (administrative fine)
  - Zahlungsbefehl (court payment order)
  - Betriebskostenabrechnung (service charges)
  - Inkasso (debt collection)
- **USA:**
  - IRS notices (CP2000, notice of deficiency)
  - Social Security decision
  - debt collection validation notice (FDCPA / Regulation F)
  - Later: one state's tenancy and traffic letters.

## Steps for each country

1. Prior art: is there an existing tool for this country's letters?
2. Legal framing note (`docs/legal-framing-<cc>.md`): which kinds of help count as reserved legal services, and why general information with blank templates is allowed.
3. Research every rule on the official source; record the URL and `last_verified`; anything unverifiable goes to `unverified.md`.
4. Synthetic sample letters and hand-checked dates in `golden.json`.
5. `pack_lint.py`, unit tests, `tools/build_lite.py`, `claude plugin validate`.
6. Release as a minor version (one country per version), update the READMEs' country tables.
