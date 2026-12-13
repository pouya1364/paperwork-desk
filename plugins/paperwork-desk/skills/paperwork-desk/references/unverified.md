# Unverified or not yet covered

Rules here are deliberately NOT in any pack, because they were not verified against an official source, or because they need more than the date math supports. Do not state them as fact.

## Germany (de)

- **Holidays outside Berlin.** Only Berlin's list (Senate Department for the Interior, § 1 FTG) and the federal Tag der Deutschen Einheit are verified. Other states fall back to weekends plus 3 October, and the deadline calculator warns. Missing a holiday can only make a computed deadline earlier than the legal one, never later. Next: verify each state's Feiertagsgesetz.
- **One-off holidays** (for example single-year anniversary holidays) are not modelled.
- **Moving deemed notification off weekends.** Case law moves the 4th-day notification date of §§ 122 AO / 37 SGB X to the next working day if it falls on a weekend or holiday. The primary decisions were not fetched, so the calculation uses the earlier, unmoved date (safe side) and says so.
- **Saturday as Werktag in § 573c BGB.** Case law on whether Saturday counts toward the three-working-day grace period was not verified; the calculation excludes Saturday (gives the earliest end date) and says the end could be a month later.
- **Landlord deadline rollover (§ 556 Abs. 3 Satz 2 BGB)** when the 12-month period ends on a weekend: not applied; the doctype notes this.
- **BGH Smartlaw judgment (I ZR 113/20).** The primary press release of the Bundesgerichtshof could not be fetched during research; it is cited from secondary legal news in `docs/legal-framing-de.md` (repository) only, not in any deadline.
- **Not yet covered doctypes:** insurance refusal or termination (Versicherung: Ablehnung / Kündigung), Rundfunkbeitrag, Familienkasse (Kindergeld, AO rules), Ausländerbehörde, VwGO-Widerspruch against other authorities, payment due dates of service charge back-payments, limitation periods (Verjährung) computed as dates, notices served abroad.
- **Rechtsbehelfsbelehrung missing → one-year period** (§ 356 Abs. 2 AO, § 66 Abs. 2 SGG): mentioned in notes, not computed.
