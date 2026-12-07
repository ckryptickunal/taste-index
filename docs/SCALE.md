# The scale: eight dials

Every Taste Index places its look on eight dials. Each dial runs from 0 to 100 between two named ends, and 50 is the middle (Depth starts at 40). Two looks can then be compared by number, not only by eye: `taste_index.py compare a b`.

The dials are defined in [`skills/taste-index/references/scale.json`](../skills/taste-index/references/scale.json). The fitter is [`skills/taste-index/scripts/dials.py`](../skills/taste-index/scripts/dials.py).

## How a dial is read

Each dial was first written forwards: a dial position gives a value, such as a corner radius, a type ratio or a duration. To read a page, the fitter runs those maps backwards. It takes the measured value and finds the position that would produce it. Where a dial reads more than one measurement, the rule for combining them is below.

Every dial it reads comes with a confidence (high, medium or low) and the measurement it used. A screenshot lowers some confidences and can't read motion at all.

| Dial | 0 | 100 | Read from | From a live page | From a screenshot |
|---|---|---|---|---|---|
| Roundness | sharp | soft | the most common corner radius on buttons and inputs | high | medium |
| Density | spacious | compact | body text size and control height, plus the space between blocks of text and the share of the page left blank | high | medium |
| Depth | flat | deep | shadow layers and their strength, hard offset shadows, borders, windows and frames drawn with boxes, backdrop blur | high | medium |
| Colorfulness | monochrome | vivid | how much of the page is painted in colour, and how strong the accent is | high | high |
| Warmth | cool, formal | warm, friendly | the hue and chroma of the neutral greys | high | high |
| Energy | calm | energetic | UI transition timing, overshoot, and loops that always run | medium | not read |
| Expression | productive | expressive | the type scale's ratio, when the sizes follow one | medium | medium |
| Brand presence | native | brand-led | never read | | |

## Each dial

**Roundness.** The control radius is snapped to the nearest of 0, 2, 4, 6, 8, 12 and 16 px, then placed in the middle of that radius's band: 0 px is 6, 2 px is 19, 4 px is 31, 6 px is 42, 8 px is 54, 12 px is 70, 16 px is 86, and a full pill is 97. Cards, dialogs and menus are measured apart and don't move this dial. Links, badges and images are ignored.

**Density.** Four readings, averaged with weights. Body size counts once (13 px reads 95, 16 px reads 35, 19 px reads 5), and so does control height (32 px compact, 48 px spacious). The space around text counts 1.5 times each, measured two ways: the median gap from one block of text to the next in multiples of its type size, and the share of the page height left blank across its whole width. So small type in a lot of space reads spacious, not compact. The 1.5 weight was calibrated on seven sites.

**Depth.** First the depth model: borders only (8), a hard offset shadow with no blur (5), a ring with a faint shadow (16 to 35), tonal surfaces (45), a ladder of soft shadows (56 to 80), glass with backdrop blur (90). Inside a shadow model, the position comes from the median shadow strength: each layer's alpha, scaled down when the shadow is tight, so a sharp dark shadow doesn't read as deep.

**Colorfulness.** Three parts how much of the page is in colour, two parts the accent's strength. Strength is the accent's chroma in HCT (the colour space Material Design uses), read against anchors at 0, 10, 34 and 48 chroma. A page that is 0.3% colour with a dark green accent reads about 18. A page that is two-thirds pink reads above 75.

**Warmth.** Greys almost never are pure grey. A blue-tinted grey (slate) reads cool, toward 0. A yellow or brown-tinted grey (stone, taupe) reads warm, toward 100. A grey with no tint reads 50.

**Energy.** The median UI duration, divided by 275 ms, gives a multiplier: 0.8 reads 0 (quick, the way Linear moves), 1.0 reads 50, 1.2 reads 100. A curve that overshoots its end lifts the dial to at least 72. Colour and opacity fades alone read calm (10 or 20), however slow they are, because nothing moves. Loops that always run count by their easing, never their length: stepped 40, linear 35, eased 50, springy 68.

**Expression.** Only read when the type sizes follow a modular scale (a fixed ratio between sizes). A ratio near 1.2 reads productive, 1.25 the middle, 1.333 expressive. Hand-tuned sizes leave the dial unread. Expression also covers emphasis that one page can't show, so the confidence is never above medium.

**Brand presence.** How much a product should look like its own brand rather than the platform it runs on. Reading it from someone else's site would copy their identity, so it is never read. It starts at 50 and is yours to set.

## Using the dials

- **Compare looks.** `compare` prints both looks per dial and the mean gap on the dials both read. 0 is the same place on the scale; a gap above 30 is a different look.
- **Feed a design system.** If your design tool has its own dials or sliders, the values in `index.json` (`dials`) map onto them. The ends and definitions in `scale.json` say what each number means.
- **Check a build.** Measure your own built page the same way, then compare it with the index you follow. A dial that drifts by 20 or more is worth a look.

## Where the numbers come from

The forward maps come from published design systems (Material 3, Apple's Human Interface Guidelines, IBM Carbon and others), worked into one set of dials in [OpenDesigner](https://github.com/ckryptickunal/OpenDesigner), where this scale started. Some anchors are judgement rather than a published value: the space anchors for Density, the depth model positions and the loop easings. If a site you measure lands somewhere that looks wrong, open an issue with its `scan.json`. That is how the density weights were calibrated.
