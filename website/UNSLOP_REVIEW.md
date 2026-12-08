# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) after the first passing QA run, using 3 screenshots: desktop home, and the phone page at 250% text in one cropped segment.

## Signs found and fixed

- Copy: one closing line in the extension section claimed more than two tested values of k support. Rewritten to say the ratio depends on k and that two values show direction only.
- Type at 250% text: equations inside claim text broke across lines, for example "n" on one line and "= 100" on the next. Claim text now joins the equals sign to its operands with non-breaking spaces.

## Signs checked and absent

- Surfaces and color: one warm paper surface, no gradients, glows or blobs. The ochre accent marks Hybrid Diffusion, the focus ring and the two primary actions only.
- Type: headings at weight 500, sentence case labels, numbers in one monospace face with tabular figures, no italics for emphasis.
- Icons: none used.
- Components: no pills or badges; one chart with two series and one dotted reference line.
- Hero: one primary action, no badge, headline states the study's own question.
- Motion: only the user-started replay; no load animation; hidden under reduced motion.

## Result

QA rerun after the fixes: 39 of 39 checks passed. Not checked: a spoken screen-reader session and a usability test with people.
