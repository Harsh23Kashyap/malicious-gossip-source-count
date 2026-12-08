# UI spec: Tolerating malicious gossip, a source-count study

## Audience and job

A reader who knows distributed systems, most likely a faculty member skimming in under two minutes. Job: see what the 2003 paper showed about Direct and Hybrid Diffusion, see how close our reimplementation came, see the one thing we added (the effect of the number of uncorrupted source hosts k), then open one real simulated run and check it.

## Visual direction

The research object is a round-by-round count: how many of the 90 uncorrupted hosts have accepted the update after each gossip round. The page reads like a lab notebook page for one simulation: warm paper surface, ink text, one ochre accent that marks Hybrid Diffusion and nothing else. Direct Diffusion is drawn in plain ink. The half-way line (45 of 90 hosts accepted) is a dotted hairline, because the paper's argument about Direct is about the slow phase before that line.

## Type

- Prose and headings: Charter, then Georgia, then the system serif. No web fonts are downloaded. Headings at weight 500, sizes 2.0rem, 1.4rem, 1.1rem.
- Numbers, round counts, seeds, hashes: ui-monospace (SF Mono, Menlo) with tabular figures.
- Sentence case labels, no tracked uppercase.

## Palette and contrast

Declared in palette.json with each pair checked by `prt contrast`.

- Light: paper #f7f4ec, ink #1f1b14, muted ink #57503f, accent #7a5c00 (Hybrid, focus ring, the one primary button), hairline #d9d2c0.
- Dark: paper #16140f, ink #ece6d6, muted #b5ad99, accent #d8b25a, hairline #3a3528.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48. Measure capped at 68ch for prose. One gap inside groups (12), larger between sections (48).

## Layout archetype

Single column notebook with one wide figure. First screen: question, primary finding with denominators, control result, one saved example run and one action (open the case viewer). Below: the paper, what we reproduced, our extension, the case viewer, then disclosures for methods and limits, evidence, sources and licenses.

## Signature visualisation

One SVG step chart of the real accepted-by-round counts for the selected seed pair: Direct in ink, Hybrid in ochre, dotted line at half of the uncorrupted hosts. It is the only chart on the page. Values come from the validated run file through data.json.

## Control states

- Case selector: a native select for k and a native select for the seed. Focus ring 2px accent with 2px offset. Disabled state not used.
- Replay: Play, Pause and Reset buttons step the chart round by round; the play state is announced in a live region. Under reduced motion the Play button is hidden and the full curves show at once.
- Export: one button that downloads the selected case with provenance.
- Error: message plus Retry button; loading line carries aria-busy.

## Motion

Only the user-started replay, one round every 40 ms, finite (stops at the last round of the slower protocol), pauses when the tab is hidden. No load animations.

## Copy tone

Plain, specific, numbers with denominators, claim text shown verbatim from claims.json. Headings name the setting they cover (paper, our baseline, our extension at k = 11 and k = 44).

## References used

1. Edward Tufte, small multiples and data-ink: decided one chart with no gridlines beyond the half-way hairline.
2. Printed lab notebook pages: decided the warm paper surface and ink palette.
3. The paper's own Fig. 5 (rounds against t): decided that the y quantity is a count of hosts and rounds are the x axis, matching the paper's units.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided no gradients, no pills, one accent used for one meaning.
