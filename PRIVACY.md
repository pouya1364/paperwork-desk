# Privacy policy: Paperwork Desk

Last updated: 2026-12-13

Paperwork Desk is a Claude plugin made of instructions (a skill) and four small Python scripts. The maintainer runs no server and receives no data.

## What data is handled
- **The document you share** (letter, bill, notice, contract) and anything you type about it. It may contain personal data such as names, addresses, account numbers, tax or insurance numbers, health or financial details.
- This content is processed inside **your own Claude session**, under the terms and privacy policy of the Claude product you use. The plugin adds no other recipient.

## What the plugin does with it
- **Nothing leaves your session through the plugin.** The scripts use the Python standard library only and make no network connections (enforced by automated tests). The plugin fetches nothing and sends nothing.
- **Redaction:** identifiers (IBAN, card, tax, insurance and ID numbers, phone numbers, email addresses) are masked before the skill quotes, stores or exports anything. The mapping is kept in memory only.
- **No copy of the document** is written to disk by the plugin. If text must be passed to a script through a file, the skill uses a temporary file and deletes it.

## What is stored, where, and for how long
- Only if you ask for it: a **local ledger** file (JSON) in a folder you choose, holding a short title (max 80 characters), country, document type, sender category, document date, deadline name and date, amount category and status. Never document text. An optional `.ics` calendar export holds the same title and date.
- These files stay on your machine (or in the claude.ai conversation sandbox, which ends with the conversation) until you delete them. You can delete single entries with `ledger.py delete ID` or remove the files.
- The plugin keeps no logs, analytics or user profiles, and does not read chat history, memory or other files.

## Children
Paperwork Desk is not intended for people under 18.

## Contact
Questions: https://github.com/pouya1364/paperwork-desk/issues. Security issues: see SECURITY.md.
