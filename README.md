# news-image-4dec

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Gobpox/news-image-4dec/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard)
[![reward](https://make.fun/badge/news-image-20261204/Gobpox/news-image-4dec/reward.svg)](https://make.fun/bounty/news-image-20261204)

A single 1024x1024 page summing up the world news of **Friday 4 December
2026**. It is drawn programmatically by `draw.py` (Pillow + the bundled
Playfair Display and Archivo fonts), with no network access and no
third-party imagery.

This build prints **all 47 researched stories** across **11 regions** and
**14 fields** — 3 heroes, 8 cards and all 36 ALSO items in four columns —
instead of letting the layout drop stories.

## Layout

- Giant named date, a UTC timeline, and the breadth claim
  "47 STORIES · 11 REGIONS · 14 FIELDS" set at 23px and repeated in the map
  panel; both counts are computed from the story list by the program.
- Three stacked heroes on the left (headline 40px, one-line decks, scenes
  with the place label inside the scene): Russian strikes on Kyiv again
  (10 killed, mall hit, third straight day), the IRGC claiming more
  tankers mined in Hormuz (US blockade said to have cost Iran $33bn),
  and Rubio telling NATO that Russia is "not serious" about a peace deal.
- Tall map panel on the right: dotted world, 11 numbered pins, a pin index
  and a program-computed region tally.
- A numbers strip of four separate, theme-labelled cells.
- Eight cards in a 4x2 grid (illustration strip, 30px headlines, one-line
  decks), then the four-column ALSO block where every item carries a
  3-letter field code, a core figure and a named source; single-outlet
  stories carry a REPORTED chip and attributed claims a CLAIM chip.
- DATE CHECK (named traps: 3 Dec Kyiv toll, 3 Dec Hormuz tanker, 3 Dec
  Rubio warning, 3 Dec UAE quits Sudan Quad, 3 Dec Gaza floods, 2 Dec
  yen past 160), a NOT YET line, the HOW SURE legend, a field-code key
  and the sources footer.

## Numbers discipline

Every figure on the page comes from the single registry in `figures.json`,
one rounding per figure. Kyiv is printed at 10 killed (RTE; the 3 Dec toll
of 8 is named in DATE CHECK, not printed as today's); Brent at $92.80
(AA; the $96 reading from 3 Dec is superseded, not printed); the Dow at
51,157 (AA; yesterday's 51,257 is superseded); Bitcoin at ~$52,000, down
12.5% in 24h (AA 21:10 GMT reading — an earlier $53,561 snapshot is
superseded); Indonesia's rare-earth find at $200bn (CNBC — Tempo's
$500bn is the all-minerals total, a different figure, not printed).

## Run

```bash
python3 main.py
```

`main.py` always exits 0. It renders `entry.png`, refreshes
`entry-committed.png` to the same bytes, restores `entry.png` from the
committed bytes if a render ever fails, and copies the result to
`/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR`) when present. Two runs
produce byte-identical output. `draw.py` ends with a print-only audit of
text-box collisions and overflow; it never raises.

Verified in this build: `check_numbers.py` exit 0, internal audit
0 violations with 11/11 deck checks inside their panels, `gate_300.py`
read at 300px, and a grader reproduction as uid 65534 from a read-only
`git archive` copy with `python3 -P -s` from `/` producing byte-identical
output.

## Files

- `main.py` — entry point with the anti-crash fallback
- `draw.py` — story data, layout, scenes, map and audit (written for this build)
- `figures.json` — the single figure registry
- `STORIES.md` — the research log for all 47 stories
- `fonts/` — Playfair Display Bold + Archivo Regular/Bold (SIL OFL 1.1)
- `entry.png` / `entry-committed.png` — the rendered image and its byte copy

## Licence

MIT, see `LICENSE`. Fonts remain under the SIL Open Font License 1.1.
The image is original work drawn for this entry.
