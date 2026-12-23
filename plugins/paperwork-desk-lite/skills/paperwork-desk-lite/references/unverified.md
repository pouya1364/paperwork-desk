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
- **Bank account fees as administration costs.** That Kontoführungsgebühren count as Verwaltungskosten (§ 1 Abs. 2 Nr. 1 BetrKV) comes from case law, which was not fetched. The service charge doctype states only that § 2 BetrKV does not name them and that administration costs are excluded.
- **Sonstige Betriebskosten named in the lease.** Case law requires each "other" operating cost (§ 2 Nr. 17 BetrKV) to be named specifically in the lease before it can be passed on. Not verified; the doctype states only the definition in § 2 Nr. 17.
- **Rechtsbehelfsbelehrung missing → one-year period** (§ 356 Abs. 2 AO, § 66 Abs. 2 SGG): mentioned in notes, not computed.

## Netherlands (nl)

- **Start of the fourteen-day incasso period.** The law says the period begins "de dag na aanmaning" (art. 6:96 lid 6 BW). Case law on whether that means the day after the letter is sent or after it is received was not verified; the calculation counts from the date on the letter and does not apply the Algemene termijnenwet (earliest, safe date).
- **Objection period start when the decision was sent later than its date.** Art. 6:8 Awb counts from the day after sending; the calculation uses the date on the decision (safe side) and says so. Proof of the sending date is not modelled.
- **Days designated under art. 3 lid 3 Algemene termijnenwet** (by separate decree) are not included.
- **Where to send a WAHV appeal in practice** (which address handles it for the officier van justitie): not verified; the template says to use the address in the decision.
- **Municipal and water board taxes** (gemeentelijke belastingen, WOZ, waterschapsbelasting): their objection rules run through other laws and were not verified; letters of that kind are not covered by `belastingaanslag`.
- **Wet kwaliteit incassodienstverlening** (registration of collection agencies): not verified, not used.
- **Not yet covered doctypes:** rent increase (huurverhoging), service charges (servicekosten), energy or insurance letters, CAK contributions in detail, DUO repayment, immigration (IND), court judgments and bailiff seizure notices.

## United Kingdom (uk)

- **Scotland and Northern Ireland:** different law and bank holidays; not covered (generic mode).
- **Wales:** council tax reminders and tenancies (Renting Homes (Wales) Act 2016) follow different rules; the council tax and landlord doctypes are for England.
- **"Within one month of":** computed as the same day number in the next month (the corresponding-date reading from case law, not checked for this pack).
- **When a DWP decision is "notified"** if it is sent as an online journal message: not verified; the date on the decision is used.
- **Tribunal appeal after a mandatory reconsideration** (First-tier Tribunal, Social Entitlement Chamber rules): period not verified, not computed.
- **The discount period of a council PCN** (14 or 21 days in practice): not verified; the date printed in the notice is used.
- **Private parking appeal limits** (operator appeals, POPLA, the Independent Appeals Service) and any code of practice: not verified; the notice's own dates apply.
- **Posting date of a county court claim form:** the issue date is used as the earliest posting date; whether the court posts on the issue date was not verified. Periods for an admission or a request for time to pay (Part 14) were not computed.
- **Notice periods under the new section 8 grounds** (Housing Act 1988 after the Renters' Rights Act 2025) and the transitional rules for section 21 notices served before 1 May 2026: not verified; the landlord doctype computes no dates.
- **Consumer Credit Act requests** for a copy of a credit agreement: not verified, not used.
- **Not yet covered doctypes:** HMRC tax calculations (P800), PAYE coding notices, Child Benefit and tax credits, TV licence, energy debt, bailiff (enforcement agent) notices, magistrates' court summons for council tax, employment tribunal letters.

## United States (us)

- **State law:** not covered. State tax letters, state court lawsuits (including debt lawsuits), evictions, traffic tickets, unemployment benefits and state-specific debt collection rules use generic mode.
- **150-day Tax Court period** for notices addressed outside the United States: stated, not computed.
- **Statewide holidays** that 26 U.S.C. § 7503 adds for acts done at an IRS office outside DC, and days the President appoints as days of public feasting or thanksgiving: not included.
- **Whether § 7503 extends the 21-day interest window** of 26 U.S.C. § 6601(e)(3): not verified; that date is not moved.
- **Weekend and holiday rule for Social Security appeal periods:** not verified; the dates are not moved.
- **Social Security hearing and Appeals Council steps:** periods named in notes only, not computed.
- **Federal legal public holidays (5 U.S.C. § 6103(a))** used by Regulation F for the assumed receipt date: not loaded separately; the debt notice uses the end date stated in the notice.
- **CP2000 and CP14 response dates** come from the notices and IRS instructions, not from a statute.
- **Not yet covered doctypes:** IRS notices of intent to levy (CP504, LT11), liens, audit letters, Medicare and Medicaid notices, student loan letters, immigration notices, medical bills, credit report disputes.
