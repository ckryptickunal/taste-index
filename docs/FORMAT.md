# What a Taste Index holds

One index describes one look. It lives in `taste-indexes/<id>/` in your project, and the id is the look's name (`warm-paper`, `retro-os`), never a brand's.

| File | What it is | Who reads it |
|---|---|---|
| `TASTE-INDEX.md` | The index in words: everything below, in this order | You and your agent, before building anything |
| `taste.css` | A CSS variable for every value (`--ti-color-ink`, `--ti-radius-control`, `--ti-duration-ui`...) and a few classes that use only those variables | Your code |
| `specimen.html` | Every swatch, type role, component and motion, live, with the dials drawn as tracks | You, to check it looks right |
| `index.json` | The same content as data, including `dials` | Scripts and tools |
| `measured.json` | The scan it was drafted from | `taste_index.py`, when you draft again |

[`examples/warm-paper/`](../examples/warm-paper/) is a complete one, measured from an invented site.

## The sections

Each line is marked **measured** (read from the page), **estimated** (read by eye from a screenshot) or **inferred** (judgement: rewrite it if it is wrong).

1. **The notice.** The index keeps the reference's exact values, colours and font names. Using, changing or replacing them is your call and your responsibility. `check` fails if it is missing or edited.
2. **The picture.** One line that paints the look: "A studio's notebook: dark ink on cream paper, one green pencil mark per page". A picture, not adjectives. Always inferred.
3. **On the scale.** The eight dials, each with its value, confidence and the measurement behind it ([SCALE.md](SCALE.md)).
4. **Principles.** 5 to 7, each a measured fact plus why it works. The draft finds up to 13 kinds (everything is a window, colour is a place, two voices, square corners, lines not shadows, a lot of empty space, packed and efficient, something always running, quiet motion, one accent used sparingly, big headlines, warm paper, tracked capitals) and keeps the first seven. You keep or drop them and rewrite the whys.
5. **Colour.** Every colour with its jobs (ground, ink, world, accent, muted text, borders, button fill...), the share of the page area it paints and the share of the text it colours.
6. **Type.** Each role (display, text, navigation, controls, labels, small print, code) with the exact face, a free substitute, its licence status, weights, sizes, tracking, case and line height.
7. **Components.** Windows, frames, hard shadows, buttons, links, chips, navigation, cards and fields, each described from what was measured, with a count.
8. **Motion.** A feeling in one line (inferred), then the rules: UI timing and easing, loops that always run, one-shot entrances, and whether any curve overshoots.
9. **Voice.** Counts only: case, words per line, end punctuation, numbers, emoji, "you", contractions. No sentence from the site is kept.
10. **Never.** What the page never does: rounded corners, gradients, soft shadows, pure white or pure black, heavy headlines, emoji, exclamation marks, bounce. You add what the counts can't see, marked inferred.
11. **Variables.** The `:root` block of `taste.css`.
12. **What it wasn't sure about.** Every low-confidence measurement, so nobody treats a guess as a fact.
13. **One line for AGENTS.md or CLAUDE.md.** It tells every agent to read the index first. Add it only once you've chosen to follow the index.

## What is never in an index

- Logos, wordmarks and brand names. The source host is named once, only to say where the values came from.
- Imagery, illustration and icons.
- Written copy. Voice is counts.
- Font files. A face is named, with the closest free substitute (SIL Open Font License or Apache 2.0, all on Google Fonts). A face whose licence is "not known" needs your own licence before you use it.
- Brand presence. That dial is never read from someone else's site.

## Choosing one

A project can hold several indexes, one per surface or look. `taste_index.py list` shows them, `compare` sets two side by side, and `use <id> --fonts exact|free` records which one the project follows in `taste-indexes/following.json`. Nothing follows an index until you run `use`.

## Where the format comes from

The structure (a one-line picture, 5 to 7 principles with reasons, colour, type, components, motion, a Never list, a CSS file and a specimen, with measured and invented values marked apart) follows a short [video by davecto](https://www.instagram.com/p/DedDoxEujet/) that named the idea. This repo measures what that prompt asked an AI to eyeball, adds the dials, and keeps identity out.
