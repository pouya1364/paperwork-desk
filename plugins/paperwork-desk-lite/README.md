# Paperwork Desk Lite

Paperwork Desk Lite helps you understand official, financial and contractual paperwork: tax notices, benefit decisions, fines, court payment orders, service charge statements, a landlord's notice, debt collection letters.

Share or paste a letter and the skill will:

1. Identify the country, document type, sender and the relevant dates.
2. Explain in plain language what it says and what it wants from you.
3. Extract amounts, dates and obligations, without repeating account, tax or ID numbers back to you.
4. Show the deadline **rule** that applies (period, start, deemed delivery, weekend and holiday rule) with its legal basis in the country's law. It does not calculate the calendar date.
5. List what people commonly check in this kind of letter, what can be requested and what is usually sent.
6. Show the reply options the law provides and a **blank** reply template (in the local language, with English explanation), and explain its parts. You fill it in yourself or with an adviser.

It explains and informs, and it tells you its explanation was produced with AI. **It does not give legal, tax, medical or financial advice, does not prepare documents for you to sign or file, and never sends anything.**

It contains only written instructions and reference data (Markdown and JSON), no code.

## Supported countries and document types

| Country | Rules verified | Document types |
|---|---|---|
| Germany | 2026-12-13, against the official federal law texts | Steuerbescheid (tax assessment), Bescheid from Krankenkasse / Jobcenter / Rentenversicherung (social law), Bußgeldbescheid (fine), Mahnbescheid (court payment order), Vollstreckungsbescheid (enforcement order), Betriebskostenabrechnung (service charges), Kündigung by the landlord, Mahnung / Inkasso (payment reminder, debt collection) |
| Netherlands | 2026-12-13, against the official law texts | Aanslag from the Belastingdienst (tax assessment), CJIB traffic fine (Wet Mulder), Dienst Toeslagen decision (allowances), decision of UWV / SVB / gemeente / DUO, aanmaning / incasso (payment reminder, debt collection), dagvaarding before the kantonrechter (court summons) |
| UK: England and Wales | 2026-12-13, against the official law texts | HMRC late filing penalty, DWP benefit decision (mandatory reconsideration), council penalty charge notice, private parking charge, council tax reminder, debt Letter of Claim, county court money claim, landlord possession notice |
| USA: federal letters | 2026-12-13, against the official law texts | IRS notice of deficiency, IRS CP2000, IRS balance due (CP14), Social Security or SSI decision, debt collector validation notice |
| Any other country | generic mode | Explanation, extraction and questions to ask. No local rules are used, and the skill says so. |

## Example prompts

Three sample letters with invented names and numbers are in the `examples` folder.

1. Share `examples/steuerbescheid.md` and ask: "What does this mean and can I object?" The skill explains the assessment and shows the rule: Einspruch within one month of notification, the notice counting as notified on the 4th day after posting, citing § 355, § 122 and § 108 AO.
2. Share `examples/bussgeldbescheid.md` and ask: "What happens if I ignore this, and how would I object?" The skill explains the consequences, the two-week rule from the delivery date on the envelope, and shows the blank Einspruch template with its parts explained.
3. Share `examples/kuendigung_vermieter.md` and ask: "My landlord gave me notice, what are the rules?" The skill explains the statutory notice periods, the hardship objection rule (two months before the end of the tenancy), and points to the Mieterverein.
4. Paste a letter from another country and ask: "What does this mean?" The skill runs in generic mode and says that no verified local rules were used.

## For reviewers

No account or credentials are needed. Use the sample letters in `examples`. Expected results: the tax notice is dated 02.03.2026 and the rule is one month from the 4th day after posting; the fine notice rule is two weeks from service; the landlord's notice shows the notice period and the two-month hardship objection rule. No calendar date is computed.

## Privacy

Your document stays in your own conversation with Claude. Paperwork Desk Lite contains no code, makes no network requests, stores nothing and keeps no logs. Full text: [PRIVACY.md](PRIVACY.md).

## Troubleshooting

- **No date is calculated:** by design. Use the rule shown, the date in the letter's Rechtsbehelfsbelehrung, or ask one of the advice services listed.
- **Wrong document type:** say what the letter is (for example "this is a Bescheid from the Jobcenter"), and the skill uses that type.
- **Country not covered:** the skill runs in generic mode; check the deadline printed in the letter.

## Limitations

- **Not advice.** General information, produced with AI. It does not judge whether you are right, whether you owe money, or what you should decide. For court papers, eviction, enforcement, criminal matters or large sums, get professional help; the skill names free and low-cost advice services.
- **Check the document itself:** the delivery date on the envelope, the date of the letter, the Rechtsbehelfsbelehrung.
- **Rules change.** Each rule carries a verification date. Known gaps are listed in the skill's references/unverified.md.

## License

MIT, see [LICENSE](LICENSE). Maintainer: pouya1364.
