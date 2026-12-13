# Prior art (researched 2026-12-13)

Search: skills.sh, claudskills.com, agensi.io, mcpmarket.com, claudepluginhub.com, clawhub.ai, general web; terms "letter decoder", "document decoder", "medical bill", "life admin", "Behördenbrief".

| Project | Where | Covers | License | Lacks |
|---|---|---|---|---|
| Medical bill decoder | agensi.io/skills/medical-bill-decoder | US medical bills and EOBs, line-by-line flags, questions | listing (paid/unclear) | US only, one doc type, no deadlines |
| Medical Bill Fighter | mcpmarket.com/tools/skills/mp-medical-bill-fighter-a26c78ce | US medical bill errors, dispute letters | listing | US medical only |
| cowork medical bill auditor (OneWave-AI) | skills.sh/onewave-ai/claude-skills/cowork-medical-bill-auditor | Bills, EOBs, dispute letters | MIT (per listing) | US medical only, no deadline engine |
| Claim denial decoder (pm-decoders) | claudepluginhub.com | Insurance denial letters, appeal draft | listing | One doc type, no country rules |
| Life Admin Pro / Life Admin Clerk | agensi.io | Renewals, bills, deadline tracking (Pro needs a separate server) | listing (paid) | No document explanation or legal rules |
| Inbox Paperwork Triage Sprint | clawhub.ai | Sorting mail, explicitly no legal decisions | listing | No explanation, no deadlines |
| Adulting checklist | claudskills.com | Quarterly life-admin checklist | listing | Not document-driven |
| mika Behördenbrief-Übersetzer, onlinebilanz, accountable, Denkzettel | web apps (DE) | Simplify German official letters; some compute AO deadlines | proprietary | Not Claude skills; send documents to third-party servers; tax-focused or single-country |

**Conclusion:** no existing project combines any-document intake, per-country verified rules with sources, deterministic deadline computation and a local ledger. Building paperwork-desk is justified. Closest overlap: the German letter translator web apps (but they are hosted services, which conflicts with our local-only design).

Listings were read from search results only; their code was not audited.
