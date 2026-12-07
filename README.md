# Taste Index

Point your AI at a website you love and it can build in that look. This repo measures the page, writes the look down as a Taste Index, and places it on eight dials from 0 to 100, so your agent reads the rules before it builds anything new.

![Two looks, a warm paper site and a pink retro desktop site, placed side by side on the eight dials](docs/img/banner.png)

## What you get

For each look, a folder `taste-indexes/<name>/` in your project:

- **`TASTE-INDEX.md`**: a one-line picture of the look, 5 to 7 principles with the reason for each, every colour with its job, type roles with exact font names and free substitutes, components, motion, voice as counts, a Never list, and the eight dials. Every line says whether it was measured or inferred.
- **`taste.css`**: a CSS variable for every value, plus a few classes that use only those variables.
- **`specimen.html`**: every swatch, type role, component and motion, live, to check by eye.
- **`index.json`**: the same as data.

[`docs/FORMAT.md`](docs/FORMAT.md) goes through each section.

## The scale

| Dial | 0 | 100 | Read from |
|---|---|---|---|
| Roundness | sharp | soft | the corner radius on buttons and inputs |
| Density | spacious | compact | body size, control height, space between blocks, blank bands |
| Depth | flat | deep | shadows, borders, windows and frames |
| Colorfulness | monochrome | vivid | how much of the page is coloured, and how strong the accent is |
| Warmth | cool | warm | the tint of the greys |
| Energy | calm | energetic | UI timing, overshoot, loops (not from a screenshot) |
| Expression | productive | expressive | the type scale's ratio |
| Brand presence | native | brand-led | never read: that one is yours |

Two looks can then be compared by number: `taste_index.py compare warm-paper retro-os`.

![The warm-paper and retro-os examples compared dial by dial, with the biggest gaps marked](docs/img/scale.png)

[`docs/SCALE.md`](docs/SCALE.md) has the anchors behind every dial.

## Use it with an AI agent

The workflow is an [Agent Skill](https://agentskills.io): [`skills/taste-index/SKILL.md`](skills/taste-index/SKILL.md). Any agent that reads skills can run it.

**Claude Code**
```
/plugin marketplace add ckryptickunal/taste-index
/plugin install taste-index@taste-index
```
Then ask: "Make a taste index of https://example.com".

**Codex, Cursor, Gemini CLI, VS Code with Copilot and others**: copy the skill into your project.
```
git clone --depth 1 https://github.com/ckryptickunal/taste-index .ti-tmp
mkdir -p .agents/skills && cp -R .ti-tmp/skills/taste-index .agents/skills/
rm -rf .ti-tmp
```

**claude.ai**: zip the `skills/taste-index` folder and upload it in Customize > Skills (code execution must be on).

The agent asks before reading any page, measures a few pages, drafts the index, writes the picture and the reasons by looking, and shows you the result. It doesn't make your project follow an index until you pick one.

## Give it anything

A link, a capture of a page, a screenshot in any format, a folder of screens, a PDF brand book, a screen recording or a video. `extract` works out what each one is, measures what it can, and says in plain words what it skipped and why. One broken file never stops the rest.

```
python3 skills/taste-index/scripts/taste_index.py extract home.png about.jpg demo.mp4 brand.pdf --id my-look --estimate radius=8
python3 skills/taste-index/scripts/intake.py doctor     # what this machine can read, and how to add the rest
```

Pages are measured best: colours by role, type, components, motion timing. Pictures give colours, areas and layout, and you add what you see (corners, body size, depth, fonts). Videos give scenes for colour and layout, and measured cuts and movement for the Energy dial. [`docs/INPUTS.md`](docs/INPUTS.md) lists every input, what it gives, what it needs, and what to do when one fails.

## Use it by hand

Python 3.10 or newer, standard library only. Captures, code and PNG need nothing else. Other image formats, PDF and video use ffmpeg or pdftoppm if they are installed. The Python scripts make no network calls. `capture.js` opens a page only when you run it with `--capture`.

```
TI=skills/taste-index/scripts

# 1. In the browser, on a page you love: run read_page.js in the DevTools console
#    (or Playwright's page.evaluate) and save what it returns as page.json
# 2. Measure it (repeat --from-json to merge more pages of the same site)
python3 $TI/css_scan.py --from-json page.json --json > scan.json

# 3. Where does it sit on the scale?
python3 $TI/dials.py scan.json

# 4. Draft, then write what only a person can see
python3 $TI/taste_index.py draft scan.json --id warm-paper
python3 $TI/taste_index.py set warm-paper picture "A studio's notebook: dark ink on cream paper"
python3 $TI/taste_index.py set warm-paper principles        # numbered; then why N "..." or principle N --drop
python3 $TI/taste_index.py set warm-paper never "Photos that fill the whole width"
python3 $TI/taste_index.py build warm-paper && python3 $TI/taste_index.py check warm-paper

# 5. Follow it, with the exact fonts (you hold the licence) or the free substitutes
python3 $TI/taste_index.py use warm-paper --fonts free
```

Only have pictures or a video? `taste_index.py extract shot.png --id my-look --estimate radius=0 --estimate body=16` reads colours, areas, sections and blank space from the pixels and marks your estimates as estimated. When the pictures show fewer than five principles, add your own with `set my-look add-principle "Name" "what you see" "why it matters"`.

## What it keeps, and what it never takes

An index keeps the reference's exact measured values, colours and font names, and says so in a notice: what you keep or change is your call and your responsibility.

It never holds logos, brand names, imagery or written copy. Voice is counts only (case, words per line, punctuation), never sentences. Font files are never downloaded: a face is named next to the closest free substitute. Brand presence is never read from someone else's site. Name an index after the look (`warm-paper`), not the company.

## Repo layout

```
skills/taste-index/
  SKILL.md                 the workflow for agents
  scripts/read_page.js     runs in the browser; reads computed styles by role, returns JSON, sends nothing
  scripts/intake.py        sorts any input (URL, capture, code, image, PDF, video, folder); doctor and check
  scripts/capture.js       optional: opens approved URLs headless (Node and Playwright) and runs read_page.js
  scripts/css_scan.py      measures a capture, CSS files or token files
  scripts/dials.py         places a measurement on the eight dials
  scripts/taste_index.py   drafts, edits, builds, checks, compares and follows indexes
  references/scale.json    the eight dials and their maps
docs/                      FORMAT.md, SCALE.md, INPUTS.md, and img/src/ (the README images as HTML; render.py redraws them)
examples/warm-paper/       a scan and the index built from it (an invented site)
examples/retro-os/         a second look to compare with
tests/                     test_taste_index.py and test_intake.py (some need Node, ffmpeg or pdftoppm; skipped without)
```

## Where it comes from

The format follows a short [video by davecto](https://www.instagram.com/p/DedDoxEujet/) that named the idea: give your AI a written guide to a site you love before it builds anything. Here the values are measured instead of eyeballed, and the dials are added. The measuring code and the scale started in [OpenDesigner](https://github.com/ckryptickunal/OpenDesigner), a tool for making a whole design system with your own AI. This repo is the Taste Index part on its own.

## Contributing

Bug reports with a `scan.json` attached are the most useful thing you can send: they show exactly what was measured. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE).
