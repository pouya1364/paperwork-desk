# Reply templates: how to present them

The skill does not write reply letters for the user. Under Anthropic's Usage Policy, preparing a legal document for a person to sign or file is a high-risk use that needs review by a qualified person, so the skill only shows **blank, general templates** (like a form book) and explains them.

## What to do
1. List the `reply_options` of the doctype with their legal basis, as general information ("The law provides an Einspruch, § 355 AO").
2. Show the template from `packs/<cc>/templates/<id>.md` exactly as it is, placeholders included. The English part above the line explains the letter; the part below, in the local language, is the blank template.
3. Explain each part of the template in general terms:
   - Sender and recipient block: the recipient is the office or court named in the letter (the issuing office for objections, the court for court documents).
   - Subject line: reference number and date of the letter being answered.
   - The one sentence that performs the legal act ("hiermit lege ich ... Einspruch ein"). The general rule: this sentence is what keeps the deadline; reasons can follow later.
   - Reasons: what kind of facts belong there in general (for example "the amounts you disagree with and why, with proof").
   - Request for confirmation of receipt, signature, attachments.
4. General delivery rule: the deadline counts by arrival, not posting; ways to prove arrival are fax with report, delivery by hand with a stamped copy, registered mail (Einwurf-Einschreiben), or the authority's electronic channel (for example ELSTER).
5. Point to free or low-cost help (`refer_to`) for completing the letter.

## Do not
- Do not insert the user's names, numbers, dates, amounts or reasons into the template, and do not list "placeholder → your value" mappings. Say where the information is usually found ("the reference number, Aktenzeichen, is near the top of the notice"), not the value.
- Do not write or suggest the reasons for their specific case.
- Do not say which option the user should choose or whether they will succeed.
- Do not remove "keine Anerkennung" lines from templates.
