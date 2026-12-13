# Legal framing for Germany (Rechtsdienstleistungsgesetz)

Researched 2026-12-13. This is design guidance for the tool, not legal advice. **Open questions at the end need a decision by the maintainer, ideally after a lawyer's review.**

## The rule
- § 2 Abs. 1 RDG: a legal service is "jede Tätigkeit in konkreten fremden Angelegenheiten, sobald sie eine rechtliche Prüfung des Einzelfalls erfordert". Source: https://www.gesetze-im-internet.de/rdg/__2.html
- § 3 RDG: providing out-of-court legal services independently is only allowed where the RDG or another law permits it. Source: https://www.gesetze-im-internet.de/rdg/__3.html
- § 2 Abs. 3 Nr. 5 RDG: the general presentation and discussion of legal questions addressed to the public in the media is not a legal service.
- § 6 RDG: free legal services are allowed, but outside family and close personal relationships only under supervision of a qualified person. Source: https://www.gesetze-im-internet.de/rdg/__6.html

## Software that generates documents
- BGH, judgment of 9 September 2021, I ZR 113/20 ("Smartlaw"): a contract-document generator using a question-and-answer system and prepared text modules is not a legal service under § 2 Abs. 1 RDG, because the software does not act in a concrete matter of a specific person; the court compared it to a form book. Read via secondary reports (beck-aktuell, LTO, 09.09.2021); the BGH press release itself could not be fetched during research (see unverified.md).

## What paperwork-desk does to stay on the information side
1. **General rules, applied mechanically.** Deadlines come from published statutory rules applied by a script to dates the user enters. The output always shows the rule, the provision and the official source, so the user can check it.
2. **No assessment of the merits.** The tool never says whether an objection will succeed, whether a claim is owed, or what the user should decide. It lists what to check and what the options are.
3. **Templates, not tailored legal argument.** Reply drafts come from fixed templates with placeholders; the user decides whether to use them, edits, signs and sends them.
4. **No representation.** Never sends, files or contacts anyone.
5. **Clear referral.** Every result names free or low-cost advice (Verbraucherzentrale, Mieterverein, Sozialverbände, Beratungshilfe at the Amtsgericht) and stop criteria send the user to a professional for court, eviction, enforcement and criminal matters.
6. **Disclaimer** (`packs/de/disclaimer.md`) in English and German at the end of every analysis.

## Wording rules
- Use: "Der Brief sagt ...", "Die allgemeine Regel ist ...", "Nach den von Ihnen genannten Daten endet die Frist am ...", "Sie können ... prüfen lassen".
- Avoid: "Sie müssen Widerspruch einlegen", "Der Bescheid ist rechtswidrig", "Sie schulden das nicht", "Sie gewinnen".
- Referral line (DE): "Für eine Prüfung Ihres Einzelfalls wenden Sie sich bitte an eine Anwältin oder einen Anwalt oder an eine der genannten Beratungsstellen."

## Open questions for the maintainer
1. Is a free, open-source skill that fills reply templates with the user's facts close enough to Smartlaw to be outside § 2 Abs. 1 RDG? The free, non-commercial nature may also matter (§ 6 RDG covers *services by people*, not software). A short opinion from a lawyer or the Rechtsanwaltskammer would settle this.
2. Should drafts for court procedures (Mahnbescheid, Vollstreckungsbescheid) be limited to the official form plus a neutral cover note, as now, or removed entirely?
3. Should the "common_errors" lists be phrased even more neutrally ("things people often check") to avoid reading as an individual assessment?
4. Is a listing in a commercial directory (Claude plugin directory) a change in character compared to a free GitHub project?
