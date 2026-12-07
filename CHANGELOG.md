# Changelog

## Unreleased

- **`extract` reads anything** (2026-12-07). Give it URLs, page captures, code, screenshots in any format, PDFs, videos or folders. It measures what it can and gives every input a line saying it was used, skipped (and what to do) or failed (and why). `intake.py doctor` says what this machine can read.
- **Videos are measured** (2026-12-07). One frame per scene for colour and layout, plus cuts a minute and how much of the time something moves, which set the Energy dial at low confidence.
- **Pages without a browser tool** (2026-12-07). `extract --capture` opens approved URLs headless with `capture.js` (Node and Playwright), stops at login walls and bot checks, and keeps a screenshot to look at.
- **Pictures never claim there are no shadows** (2026-12-07). Without a depth estimate, a screenshot leaves the Depth dial unread and adds no "lines, not shadows" rule. Damaged or unusual PNGs now get a reason instead of a crash.
- **`set add-principle`** (2026-12-07). Write a principle by looking when the measurements found too few. It is marked inferred and kept when you draft again.

- **New README images** (2026-12-07). The banner compares two looks on the eight dials, and a second figure shows the comparison dial by dial. They are HTML in `docs/img/src/`, redrawn with `python3 docs/img/src/render.py`.
- **A second example, `retro-os`** (2026-12-07). A pink retro desktop look with windows and loops, so `compare` has something to compare with out of the box.

## 0.1.0 (2026-12-07)

- **First release.** `read_page.js`, `css_scan.py`, `dials.py` and `taste_index.py` as one Agent Skill, with the eight-dial scale in `references/scale.json`, docs, a worked example and tests. Indexes live in `taste-indexes/<id>/` in your project.
- **The scale is part of every index.** `TASTE-INDEX.md` and `specimen.html` show the look on all eight dials, with a confidence and the measurement behind each, and `compare` sets two looks side by side.
- **`use` records the choice in the project.** It writes `taste-indexes/following.json`, rebuilds `taste.css` with the exact fonts or the free substitutes, and prints the line for AGENTS.md or CLAUDE.md.
- **Depth is left unread when nothing about depth was measured.** Before, a scan with no shadow data read as "borders only".
