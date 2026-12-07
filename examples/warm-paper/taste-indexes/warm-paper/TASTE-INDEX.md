# Taste Index: warm-paper

> This index keeps the reference's exact measured values, colours and font names, as first presented. Using them, changing them or replacing them is your call and your responsibility, including any rights in what you keep. Logos, brand names, imagery and written copy are never part of it, and font files are never downloaded or shipped: a font is named, with a free substitute.

Measured from paper-studio.example (1 page, computed) on 2026-12-07; the source is named only to say where the values came from, never as part of the look. Every line says whether it was **measured** or **inferred** (judgement, rewrite it in your words if it is wrong).

## The picture

A studio's notebook: dark ink on cream paper, one green pencil mark per page *(inferred)*

## On the scale

Eight dials from 0 to 100, read from the measurements (`references/scale.json` defines them). Use them to compare looks, or to set a design system's dials.

| Dial | 0 | 100 | Here | Confidence | Read from |
|---|---|---|---|---|---|
| expression | productive | expressive | not read | - | not measured |
| brandPresence | native | brand-led | not read | - | never read: yours to decide |
| density | spacious | compact | 18 | high | body 17px, blocks 2.7 type sizes apart, 45% of the height blank |
| energy | calm | energetic | 10 | medium | only colour and opacity fades, median 160ms |
| roundness | sharp | soft | 19 | high | most common control radius 2 |
| depth | flat | deep | 8 | high | borders |
| colorfulness | monochrome | vivid | 18 | high | top accent HCT chroma 25.2, 0.3% of the page in colour |
| warmth | cool/formal | warm/friendly | 94 | high | neutral tint chroma 0.019 at hue 79 |

## Principles

1. **Warm paper, not white.** the ground is #f6f3ec *(measured)*. Why: Off-white and near-black feel printed and calm, not screen-bright. *(inferred)*
2. **A lot of empty space.** blocks of text sit 2.7 type sizes apart; 45% of the page height is blank *(measured)*. Why: Space makes each block feel considered and gives the reader time. *(inferred)*
3. **One accent, used sparingly.** #2f5d50 on coloured words, focus rings, the accent token; 0.3% of the page is in colour *(measured)*. Why: Colour is rare, so where it appears it means something. *(inferred)*
4. **Two voices.** Inter for text, navigation; Canela Text for display *(measured)*. Why: The face tells you who is speaking, so the kinds of text never blur together. *(inferred)*
5. **Corners barely softened.** 2 px on controls *(measured)*. Why: A hint of rounding takes the edge off without turning soft. *(inferred)*
6. **Lines, not shadows.** 1px borders and no shadows *(measured)*. Why: Depth comes from lines, so the page stays flat like print. *(inferred)*
7. **Motion stays quiet.** 160 ms cubic-bezier(0.4, 0, 0.2, 1), fades only *(measured)*. Why: Motion only confirms a change; it never performs. *(inferred)*

Also found, not kept: Small tracked capitals for navigation. (`taste_index.py set warm-paper principles` numbers them all.)

## Colour

| Swatch | Variable | Job | Page area | Of the text | |
|---|---|---|---|---|---|
| `#f6f3ec` near-white | `--ti-color-ground` | ground: the page itself | 99% | 0% | measured |
| `#1b1a17` near-black | `--ti-color-ink` | ink: most text; button fill | 1% | 60% | measured |
| `#6e675c` grey | `--ti-color-muted` | muted text: secondary lines and labels | 0% | 34% | measured |
| `#2f5d50` deep teal | `--ti-color-accent` | accent: coloured words, focus rings, the accent token | 0% | 6% | measured |
| `#e2dccf` light grey | `--ti-color-c-1` | rules and borders | 0% | 0% | measured |

## Type

| Role | Exact face | Free substitute | Licence | Weights | Sizes | Tracking | Case | Line height |
|---|---|---|---|---|---|---|---|---|
| display | Canela Text | Newsreader | not known | 400 | 40, 64 px | -0.01 em | as written | 1.1 |
| text | Inter | Inter | open | 400 | 17 px | 0 em | as written | 1.6 |
| navigation | Inter | Inter | open | 500 | 12 px | 0.12 em | uppercase | - |

Fonts are named, never shipped. A face whose licence is "not known" needs your own licence before you use it; otherwise use the substitute.

## Components

- **Button:** #1b1a17 fill, #f6f3ec text, no border, 2 px corners, 34 px tall, 12 px side padding, Inter 14 px 500 (2 on the page) *(measured)*
- **Navigation link:** #6e675c, Inter 12 px 500, in capitals, tracking 0.12 em (6 on the page) *(measured)*
- **Edges:** lines instead of shadows: 1px borders, no shadows anywhere *(measured)*

## Motion

**Quiet: a change fades in about 160 ms and nothing travels. If it reads as an animation, it is too much.** *(inferred)*

- Interface changes take 160 ms with cubic-bezier(0.4, 0, 0.2, 1) (eased): colour and opacity fades only; nothing moves in space *(measured: 20 transition layer(s))*
- No bounce or overshoot in any curve *(measured: every easing measured stays inside its start and end)*

## Voice

Measured from counts only: no sentence from the site is kept.

- Headlines: sentence case (6 of 6), about 5 words, 4 of 6 end with a period, no emoji *(measured)*
- Buttons and links: sentence case (12 of 12), about 2 words, never end with a period, no emoji *(measured)*
- Paragraphs: about 16 words a sentence, speaks to the reader as "you" in 1 of 9 paragraphs, contractions in 2, no exclamation marks *(measured)*

## Never

- **Corners rounder than 2 px.** controls 2 px, boxes not measured *(measured)*
- **Gradients.** no gradient on any element *(measured)*
- **Soft drop shadows.** no blurred shadow anywhere on the page *(measured)*
- **Pure white (#ffffff) or pure black (#000000).** the ground is #f6f3ec and the ink is #1b1a17 *(measured)*
- **Headlines heavier than 400.** Canela Text headlines are set at 400 *(measured)*
- **Emoji in headlines, buttons or navigation.** none in any measured headline, button or link *(measured)*
- **Exclamation marks.** none in headlines, buttons, navigation or paragraphs *(measured)*
- **Bounce or overshoot.** no measured curve passes its end value *(measured)*
- **Photos that fill the whole width.** judgement from looking at the pages *(inferred)*

## Variables

Every value above is a variable in `taste.css`; the component classes use only these. `specimen.html` shows them live.

```css
:root {
  --ti-color-ground: #f6f3ec;
  --ti-color-ink: #1b1a17;
  --ti-color-muted: #6e675c;
  --ti-color-accent: #2f5d50;
  --ti-color-c-1: #e2dccf;
  --ti-font-display: "Canela Text", "Newsreader", ui-serif, Georgia, serif;
  --ti-size-display: 40px;
  --ti-size-display-max: 64px;
  --ti-weight-display: 400;
  --ti-tracking-display: -0.01em;
  --ti-leading-display: 1.1;
  --ti-font-text: "Inter", system-ui, sans-serif;
  --ti-size-text: 17px;
  --ti-weight-text: 400;
  --ti-tracking-text: 0em;
  --ti-leading-text: 1.6;
  --ti-font-nav: "Inter", system-ui, sans-serif;
  --ti-size-nav: 12px;
  --ti-weight-nav: 500;
  --ti-tracking-nav: 0.12em;
  --ti-case-nav: uppercase;
  --ti-radius-control: 2px;
  --ti-border-width: 1px;
  --ti-color-border: #e2dccf;
  --ti-shadow: none;
  --ti-shadow-card: none;
  --ti-space-unit: 8px;
  --ti-block-gap: 2.7em;
  --ti-measure: 640px;
  --ti-duration-ui: 160ms;
  --ti-ease-ui: cubic-bezier(0.4, 0, 0.2, 1);
}
```

## For your AGENTS.md or CLAUDE.md

```
Before building any page, component or animation, read taste-indexes/warm-paper/TASTE-INDEX.md and use taste-indexes/warm-paper/taste.css; follow its principles and Never list, and ask before going against one.
```
