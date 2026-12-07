# Contributing

Thanks for taking a look. Small, focused pull requests are easiest to review.

## Reporting a wrong measurement

Attach the `scan.json` (or the `page.json` from `read_page.js`) and say which value looks wrong and what you expected. A scan holds measured values and counts, not the page's text, but check it before you post it publicly.

## Making a change

1. Python 3.10 or newer, standard library only. No new dependencies and no network calls in the Python scripts. Optional tools (ffmpeg, pdftoppm, Node with Playwright) are found on PATH, and a missing one turns into a plain message, never a crash. `capture.js` is the only file that opens a page, and only for `extract --capture`.
2. Run the tests: `python3 tests/test_taste_index.py` and `python3 tests/test_intake.py`. Tests that need Node, Playwright, ffmpeg or pdftoppm are skipped without them.
3. A new kind of input needs: a case in `intake.classify`, a branch in `taste_index.cmd_extract`, a row in `docs/INPUTS.md`, and tests for a good file and a broken one.
4. Add a test for the bug or the new behaviour. Fixtures are small captures written inside the test file.
5. If you change what the draft produces, rebuild the example and commit it:
   ```
   cd examples/warm-paper
   python3 ../../skills/taste-index/scripts/taste_index.py draft scan.json --id warm-paper
   python3 ../../skills/taste-index/scripts/taste_index.py check warm-paper
   ```
6. Add a line to `CHANGELOG.md` under "Unreleased": what changed for the person using it, in one or two sentences.

## Rules that don't bend

- An index never holds logos, brand names, imagery or written copy. Voice stays counts.
- Font files are never downloaded or shipped. A face is named next to a free substitute.
- Brand presence is never read from a reference.
- The notice is part of every index, and `check` fails without it.
- Every line in an index says whether it was measured, estimated or inferred.
- `read_page.js` only reads the page. It never sends anything anywhere.

## Changing the scale

The dials live in `skills/taste-index/references/scale.json` and are read by `scripts/dials.py`. A change to an anchor moves every index that uses it, so say in the pull request which sites you measured before and after, and what moved.

## README images

The images in `docs/img/` are HTML pages in `docs/img/src/`, drawn with the same values as the examples. Edit the HTML, then run `python3 docs/img/src/render.py` (it needs Node and Playwright, and fetches the fonts once into a git-ignored cache).
