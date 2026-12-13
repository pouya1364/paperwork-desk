# Contributing

Contributions of new country packs, new document types and fixes are welcome through pull requests.

## The one rule: every rule needs an official source

A deadline or legal statement goes into a pack only if you verified it yourself against an **official source**: the law text (an official legal database), a ministry or the authority's own site. Not a blog, not a law firm's article, not memory, not an AI answer. If you cannot verify something, leave it out and list it in `plugins/paperwork-desk/skills/paperwork-desk/references/unverified.md`.

Every deadline must carry `legal_basis` and `source_url`, and so must every deemed-receipt (`fiction`) and weekend rollover rule. Set `last_verified` (date you checked) and `verified_by` (your handle and the source you checked against).

## Add a country

1. Copy `plugins/paperwork-desk/skills/paperwork-desk/packs/_template/` to `plugins/paperwork-desk/skills/paperwork-desk/packs/<cc>/` (ISO 3166-1 alpha-2, lowercase).
2. Fill in `pack.json`: languages, currency, date format, how periods are counted and how they move on weekends/holidays (with the provision), free or low-cost help with URLs, and a `disclaimer.md` in English and the local language. Check the country's rules on legal services first (see `docs/legal-framing-de.md` for how Germany was handled) and phrase the disclaimer accordingly.
3. `holidays.json`: national holidays and, where holidays differ by region, a full list per region, each with its official source. Rule types: `fixed`, `easter` (offset in days), `wednesday_before`.
4. Pick the 5 to 8 most common document types. One file per type in `doctypes/<id>.json`, with reply templates in `templates/`.
5. Add synthetic fixtures (invented names and numbers only) and expected results to `tests/fixtures/golden.json`. Compute the expected dates **by hand** from the law, and write the reasoning in `hand_check`.
6. Run the quality gate below. A native speaker should review the explanations and templates where possible.

## Deadline rule types

| Rule | Meaning | Fields |
|---|---|---|
| `days` / `weeks` / `months` | N days / weeks / months after the start event (event day not counted; months clamp to month end) | `amount` |
| `working_days` | N working days after the start event (skips weekends and holidays) | `amount` |
| `fixed_date` | A date stated in the document | `start_event: stated_date` |
| `month_notice` | Notice received by working day K of a month ends N months later at month end, plus extensions by duration | `amount`, `params.karenz_working_days`, `params.extensions` |
| `before` | N months before another deadline in the same file | `amount`, `params.ref` |

Start events: `receipt`, `service`, `document_date`, `period_end`, `stated_date`. A rule type the linter does not know fails the lint; add new types to `deadlines.py` with tests in the same PR.

## Quality gate (CI-equivalent; run before opening a PR)

```
python3 plugins/paperwork-desk/skills/paperwork-desk/scripts/pack_lint.py <cc>
python3 tools/build_lite.py            # regenerate the directory edition
python3 -m unittest discover -s tests
claude plugin validate .
claude plugin validate plugins/paperwork-desk
claude plugin validate plugins/paperwork-desk-lite
```

`pack_lint.py` fails when a deadline has no `source_url` or `legal_basis`, a rule type or start event is unknown, a rollover or deemed-receipt rule has no source, `last_verified` is older than 12 months (warns at 9), the disclaimer is missing, a reply template file is missing, or a `refer_to` id is not in `free_help`.

## Pull request checklist

- [ ] Every deadline cites an official source I checked on the date in `last_verified`.
- [ ] Unverifiable items are in `references/unverified.md`, not in the pack.
- [ ] Golden tests computed by hand; all tests pass; lint is clean.
- [ ] Fixtures are synthetic. No real letters, names or numbers.
- [ ] No network calls, no new dependencies (Python standard library only).
- [ ] `SKILL.md` stays under 150 lines; details go into packs or `references/`.
- [ ] Plugin `version` raised in `.claude-plugin/plugin.json` (minor for a new country or document type).
