# Taste Index: retro-os

> This index keeps the reference's exact measured values, colours and font names, as first presented. Using them, changing them or replacing them is your call and your responsibility, including any rights in what you keep. Logos, brand names, imagery and written copy are never part of it, and font files are never downloaded or shipped: a font is named, with a free substitute.

Measured from retro-desk.example (1 page, computed) on 2026-12-07; the source is named only to say where the values came from, never as part of the look. Every line says whether it was **measured** or **inferred** (judgement, rewrite it in your words if it is wrong).

## The picture

An early-80s desktop pinned to flat pink paper, every box a window *(inferred)*

## On the scale

Eight dials from 0 to 100, read from the measurements (`references/scale.json` defines them). Use them to compare looks, or to set a design system's dials.

| Dial | 0 | 100 | Here | Confidence | Read from |
|---|---|---|---|---|---|
| expression | productive | expressive | not read | - | not measured |
| brandPresence | native | brand-led | not read | - | never read: yours to decide |
| density | spacious | compact | 52 | high | body 22px, blocks 0.63 type sizes apart, 17% of the height blank |
| energy | calm | energetic | 35 | medium | only colour and opacity fades, median 500ms; 10 loop(s) always running, linear |
| roundness | sharp | soft | 6 | high | most common control radius 0 |
| depth | flat | deep | 8 | high | borders |
| colorfulness | monochrome | vivid | 82 | high | top accent HCT chroma 48.7, 66.0% of the page in colour |
| warmth | cool/formal | warm/friendly | not read | - | not measured |

## Principles

1. **Everything is a window.** 8 boxes carry a #1e1e1e title bar and 1px #1e1e1e border *(measured)*. Why: Boxes that read as windows make content feel like working software on a desktop, not a page of marketing. *(inferred)*
2. **Colour is a place.** 3 full-width sections, each one flat colour (#f386a1 55%, #1e1e1e 18%, #03aa5c 8%), hard cuts, no gradients *(measured)*. Why: A flat colour per section tells you where you are before you read a word. *(inferred)*
3. **Two voices.** Die Grotesk C for text, display; JetBrains Mono for machine decoration *(measured)*. Why: The face tells you who is speaking, so the kinds of text never blur together. *(inferred)*
4. **Square corners.** buttons, fields and boxes are all 0 px *(measured)*. Why: Square corners keep the grid exact and the look printed. *(inferred)*
5. **Lines, not shadows.** 1px drawn borders and no shadows *(measured)*. Why: Depth comes from lines, so the page stays flat like print. *(inferred)*
6. **Something small is always running.** 10 loop(s), linear *(measured)*. Why: Constant small motion makes the page feel like a machine that is switched on. *(inferred)*
7. **Big, confident headlines.** the largest headline is 6.82 times the body size *(measured)*. Why: One confident statement does the work of a picture. *(inferred)*

## Colour

| Swatch | Variable | Job | Page area | Of the text | |
|---|---|---|---|---|---|
| `#f386a1` pink | `--ti-color-world` | world: a full-width section colour (1 section, 55% of the height); accent: large areas, buttons; button fill | 58% | 0% | measured |
| `#1e1e1e` near-black | `--ti-color-ink` | world: a full-width section colour (1 section, 18% of the height); ink: most text; window title bars; window borders; rules and borders | 19% | 70% | measured |
| `#fefefe` near-white | `--ti-color-ground` | ground: the page itself | 13% | 0% | measured |
| `#03aa5c` green | `--ti-color-world-2` | world: a full-width section colour (1 section, 8% of the height) | 8% | 0% | measured |
| `#3d3d3d` dark grey | `--ti-color-muted` | muted text: secondary lines and labels | 0% | 30% | measured |
| `#c4c4c4` light grey | `--ti-color-c-1` | the 3px frame band inside windows | 0% | 0% | measured |

## Type

| Role | Exact face | Free substitute | Licence | Weights | Sizes | Tracking | Case | Line height |
|---|---|---|---|---|---|---|---|---|
| display | Die Grotesk C | Inter Tight | not known | 500 | 150, 64 px | 0 em | capitalize | 0.8 |
| text | Die Grotesk C | Inter | not known | 400 | 22 px | 0 em | as written | 1.2 |
| machine decoration | JetBrains Mono | JetBrains Mono | open | 300 | 12 px | 0 em | as written | - |

Fonts are named, never shipped. A face whose licence is "not known" needs your own licence before you use it; otherwise use the substitute.

## Components

- **Window:** 1px #1e1e1e border, a #1e1e1e title bar 20 px tall, a #c4c4c4 body, square corners (8 on the page) *(measured)*
- **Frame:** a 3px band of #c4c4c4 on three sides inside a box, drawn with stacked boxes, no blur (5) *(measured)*
- **Button:** #f386a1 fill, #111111 text, no border, square corners, 36 px tall, 12 px side padding, Die Grotesk C Medium 16 px 500 (2 on the page) *(measured)*
- **Edges:** lines instead of shadows: 1px drawn borders, no shadows anywhere *(measured)*

## Motion

**Mechanical and constant: small things run on plain loops, and interface changes are simple fades.** *(inferred)*

- Interface changes take 500 ms with cubic-bezier(0.12, 0.23, 0.5, 1) (eased): colour and opacity fades only; nothing moves in space *(measured: 7 transition layer(s))*
- No bounce or overshoot in any curve *(measured: every easing measured stays inside its start and end)*
- Something is always running: 10 loop(s), linear, 2 s *(measured: animations that repeat forever (or run 2 s or longer, more than once): ambient motion, not UI timing)*

## Voice

Measured from counts only: no sentence from the site is kept.

- Headlines: Title Case (8 of 11), about 4.4 words, 2 of 11 end with a period, numbers in 3 of 11, no emoji *(measured)*
- Buttons and links: Title Case (15 of 25), about 3.1 words, never end with a period, no emoji *(measured)*
- Paragraphs: about 12.6 words a sentence, speaks to the reader as "you" in 3 of 14 paragraphs, contractions in 3, no exclamation marks *(measured)*

## Never

- **Rounded corners.** every measured button, field and box is square *(measured)*
- **Gradients.** no gradient on any element; sections change with hard cuts *(measured)*
- **Soft drop shadows.** no blurred shadow anywhere on the page *(measured)*
- **Pure white (#ffffff) or pure black (#000000).** the ground is #fefefe and the ink is #1e1e1e *(measured)*
- **Headlines heavier than 500.** Die Grotesk C headlines are set at 500 *(measured)*
- **Emoji in headlines, buttons or navigation.** none in any measured headline, button or link *(measured)*
- **Exclamation marks.** none in headlines, buttons, navigation or paragraphs *(measured)*
- **Bounce or overshoot.** no measured curve passes its end value *(measured)*

## Variables

Every value above is a variable in `taste.css`; the component classes use only these. `specimen.html` shows them live.

```css
:root {
  --ti-color-world: #f386a1;
  --ti-color-ink: #1e1e1e;
  --ti-color-ground: #fefefe;
  --ti-color-world-2: #03aa5c;
  --ti-color-muted: #3d3d3d;
  --ti-color-c-1: #c4c4c4;
  --ti-color-accent: var(--ti-color-world);
  --ti-font-display: "Die Grotesk C", "Inter Tight", system-ui, sans-serif;
  --ti-size-display: 150px;
  --ti-weight-display: 500;
  --ti-tracking-display: 0em;
  --ti-leading-display: 0.8;
  --ti-case-display: capitalize;
  --ti-font-text: "Die Grotesk C", "Inter", system-ui, sans-serif;
  --ti-size-text: 22px;
  --ti-weight-text: 400;
  --ti-tracking-text: 0em;
  --ti-leading-text: 1.2;
  --ti-font-machine: "JetBrains Mono", ui-monospace, monospace;
  --ti-size-machine: 12px;
  --ti-weight-machine: 300;
  --ti-tracking-machine: 0em;
  --ti-radius-control: 0px;
  --ti-radius-container: 0px;
  --ti-border-width: 1px;
  --ti-color-border: #1e1e1e;
  --ti-shadow: none;
  --ti-shadow-card: none;
  --ti-frame-band: 3px;
  --ti-window-bar-height: 20px;
  --ti-block-gap: 0.63em;
  --ti-measure: 600px;
  --ti-duration-ui: 500ms;
  --ti-ease-ui: cubic-bezier(0.12, 0.23, 0.5, 1);
  --ti-duration-loop: 2000ms;
  --ti-ease-loop: linear;
}
```

## What I was not sure about

- motionMedianMs: low confidence (CSS transitions and Web Animations only; canvas drawing and states that need interaction are not visible)

## For your AGENTS.md or CLAUDE.md

```
Before building any page, component or animation, read taste-indexes/retro-os/TASTE-INDEX.md and use taste-indexes/retro-os/taste.css; follow its principles and Never list, and ask before going against one.
```
