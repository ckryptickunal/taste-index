#!/usr/bin/env python3
"""The Taste Index scale: read a measured page (css_scan.py --json output) and place it on eight dials from 0 to 100.

    python3 dials.py scan.json            the dials, each with a confidence and the measurement behind it
    python3 dials.py scan.json --json

Each dial in references/scale.json maps a dial position to a value (a corner radius, a type ratio, a duration). This
runs those maps backwards: from the measured value to the dial position that would produce it. Brand presence is never
inferred: it says how much a product should look like its own brand, which only its owner can answer.
Standard library only; no network.
"""
import argparse, json, math, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCALE_FILE = HERE.parent / "references" / "scale.json"
_SCALE = None

# Motion and depth looks that have no measured number, as dial positions (the band each look sits in).
DEPTH_HINT = {"borders": 8, "hard-offset": 5, "ring+faint-shadow": 25, "tonal": 45, "shadow-ladder": 68}
LOOP_ENERGY = {"stepped": 40, "linear": 35, "eased": 50, "springy": 68}
GENERIC_FONTS = {"system-ui", "-apple-system", "blinkmacsystemfont", "ui-sans-serif", "ui-monospace", "ui-serif", "sans-serif",
                 "serif", "monospace", "segoe ui", "helvetica neue", "arial", "sf mono", "menlo", "consolas", "liberation mono"}


def scale():
    global _SCALE
    if _SCALE is None:
        _SCALE = json.loads(SCALE_FILE.read_text(encoding="utf-8"))
    return _SCALE


def dial(did):
    return next(d for d in scale()["dials"] if d["id"] == did)


def drive(did, param):
    return next(x for x in dial(did)["drives"] if x["param"] == param)


# ---------- small utilities ----------
def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def rnd(x, nd=4):
    v = round(float(x), nd)
    return 0.0 if v == 0 else v


def snap_to(value, steps):
    return min(steps, key=lambda s: (abs(s - value), s))


# ---------- colour: sRGB, OKLCH and CAM16 chroma (the C of HCT) ----------
def _decode(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def hex_to_rgb8(hx):
    hx = hx.strip().lstrip("#")
    if len(hx) == 3:
        hx = "".join(ch * 2 for ch in hx)
    return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))


def hex_to_linear(hx):
    return tuple(_decode(v / 255) for v in hex_to_rgb8(hx))


def linear_srgb_to_oklch(r, g, b):
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def hex_to_oklch(hx):
    return linear_srgb_to_oklch(*hex_to_linear(hx))


_SRGB_TO_XYZ = ((0.4123907993, 0.3575843394, 0.1804807884),
                (0.2126390059, 0.7151686788, 0.0721923154),
                (0.0193308187, 0.1191947798, 0.9505321522))


def _mat(m, v):
    return tuple(m[i][0] * v[0] + m[i][1] * v[1] + m[i][2] * v[2] for i in range(3))


def _cam16_setup():
    """Viewing conditions as in Material Color Utilities' defaults (D65, background L* 50, average surround), so HCT
    chroma here means what it means in Material's HCT."""
    wp = (95.047, 100.0, 108.883)
    y_l50 = 100 * ((50 + 16) / 116) ** 3
    la = (200 / math.pi) * y_l50 / 100
    f, c, nc = 1.0, 0.69, 1.0
    m16 = ((0.401288, 0.650173, -0.051461), (-0.250268, 1.204414, 0.045854), (-0.002079, 0.048952, 0.953127))
    rgb_w = _mat(m16, wp)
    d = clamp(f * (1 - (1 / 3.6) * math.exp((-la - 42) / 92)), 0, 1)
    rgb_d = tuple(d * (100 / x) + 1 - d for x in rgb_w)
    k4 = (1 / (5 * la + 1)) ** 4
    fl = k4 * la + 0.1 * (1 - k4) ** 2 * (5 * la) ** (1 / 3)
    n = y_l50 / wp[1]
    z = 1.48 + math.sqrt(n)
    nbb = 0.725 / n ** 0.2

    def adapt(x):
        p = (fl * abs(x) / 100) ** 0.42
        return math.copysign(400 * p / (p + 27.13), x)
    rgb_aw = [adapt(rgb_d[i] * rgb_w[i]) for i in range(3)]
    aw = (2 * rgb_aw[0] + rgb_aw[1] + 0.05 * rgb_aw[2]) * nbb
    return dict(m16=m16, rgb_d=rgb_d, adapt=adapt, nbb=nbb, ncb=nbb, aw=aw, c=c, z=z, nc=nc, n=n)


_CAM = _cam16_setup()


def hct_chroma_of_hex(hx):
    xyz = tuple(100 * v for v in _mat(_SRGB_TO_XYZ, hex_to_linear(hx)))
    rc = _mat(_CAM["m16"], xyz)
    ra, ga, ba = (_CAM["adapt"](rc[i] * _CAM["rgb_d"][i]) for i in range(3))
    a = (11 * ra - 12 * ga + ba) / 11
    b = (ra + ga - 2 * ba) / 9
    u = (20 * ra + 20 * ga + 21 * ba) / 20
    p2 = (40 * ra + 20 * ga + ba) / 20
    hue = math.degrees(math.atan2(b, a)) % 360
    ac = p2 * _CAM["nbb"]
    if ac <= 0:
        return 0.0
    j = 100 * (ac / _CAM["aw"]) ** (_CAM["c"] * _CAM["z"])
    et = 0.25 * (math.cos(math.radians(hue) + 2) + 3.8)
    p1 = 50000 / 13 * et * _CAM["nc"] * _CAM["ncb"]
    if u + 0.305 <= 0:
        return float("inf")
    t = p1 * math.hypot(a, b) / (u + 0.305)
    alpha = (t ** 0.9) * (1.64 - 0.29 ** _CAM["n"]) ** 0.73
    return alpha * math.sqrt(j / 100)


# ---------- running the maps backwards ----------
def inverse_anchors(points, y):
    """x for a y on a piecewise-linear, monotonic anchor map."""
    pts = [(x, 120.0 if v == "max" else float(v)) for x, v in points if isinstance(v, (int, float)) or v == "max"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        lo, hi = min(y0, y1), max(y0, y1)
        if lo <= y <= hi and y1 != y0:
            return x0 + (y - y0) / (y1 - y0) * (x1 - x0)
    return pts[0][0] if abs(y - pts[0][1]) < abs(y - pts[-1][1]) else pts[-1][0]


def band_mid(did, param, value):
    """The middle of the band whose output is value (or the nearest one)."""
    best = None
    for lo, hi, out in drive(did, param)["map"]["bands"]:
        if out == value:
            return (lo + hi) // 2
        if isinstance(out, (int, float)) and isinstance(value, (int, float)):
            dist = abs(out - value)
            if best is None or dist < best[0]:
                best = (dist, (lo + hi) // 2)
    return best[1] if best else None


def _shadow_alpha(s):
    al = []
    for grp in re.findall(r"rgba?\(([^)]*)\)", s):
        parts = [p for p in re.split(r"[\s,/]+", grp.strip()) if p]
        if len(parts) >= 4:
            try:
                a = parts[3]
                al.append(float(a[:-1]) / 100 if a.endswith("%") else float(a))
            except ValueError:
                pass
    return max(al) if al else None


def shadow_strength(dep, shadows):
    """Count-weighted median shadow strength: each layer's alpha scaled by how soft it is (blur plus spread over 16 px, at
    least a quarter), so a tight shadow with a high alpha does not read as deep. White or transparent layers do not count."""
    items = []
    for lv in dep.get("levels") or []:
        a, b, sp = float(lv.get("alpha") or 0), float(lv.get("blur") or 0), float(lv.get("spread") or 0)
        if a > 0:
            items.append((a * clamp((b + max(sp, 0)) / 16, 0.25, 1.0), int(lv.get("count") or 1)))
    if not items:
        for sh in shadows or []:
            for lay in re.split(r",(?![^(]*\))", sh):
                if re.search(r"rgba?\(\s*255[\s,]+255[\s,]+255", lay) or "#fff" in lay.lower():
                    continue
                al = _shadow_alpha(lay)
                nums = [float(x) for x in re.findall(r"(-?\d*\.?\d+)px", lay)]
                blur = abs(nums[2]) if len(nums) > 2 else 0.0
                spread = nums[3] if len(nums) > 3 else 0.0
                if al:
                    items.append((al * clamp((blur + max(spread, 0)) / 16, 0.25, 1.0), 1))
    if not items:
        return None
    items.sort()
    total, acc = sum(c for _, c in items), 0
    for a, c in items:
        acc += c
        if acc * 2 >= total:
            return rnd(a, 3)
    return rnd(items[-1][0], 3)


def generic_face(name):
    return not name or str(name).lower() in GENERIC_FONTS or str(name).lower().startswith(("ui-", "sf ", "sf pro"))


def fit(scan, tag="inspiration"):
    """Place one measured look on the dials. Returns {"dials": {id: {value, confidence, basis}}, "notes": [...]}.

    tag: inspiration (a look you admire), our-product (your own product) or competitor (read only, nothing is placed)."""
    kind = scan.get("kind") or ("url" if scan.get("method") == "computed" else "code")
    conf_kind = {"url": "url", "code": "url", "figma": "figma", "screenshot": "screenshot", "pdf": "screenshot", "video": "screenshot"}.get(kind, "url")
    m = scan.get("measurements") or scan
    out, notes = {}, []

    def conf(did):
        return dial(did).get("confidence", {}).get(conf_kind, "medium")

    def add(did, value, confidence, basis):
        if value is None or confidence == "none":
            return
        out[did] = {"value": int(round(clamp(value, 0, 100))), "confidence": confidence, "basis": basis}

    # roundness: the most common control radius
    rad = (m.get("radius") or {}).get("mostCommon", m.get("controlRadius"))
    if rad is not None:
        v = 97 if rad == "full" or (isinstance(rad, (int, float)) and rad >= 999) else band_mid(
            "roundness", "radius.control", snap_to(float(rad), [0, 2, 4, 6, 8, 12, 16]))
        add("roundness", v, conf("roundness"), f"most common control radius {rad}")
    # density: body size and control height count once; the space between blocks and blank bands count 1.5 each
    ty = m.get("type") or {}
    sc = ty.get("scale") or {}
    body = m.get("bodySize") or sc.get("base")
    ctl = m.get("controlHeight")
    guesses = []
    if ctl:
        guesses.append(band_mid("density", "control.height.md", snap_to(float(ctl), [32, 40, 48])))
    if body:
        guesses.append({13: 95, 14: 78, 15: 60, 16: 35, 17: 25, 18: 15, 19: 5}.get(int(round(float(body))), 95 if float(body) < 13 else 5))
    air, blank, room = m.get("air"), m.get("blankRows"), []
    if air is not None:
        room.append(inverse_anchors([[95, 0.4], [75, 0.8], [50, 1.4], [25, 2.2], [5, 3.2]], clamp(float(air), 0.4, 3.2)))
    if blank is not None:
        room.append(inverse_anchors([[90, 0.02], [70, 0.08], [50, 0.18], [25, 0.35], [5, 0.55]], clamp(float(blank), 0.02, 0.55)))
    if guesses or room:
        add("density", (sum(guesses) + 1.5 * sum(room)) / (len(guesses) + 1.5 * len(room)), conf("density"),
            ", ".join(x for x in (f"body {float(body):g}px" if body else "", f"controls {ctl}px" if ctl else "",
                                  f"blocks {air} type sizes apart" if air is not None else "",
                                  f"{round(float(blank) * 100)}% of the height blank" if blank is not None else "") if x))
    # depth: the depth model, then how strong its shadows are
    dep = m.get("depth") or {}
    shadows = dep.get("shadows") or m.get("shadows") or []
    if m.get("backdropBlur"):
        add("depth", 90, conf("depth"), "backdrop blur on controls (glass)")
    elif (dep.get("hint") or "shadows" in dep or "shadows" in m) and not (
            m.get("method") == "estimated" and "depth" not in (m.get("estimated") or {})):  # nothing measured about depth (pixels
        # can't show a missing shadow): leave the dial unread
        hint = dep.get("hint") or ("borders" if not shadows else "shadow-ladder")
        v = DEPTH_HINT.get(hint, 40)
        al = shadow_strength(dep, shadows) or 0
        if al and hint in ("shadow-ladder", "ring+faint-shadow"):
            lo, hi = (16, 35) if hint == "ring+faint-shadow" else (56, 80)
            v = clamp(16 + (clamp(al, 0.08, 0.24) - 0.08) / 0.16 * 84, lo, hi)
        add("depth", v, conf("depth"), hint + (f", median shadow strength {al}" if al else ""))
    # colourfulness: 3 parts how much of the page is in colour, 2 parts how strong the accent is
    col = m.get("color") or {}
    accents = col.get("accents") or []
    if accents:
        top = accents[0]["hex"] if isinstance(accents[0], dict) else accents[0]
        hct = hct_chroma_of_hex(top)
        v = inverse_anchors(dial("colorfulness")["drives"][0]["map"]["points"], hct)
        hexes = [a["hex"] if isinstance(a, dict) else a for a in accents[:6]]
        hues = {round(hex_to_oklch(h)[2] / 30) for h in hexes if hex_to_oklch(h)[1] > 0.06}
        share = col.get("chromaticShare", m.get("chromaticShare"))
        if share is not None:
            av = inverse_anchors([[0, 0], [12, 0.01], [25, 0.05], [45, 0.15], [65, 0.35], [85, 0.6], [95, 0.9]], clamp(float(share), 0, 0.9))
            v = 0.6 * av + 0.4 * v
        elif len(hues) >= 3:
            v = max(v, 62)
        add("colorfulness", v, conf("colorfulness"), f"top accent HCT chroma {rnd(hct, 1)}"
            + (f", {rnd(float(share) * 100, 1)}% of the page in colour" if share is not None else f", {len(hues)} accent hue(s)"))
    # warmth: the tint of the neutral greys
    nt = col.get("neutralTint")
    if nt:
        c, h = float(nt.get("chroma", nt.get("c", 0))), float(nt.get("hue", nt.get("h", 0)) or 0)
        if c < 0.004:
            w = 50
        elif 180 <= h <= 320:  # cool: slate 0.046 (0), gray 0.027 (25)
            w = 25 - (c - 0.027) / 0.019 * 25 if c >= 0.027 else 50 - c / 0.027 * 25
        else:  # warm: stone 0.013 (75), taupe 0.021 (100)
            w = 50 + c / 0.013 * 25 if c <= 0.013 else 75 + (c - 0.013) / 0.008 * 25
        add("warmth", w, conf("warmth"), f"neutral tint chroma {c:g} at hue {h:g}")
    # expression: only from a modular type ratio
    r = sc.get("ratio")
    if r and (sc.get("meanLogResidual") or 0) < 0.03:
        add("expression", band_mid("expression", "type.ratio", min([1.2, 1.25, 1.333], key=lambda x: abs(x - r))), "medium",
            f"modular type ratio {r} (partly: expression also covers emphasis)")
    elif r:
        notes.append("Type sizes are hand-tuned, not a modular ratio: Expression is left unread.")
    # energy: UI timing, then loops by their easing
    mo = m.get("motion") or {}
    loops = mo.get("loops") or {}
    if (mo.get("durationMultiplier") or loops.get("count")) and conf("energy") != "none":
        v, why = None, []
        if mo.get("durationMultiplier") and mo.get("fadesOnly"):
            v = 10 if float(mo.get("median") or 0) <= 200 else 20
            why.append(f"only colour and opacity fades, median {float(mo.get('median') or 0):g}ms")
        elif mo.get("durationMultiplier"):
            v = inverse_anchors(drive("energy", "motion.durationMultiplier")["map"]["points"], clamp(float(mo["durationMultiplier"]), 0.8, 1.2))
            eas = " ".join(str(e) for e in mo.get("easings") or [])
            if mo.get("overshoot") or re.search(r"cubic-bezier\([^)]*,\s*1\.\d+", eas):
                v = max(v, 72)
            why.append(f"median duration {float(mo.get('median') or 0):g}ms")
        if (loops.get("count") or 0) >= 3 or (loops.get("count") and v is None):
            lv = LOOP_ENERGY.get(loops.get("character"), 40)
            v = lv if v is None else max(v, lv)
            why.append(f"{loops['count']} loop(s) always running, {loops.get('character')}")
        add("energy", v, conf("energy") if mo.get("durationMultiplier") else "low", "; ".join(why))
    vm = m.get("videoMotion")
    if vm and "energy" not in out and vm.get("energy") is not None:
        add("energy", vm["energy"], "low", f"video: {vm.get('cutsPerMinute')} cuts a minute, moving {round(float(vm.get('movingShare') or 0) * 100)}% "
            "of the time (how a film is cut, not how the interface moves)")
    notes.append("Brand presence is never inferred: it starts at 50 and is yours to decide.")
    if tag == "competitor":
        out = {}
        notes.insert(0, "Competitor: read only to see what the category shares; nothing is placed on the dials.")
    return {"dials": out, "notes": notes}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scan", help="css_scan.py --json output")
    ap.add_argument("--tag", default="inspiration", choices=["inspiration", "our-product", "competitor"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = fit(json.loads(Path(a.scan).read_text(encoding="utf-8")), a.tag)
    if a.json:
        print(json.dumps(res, indent=1))
        return
    for d in scale()["dials"]:
        x = res["dials"].get(d["id"])
        if x:
            print(f"{d['id']:13s} {x['value']:3d}   {d['left']} <-> {d['right']}   ({x['confidence']}: {x['basis']})")
        else:
            print(f"{d['id']:13s}   -   not read")
    for n in res["notes"]:
        print("note: " + n)


if __name__ == "__main__":
    sys.exit(main())
