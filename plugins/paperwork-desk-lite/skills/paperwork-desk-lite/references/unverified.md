# Unverified or not yet covered

Rules here are deliberately NOT in any pack, because they were not verified against an official source, or because they need more than the date math supports. Do not state them as fact.

## Germany (de)

- **Holidays outside Berlin.** Only Berlin's list (Senate Department for the Interior, § 1 FTG) and the federal Tag der Deutschen Einheit are verified. Other states fall back to weekends plus 3 October, and the deadline calculator warns. Missing a holiday can only make a computed deadline earlier than the legal one, never later. Next: verify each state's Feiertagsgesetz.
- **One-off holidays** (for example single-year anniversary holidays) are not modelled.
- **Moving deemed notification off weekends.** Case law moves the 4th-day notification date of §§ 122 AO / 37 SGB X to the next working day if it falls on a weekend or holiday. The primary decisions were not fetched, so the calculation uses the earlier, unmoved date (safe side) and says so.
- **Saturday as Werktag in § 573c BGB.** Case law on whether Saturday counts toward the three-working-day grace period was not verified; the calculation excludes Saturday (gives the earliest end date) and says the end could be a month later.
- **Landlord deadline rollover (§ 556 Abs. 3 Satz 2 BGB)** when the 12-month period ends on a weekend: not applied; the doctype notes this.
- **BGH Smartlaw judgment (I ZR 113/20).** The primary press release of the Bundesgerichtshof could not be fetched during research; it is cited from secondary legal news in the legal framing notes only, not in any deadline.
- **Not yet covered doctypes:** insurance refusal or termination (Versicherung: Ablehnung / Kündigung), Rundfunkbeitrag, Familienkasse (Kindergeld, AO rules), Ausländerbehörde, VwGO-Widerspruch against other authorities, payment due dates of service charge back-payments, limitation periods (Verjährung) computed as dates, notices served abroad.
- **Rechtsbehelfsbelehrung missing → one-year period** (§ 356 Abs. 2 AO, § 66 Abs. 2 SGG): mentioned in notes, not computed.

## Netherlands (nl)

- **Start of the fourteen-day incasso period.** The law says the period begins "de dag na aanmaning" (art. 6:96 lid 6 BW). Case law on whether that means the day after the letter is sent or after it is received was not verified; the calculation counts from the date on the letter and does not apply the Algemene termijnenwet (earliest, safe date).
- **Objection period start when the decision was sent later than its date.** Art. 6:8 Awb counts from the day after sending; the calculation uses the date on the decision (safe side) and says so. Proof of the sending date is not modelled.
- **Days designated under art. 3 lid 3 Algemene termijnenwet** (by separate decree) are not included.
- **Where to send a WAHV appeal in practice** (which address handles it for the officier van justitie): not verified; the template says to use the address in the decision.
- **Municipal and water board taxes** (gemeentelijke belastingen, WOZ, waterschapsbelasting): their objection rules run through other laws and were not verified; letters of that kind are not covered by `belastingaanslag`.
- **Wet kwaliteit incassodienstverlening** (registration of collection agencies): not verified, not used.
- **Not yet covered doctypes:** rent increase (huurverhoging), service charges (servicekosten), energy or insurance letters, CAK contributions in detail, DUO repayment, immigration (IND), court judgments and bailiff seizure notices.
