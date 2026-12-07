#!/usr/bin/env python3
"""Render the README images in docs/img/ from the HTML templates in this folder.

    npm install playwright && npx playwright install chromium     (once; only needed to render the images)
    python3 docs/img/src/render.py                            every image
    python3 docs/img/src/render.py banner                     only the ones whose names start with these

Each template draws one image at GitHub's README column width (1012 CSS px), rendered at 2x so it stays sharp. With
html.narrow, the same template draws a phone version (358 CSS px, *-narrow.png) that the README picks with <picture>.
The dial values come from the examples' index.json, so the pictures can't drift from what the scripts measure.
Fonts (Hanken Grotesk, Source Code Pro and Newsreader, all SIL OFL) are fetched once from Google Fonts into .cache/.
"""
import json
import pathlib
import re
import sys
import urllib.request

import subprocess

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent
ROOT = HERE.parents[2]
CACHE = HERE / ".cache"
SCALE = json.loads((ROOT / "skills/taste-index/references/scale.json").read_text())["dials"]
NAMES = {"brandPresence": "brand", "colorfulness": "colour"}
FONTS = [("hanken", "Hanken+Grotesk:wght@300..700"), ("sourcecodepro", "Source+Code+Pro:wght@400;500"),
         ("newsreader", "Newsreader:ital,wght@0,400;1,400")]
MARK = ('<svg viewBox="0 0 32 32" aria-hidden="true">'  # the swatch fan: three paint chips, a look is its colours
        '<g transform="rotate(-24 16 28.5)"><rect x="11" y="4" width="10" height="24" rx="3" fill="#222428"/></g>'
        '<g transform="rotate(24 16 28.5)"><rect x="11" y="4" width="10" height="24" rx="3" fill="#9aa8ff"/></g>'
        '<rect x="11" y="4" width="10" height="24" rx="3" fill="#2338ff"/><circle cx="16" cy="23.5" r="1.9" fill="#fcfdff"/></svg>')
# (output, template, width, scale, mode)
JOBS = [("banner.png", "banner.html", 1012, 2, ""), ("scale.png", "scale.html", 1012, 2, ""),
        ("social-preview.png", "banner.html", 1012, 1280 / 1012, "full")]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def fetch_fonts():
    """Each latin @font-face of each family into .cache, named <key>-<weight>[-italic].woff2."""
    CACHE.mkdir(exist_ok=True)
    for key, fam in FONTS:
        req = urllib.request.Request(f"https://fonts.googleapis.com/css2?family={fam}", headers={"User-Agent": UA})
        css = None
        for block in re.findall(r"/\* latin \*/\s*(@font-face\s*{[^}]*})", css or (css := urllib.request.urlopen(req).read().decode())):
            weight = re.search(r"font-weight:\s*([^;]+);", block).group(1).strip().replace(" ", "-")
            italic = "-italic" if "italic" in block else ""
            f = CACHE / f"{key}-{weight}{italic}.woff2"
            if not f.exists():
                f.write_bytes(urllib.request.urlopen(re.search(r"url\((https://[^)]+)\)", block).group(1)).read())


def index(look):
    return json.loads((ROOT / f"examples/{look}/taste-indexes/{look}/index.json").read_text())


def dials(look):
    d = index(look).get("dials") or {}
    rows = []
    for x in SCALE:
        v = d.get(x["id"])
        name = NAMES.get(x["id"], x["id"])
        if v is None:
            rows.append(f'<div class="dial off"><span class="name">{name}</span><span class="track"></span><span class="v">–</span></div>')
        else:
            rows.append(f'<div class="dial"><span class="name">{name}</span><span class="track"><span class="fill" style="width:{v}%"></span>'
                        f'<span class="t" style="left:{v}%"></span></span><span class="v">{v}</span></div>')
    return "".join(rows)


def compare(a, b):
    da, db = index(a).get("dials") or {}, index(b).get("dials") or {}
    rows = []
    for x in SCALE:
        va, vb = da.get(x["id"]), db.get(x["id"])
        name = NAMES.get(x["id"], x["id"])
        lo, hi = (min(va, vb), max(va, vb)) if va is not None and vb is not None else (None, None)
        gap = f'<span class="gap" style="left:{lo}%;width:{hi - lo}%"></span>' if lo is not None else ""
        ta = f'<span class="t" style="left:{va}%"></span>' if va is not None else ""
        tb = f'<span class="t b" style="left:{vb}%"></span>' if vb is not None else ""
        cell = lambda v: "–" if v is None else str(v)
        rows.append(f'<div class="row{" off" if va is None and vb is None else ""}"><span class="name">{name}</span>'
                    f'<span class="end l">{x["left"].split("/")[0]}</span><span class="track">{gap}{ta}{tb}</span>'
                    f'<span class="end r">{x["right"].split("/")[0]}</span><span class="v a">{cell(va)}</span><span class="v b">{cell(vb)}</span></div>')
    return "".join(rows)


def page_html(template):
    html = (HERE / template).read_text().replace("{{CSS}}", (HERE / "readme.css").read_text())
    html = html.replace("{{CACHE}}", CACHE.as_uri()).replace("{{MARK}}", MARK)
    html = re.sub(r"\{\{DIALS:([a-z0-9-]+)\}\}", lambda m: dials(m.group(1)), html)
    html = re.sub(r"\{\{COMPARE:([a-z0-9-]+),([a-z0-9-]+)\}\}", lambda m: compare(m.group(1), m.group(2)), html)
    return html


def main(prefixes):
    """Write each filled template to .build/, then shoot.js (Node and Playwright) screenshots its #canvas."""
    fetch_fonts()
    build = HERE / ".build"
    build.mkdir(exist_ok=True)
    todo = []
    for out, tpl, width, scale, mode in JOBS:
        if prefixes and not any(out.startswith(p) for p in prefixes):
            continue
        page = build / f"{out}.html"
        page.write_text(page_html(tpl).replace("<html lang=\"en\">", f"<html lang=\"en\" class=\"{mode}\">"))
        todo.append({"page": page.as_uri(), "out": str(OUT / out), "width": width, "scale": scale})
    subprocess.run(["node", str(HERE / "shoot.js"), json.dumps(todo)], check=True)


if __name__ == "__main__":
    main(sys.argv[1:])
