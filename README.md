# Math Not Slop website

This repository builds [Math Not Slop](https://mathnotslop.github.io/) from the public
[MathNotSlop source repository](https://github.com/alexlegeartis/MathNotSlop).
Edit the research notes there rather than duplicating them here.

The Pages workflow checks out the source repository and builds a static catalog.
It runs on changes to this repository, checks the source hourly, and
can also be run manually from **Actions → Publish Math Not Slop → Run workflow**.
No access token or custom domain is needed. The Pages source is **GitHub Actions**.

To build locally, put a checkout of the source notes at `upstream/` and run:

```sh
python -m pip install -r requirements.txt
python build.py --source upstream --output dist --base-url https://mathnotslop.github.io/ --math-not-slop
python -m http.server --directory dist 8000
```

The generated pages, sitemap and PDFs are not committed here. The website is
the reading copy; each note links to its source and downloadable proof.
Cross-note references in the source notes should use the canonical public URL
`https://mathnotslop.github.io/notes/<slug>/`; relative links to sibling source
directories resolve to the repository layout rather than published Pages URLs.

## Note PDF format

For new and revised notes, use the [SLOP note template](https://github.com/alexlegeartis/MathNotSlop/blob/main/templates/latex/note-template.tex) and [Note 1571](https://github.com/alexlegeartis/MathNotSlop/blob/b7ce3db66becbbae31bf8a9aa453e0cb63cfe058/results/convex-geometry-and-geometric-probability/edelsbrunner-pach-centrally-symmetric-cubic-voids/note.pdf) as the worked example. Follow the [author](https://github.com/alexlegeartis/MathNotSlop/blob/main/templates/prompts/note-author.md) and [independent reader](https://github.com/alexlegeartis/MathNotSlop/blob/main/templates/prompts/note-reviewer.md) briefs. Assess readability separately from formal coverage. Keep verification, AI usage, review and revision history distinct when applicable.

In the source repository, run `python3 tools/build_note.py path/to/note.tex` to compile the PDF with fresh references. Follow the [bibliography capitalization guide](https://github.com/alexlegeartis/MathNotSlop/blob/main/STYLE.md#bibliography-capitalization) and check names in the rendered references before committing the PDF with its source. Pages copies the committed PDF as-is. After a revision, check that the public link serves the updated file.

## Lean badges

The upstream `lean-status.json` explicitly lists fully checked notes (`mathlib` or `external`). Partial replays stay unbadged. If a revision strengthens the main theorem, a replay of the earlier version stays linked in the proof notes, but it does not earn a full-proof badge for the revision. Each badge links to the corresponding note’s Lean section; the build validates those links. A replay may fully verify a named family within a note without covering its other theorems. The [Borsuk note](https://mathnotslop.github.io/notes/borsuk-upper-bounds/#lean-formalization), for example, has a Mathlib-only badge after the Jung–Lassak placement was proved in the same replay.

[Note 2301](https://mathnotslop.github.io/notes/raissouli-bivariate-mean-index-exact-values/#lean-formalization) illustrates how to link a [fixed Lean revision](https://github.com/alexlegeartis/MathNotSlop/tree/bff6d916e0f6f4e733771b9bbcb9f743d8fae926/results/analysis/raissouli-bivariate-mean-index-exact-values/lean) and distinguish the checked index formulas from the published normalization theorem.

The [Green Problem 25 note](https://mathnotslop.github.io/notes/green25-monochromatic-sums/#lean-formalization) has a Mathlib-only replay of every claimed tradeoff, including the asymptotic color count. The badge certifies the theorem in the note, not a matching lower bound for the open problem.

“Mathlib + external” marks a complete proof from the mathematical inputs named on the note page. It does not change whether the result is conditional: for example, the updated [smooth-run and binomial bounds](https://mathnotslop.github.io/notes/abc-cramer-erdos-smooth-runs/#lean-formalization) still depend on the stated prime-gap hypothesis.

The [Marcus rank-two note](https://mathnotslop.github.io/notes/marcus-block-permanent-rank-two/#lean-formalization) has a complete Lean replay from the small-block cases of Tubbenhauer’s Theorem 1A.1. The proof checks the reduction of a complex positive semidefinite matrix of rank at most two to its Gram representation.

The [Erdős–Szemerédi note](https://mathnotslop.github.io/notes/erdos-szemeredi-balanced-sieve-equality/#lean-formalization) verifies both prime partitions, including a single fixed partition along an increasing sequence, from the prime number theorem and Mertens's estimates.

## Homepage catalogue

The default is global publication chronology, with a significance sort and single-area tag filters.
Search, order and area can be shared with the catalogue URL. The two “Most significant” notes are pinned first within the five-star group. The `within_tier_order` lists set the editorial order within the three-, four-, and five-star groups. Unranked entries fall back to date;
entries without ratings sort below rated entries. The no-JavaScript reading order remains chronological.

The 1–5 significance ratings in `catalogue.json` are conservative editorial assessments, independent of proof type and Lean badges. One star is for supporting examples, minor observations and redundant results. Two stars mark solid but routine, narrowly scoped or conditional contributions. Three stars require a substantive mathematical advance on an original question, not merely a correct answer to a named problem. Four stars are reserved for unusually consequential, mathematically nontrivial advances on recognized questions; a full solution or an old date alone is insufficient. Five stars require both exceptional significance and an answer to the exact question documented in the `wikipedia_questions` link map. Related problems, restricted cases, routine applications and reductions to open hypotheses do not qualify for the upper tiers. Earlier independent solutions and stronger known results reduce the significance of a new alternative proof unless its mathematical advance is exceptional. In borderline cases, use the lower rating. `question_years` supplies the historical date or identifies a newer formulation; posting dates are unchanged. The externally hosted Rudin preprint links to the canonical
arXiv record and PDF; its listing date is the arXiv submission timestamp.

For a reduction between decision problems, name the oracle’s input class and the problem the reduction solves. A proof of the reduction does not itself show that either decision problem is decidable.

## Verify a publication

After merging a note in the source repository, check that the live homepage lists
it and that the note page opens its PDF. The homepage’s **Source snapshot** link
identifies the upstream commit that was actually built. If the scheduled run has
not started yet, use the manual workflow rather than treating the Git push as a
completed deployment.

The [planar converse-plank note](https://mathnotslop.github.io/notes/planar-converse-plank-bound/#lean-formalization) has a Mathlib-only proof of the finite covering theorem at the exact threshold, including equality, with the original widths and orientations.

The [Füredi disk-covering note](https://mathnotslop.github.io/notes/furedi-disk-covering/#lean-formalization) checks the finite and countable forms at the closed 49/20 threshold in Lean, from the published rectangle and two-cap results and an exact integer certificate.

The [spherical latitude note for Erdős #660](https://mathnotslop.github.io/notes/erdos-660-spherical-latitudes/#lean-formalization) checks both distance bounds, the arithmetic count and the equal-order consequence in Lean, with the published Beukers–Smyth and Mann results as explicit inputs.

The [convex Heilbronn note](https://mathnotslop.github.io/notes/convex-heilbronn-square-rounding-deficit/#lean-formalization) has a complete Lean proof of both rounding-gap inequalities. Trela’s published ear and direction/perimeter inputs are stated explicitly in the replay.

The [rich-circle transfer for Erdős #827](https://mathnotslop.github.io/notes/erdos-827-rich-circle-transfer/#lean-formalization) is checked in Lean, including the implication from #104 and the multiplicity consequence, with the published uncrowded hypergraph bound as an explicit input.

The [hereditary block comparison](https://mathnotslop.github.io/notes/complete-intersection-block-stars/) now covers every pairwise-intersecting trace pattern on at most six core vertices, as well as canonical blocks and Hilton–Milner-type families. The unrestricted conjectures remain open. The note includes exact certificates and an independent checker for all six-core patterns.

[Erdős #976](https://mathnotslop.github.io/notes/erdos-976-polynomial-prime-spectrum/#lean-formalization) is verified in Lean for both asymptotics, with single-polynomial Bateman–Horn as an explicit hypothesis and a reproducible Lean source package.

The [Erdős preimage-density note](https://mathnotslop.github.io/notes/erdos-preimage-densities/) now uses the collection's article format, with a self-contained abstract and a precise theorem statement. The proof and Lean result are unchanged.

## SLOP citations

The source repository supplies the collection entry in `CITATIONS.bib` and the
initial assignments in `note-numbers.json`. Use a full upstream clone. Each
build replays later listings on main in first-parent order, sorts each batch
by its original slug, and writes the complete mapping to `/note-numbers.json`.
Numbers are independent of cards, ratings, sections and dates in the notes.
Keep the old slug as an alias when renaming a package. Keep a withdrawn
note's archive page and number. External preprints do not receive a number.

Use `python3 -m unittest test_citations` and `node test_catalogue.cjs`.
After building locally, `python3 check_citation_pages.py` exercises the
catalogue and copy buttons in Chromium with Python Playwright installed.
All pages are served from the local build, including canonical links.

### arXiv editions

Until there is a real arXiv record, leave `overview/arxiv.json` absent.
To switch editions, update the source collection BibTeX with the verified
`eprint` and `archivePrefix`, retaining the key. Add `overview/arxiv.json`
with the unversioned `id` and a `versions` array in arXiv order. For each
version give the full upstream Git `commit` used to prepare it and an explicit
`notes` array of included numbers. Verify the list against the submitted text.
Only listed, unchanged note directories receive the corresponding version link.
New or revised notes display “Online edition”. The overview's example list is
independent of the arXiv contents.
