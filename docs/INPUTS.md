# Inputs

Give `extract` whatever you have. It works out what each input is and measures what it can. Every input then gets a line in the output:

- **used:** measured.
- **skipped:** it says what to do instead.
- **failed:** it says why.

One bad file never stops the rest.

```
python3 skills/taste-index/scripts/taste_index.py extract <anything>... --id <look> [--estimate ...] [--capture]
python3 skills/taste-index/scripts/intake.py doctor          what this machine can read
python3 skills/taste-index/scripts/intake.py check <input>...   what each input is, before reading anything
```

## What each input gives

| Input | How it is read | What it gives | What it can't give |
|---|---|---|---|
| **A URL, with a browser tool** | Your browser tool runs `read_page.js` on the open page. You save the JSON and give that file to `extract`. | Everything the browser drew: colours by role and area, type roles, components, motion timing, voice as counts. | Hover, focus and open states that need a click. Canvas drawing. |
| **A URL, without a browser tool** | `extract --capture` opens it with `capture.js`, using Node and Playwright. The page loads headless, with no cookies, then scrolls down and back, then `read_page.js` runs. | The same as above, plus a screenshot to look at. | Pages behind a login, a paywall or a bot check. The script stops there and says so. It never signs in. |
| **A saved page** (`file://…/page.html`) | The same as `--capture`. | The same as a URL. | Styles the saved copy left behind. |
| **A capture** (`page.json`) | Used as it is. Several captures of one site merge. | The full measurement. | Nothing more. |
| **CSS, token or code files, or a repo folder** | Values are read as declared in the files. | Colours, sizes, radii, shadows, timing, fonts. | What the page actually shows: area shares, sections and voice. Motion and states may be missing. |
| **PNG screenshot** | Read from the pixels. The standard library is enough. | Colour area shares, the page ground, sections, whitespace and blank bands. | Fonts, exact sizes, radii, depth and motion. You add those with `--estimate`. |
| **JPEG, WebP, HEIC, AVIF, TIFF, BMP, 16-bit PNG** | Converted to PNG first, with ffmpeg or macOS `sips`. Then read like a screenshot. | The same as a PNG. JPEG shifts colours by a few steps. | The same as a PNG. |
| **PDF** (a brand book, a deck) | The first 6 pages become pictures, with `pdftoppm` or `sips`. | The same as screenshots, merged. | The same as a PNG. Locked or damaged PDFs fail with a reason. |
| **Video** (MP4, MOV, WebM, MKV…) or **animated GIF** | ffmpeg reads small grey frames, 5 a second, for up to 5 minutes. It finds the cuts, takes one full frame from the middle of each scene (up to 12) and reads those like screenshots. | Colours and layout from the scenes. Measured motion: cuts a minute, the share of time something moves, the longest still. These set the Energy dial, at low confidence. | Interface timing (a screen recording counts scrolling as movement), fonts and sizes. |
| **A Figma link** | Not read directly. | | Export the frames as PNG and give those, or use a Figma tool. |
| **A folder** | Opened. Each screenshot, video, PDF and capture inside is read by its kind, and the code files count as one input. `node_modules`, `.git` and build folders are left out. | Whatever is inside. | |

When a page capture or code is given together with pictures, the capture or code is what gets measured. The pictures are kept, in `taste-indexes/_scans/<look>.intake/`, for you to look at.

## Estimates: what you add by looking

Pixels can't name a font, and they can't measure a corner or prove that no shadow exists. For pictures and video frames, look at them and add what you see:

```
--estimate radius=8            corner radius of buttons and inputs, in px, or full for pills
--estimate body=16             body text size in px
--estimate depth=borders       flat, borders, hard-offset, shadow-ladder, ring+faint-shadow or glass
--estimate font="Inter"        a font you recognise (repeat for more)
--estimate accent=#2338ff      the colour that does the clicking
```

Each estimate is marked **estimated** in the index. Without a depth estimate, the Depth dial is left unread. It never reads as "flat" just because nothing was seen. When the measurements find fewer than 5 principles, as often happens with pictures, write the rest by looking:

```
taste_index.py set <look> add-principle "Flat colour per section" "each band is one solid colour, edge to edge" "you always know where you are"
```

A principle added this way is marked inferred and kept when you draft again.

## What this machine needs

`intake.py doctor` prints what this machine can read and how to add each missing piece. Python 3.10 alone reads captures, code and PNG.

| Tool | Reads | Install |
|---|---|---|
| ffmpeg (with ffprobe) | other image formats, 16-bit PNG, video, animated GIF, scaling large images down | `brew install ffmpeg`, `apt install ffmpeg` |
| pdftoppm | PDF | `brew install poppler`, `apt install poppler-utils` |
| Node and Playwright | `--capture` | `npm i -D playwright && npx playwright install chromium` |

On macOS, `sips` is built in and covers HEIC, JPEG and the first page of a PDF without ffmpeg.

## When something fails

| Message | What to do |
|---|---|
| `the file looks damaged, cut short or not an image` | Save or export it again. |
| `this PNG is 16-bit or interlaced` | Install ffmpeg, or re-save it as an ordinary PNG. |
| `needs ffmpeg` / `needs pdftoppm` | Install it (table above), or convert the file to PNG. |
| `a login wall or bot check is in the way` | Open the page yourself and give a screenshot, or a capture saved from your own browser. |
| `the network here blocked the site` | The same: capture it where the site opens. |
| `A page capture is incomplete` | Run `read_page.js` again and save the whole output, exactly as it was returned. |
| `Nothing could be measured from these inputs` | Each input line above it says what to fix. |
