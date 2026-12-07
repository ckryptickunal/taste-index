#!/usr/bin/env python3
"""Intake: hand the Taste Index anything (a URL, a saved page capture, CSS or token files, a folder, screenshots in
any format, a PDF, a screen recording or a video) and it says what each input is, what can be measured from it, and
what this machine needs to do so. It never stops at the first input it can't read: each one gets a plain reason.

    python3 intake.py doctor                     what this machine can do (Node, Playwright, ffmpeg, PDF tools)
    python3 intake.py check <input>...           what each input is and how it will be read; reads nothing yet

Used by taste_index.py extract. Standard library only. Optional tools are found on PATH and used when present:
ffmpeg and ffprobe (images other than PNG, video, animated GIF), pdftoppm or sips (PDF), Node with Playwright
(capture.js, for a URL when no browser tool is at hand). This file makes no network calls.
"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".avif", ".heic", ".heif"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".mpg", ".mpeg", ".ogv", ".3gp"}
CODE_EXT = {".css", ".scss", ".less", ".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "vendor", "coverage", "taste-indexes"}
MAX_FRAMES = 12          # frames measured from one video, one per scene
MAX_SECONDS = 300        # a longer video is read for its first five minutes
MAX_WIDTH = 1600         # wider images are scaled down before measuring (the pure-Python PNG reader is slow)


class IntakeError(Exception):
    """An input that can't be read, with a reason the person can act on."""


# ---------- what this machine has ----------
def _run(cmd, timeout=60, binary=False):
    return subprocess.run(cmd, capture_output=True, timeout=timeout, text=not binary)


def doctor():
    """Which optional tools are on this machine, and what each one unlocks."""
    node = shutil.which("node")
    pw = False
    if node:
        try:
            pw = _run([node, "-e", "require('playwright')"], timeout=20).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            pw = False
    has = {"python": sys.version.split()[0], "node": bool(node), "playwright": pw, "ffmpeg": bool(shutil.which("ffmpeg")),
           "ffprobe": bool(shutil.which("ffprobe")), "pdftoppm": bool(shutil.which("pdftoppm")), "sips": bool(shutil.which("sips"))}
    can = {
        "page capture (read_page.js output)": True,
        "CSS, token and code files": True,
        "PNG screenshots": True,
        "JPEG, WebP, GIF, HEIC, TIFF, AVIF and 16-bit PNG": has["ffmpeg"] or has["sips"],
        "video and animated GIF (scenes and measured motion)": has["ffmpeg"] and has["ffprobe"],
        "PDF pages": has["pdftoppm"] or has["sips"],
        "URL without a browser tool (capture.js)": has["node"] and has["playwright"],
    }
    fix = {
        "JPEG, WebP, GIF, HEIC, TIFF, AVIF and 16-bit PNG": "install ffmpeg (brew install ffmpeg, apt install ffmpeg), or save the image as PNG",
        "video and animated GIF (scenes and measured motion)": "install ffmpeg, which includes ffprobe",
        "PDF pages": "install poppler (brew install poppler, apt install poppler-utils), or export the pages as PNG",
        "URL without a browser tool (capture.js)": "use a browser tool with read_page.js instead, or: npm i -D playwright && npx playwright install chromium",
    }
    return {"tools": has, "can": can, "fix": {k: v for k, v in fix.items() if not can[k]}}


# ---------- what an input is ----------
def classify(item):
    """{"input", "kind", "how", "needs"}: kind is url, figma, page-capture, scan, code, png, image, video, pdf, folder,
    missing or unknown. Reads at most the first bytes of a file."""
    s = str(item).strip()
    if re.match(r"^(https?|file)://", s, re.I):
        if re.search(r"(^|\.)figma\.com/", s, re.I):
            return {"input": s, "kind": "figma", "how": "export the frames as PNG (or use a Figma tool) and give those", "needs": None}
        return {"input": s, "kind": "url", "how": "a browser tool runs read_page.js, or capture.js with --capture", "needs": None}
    p = Path(s).expanduser()
    if not p.exists():
        return {"input": s, "kind": "missing", "how": "no such file or folder", "needs": None}
    if p.is_dir():
        return {"input": s, "kind": "folder", "how": "each file inside is read by its kind", "needs": None}
    ext = p.suffix.lower()
    try:
        with p.open("rb") as fh:
            head = fh.read(4096)
    except OSError as e:
        return {"input": s, "kind": "unknown", "how": f"can't be opened ({e.strerror})", "needs": None}
    if not head:
        return {"input": s, "kind": "unknown", "how": "the file is empty", "needs": None}
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return {"input": s, "kind": "png", "how": "colours, areas, sections and space from the pixels", "needs": None}
    if head[:5] == b"%PDF-" or ext == ".pdf":
        return {"input": s, "kind": "pdf", "how": "each page (up to 6) as an image", "needs": "pdftoppm or sips"}
    if ext == ".gif" or head[:6] in (b"GIF87a", b"GIF89a"):
        return {"input": s, "kind": "gif", "how": "one frame if still; scenes and motion if animated", "needs": "ffmpeg"}
    if ext in IMAGE_EXT or head[:3] == b"\xff\xd8\xff" or head[8:12] in (b"WEBP", b"avif", b"heic", b"heix", b"mif1"):
        return {"input": s, "kind": "image", "how": "converted to PNG, then read like a screenshot", "needs": "ffmpeg or sips"}
    if ext in VIDEO_EXT or head[4:8] == b"ftyp" or head[:4] == b"\x1a\x45\xdf\xa3":
        return {"input": s, "kind": "video", "how": "one frame per scene for colour and layout; cuts and movement for energy", "needs": "ffmpeg"}
    if ext == ".json":
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, str):
                data = json.loads(data)
        except (ValueError, UnicodeDecodeError):
            return {"input": s, "kind": "unknown", "how": "a .json file that isn't valid JSON", "needs": None}
        if isinstance(data, dict) and "summary" in data and "color" in data:
            return {"input": s, "kind": "scan", "how": "css_scan.py output, used as it is", "needs": None}
        if isinstance(data, dict) and "values" in data and ("surfaces" in data or data.get("method") == "computed"):
            return {"input": s, "kind": "page-capture", "how": "read_page.js output: the full measurement", "needs": None}
        return {"input": s, "kind": "code", "how": "token or config values (declared values only)", "needs": None}
    if ext in CODE_EXT or p.name.startswith("tailwind.config") or p.name.endswith(".tokens.json"):
        return {"input": s, "kind": "code", "how": "declared values only: motion and states may be missing", "needs": None}
    return {"input": s, "kind": "unknown", "how": f"not a kind the Taste Index reads ({ext or 'no extension'})", "needs": None}


def expand(items):
    """Folders become the files inside them that the Taste Index reads; a folder of code stays one item."""
    out = []
    for it in items:
        c = classify(it)
        if c["kind"] != "folder":
            out.append(c)
            continue
        files = sorted(f for f in Path(it).expanduser().rglob("*") if f.is_file() and not (set(f.parts) & SKIP_DIRS)
                       and not f.name.startswith("."))
        media = [classify(f) for f in files if f.suffix.lower() in IMAGE_EXT | VIDEO_EXT | {".pdf"}
                 or (f.suffix.lower() == ".json" and classify(f)["kind"] in ("page-capture", "scan"))]
        has_code = any(f.suffix.lower() in CODE_EXT or f.name.endswith(".tokens.json") or f.name.startswith("tailwind.config") for f in files)
        out += media
        if has_code:
            out.append({"input": str(it), "kind": "code", "how": "the CSS, token and code files in this folder", "needs": None})
        if not media and not has_code:
            out.append({"input": str(it), "kind": "unknown", "how": "a folder with nothing the Taste Index reads", "needs": None})
    return out


# ---------- images ----------
def _ffmpeg():
    f = shutil.which("ffmpeg")
    if not f:
        raise IntakeError("needs ffmpeg (brew install ffmpeg, apt install ffmpeg), or save it as PNG and give that")
    return f


def png_size(path):
    with Path(path).open("rb") as fh:
        data = fh.read(32)
    if data[:8] != b"\x89PNG\r\n\x1a\n" or len(data) < 24:
        return None
    import struct
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def png_plain(path):
    """True when the pure-Python reader handles this PNG: 8-bit, not interlaced."""
    with Path(path).open("rb") as fh:
        data = fh.read(32)
    return len(data) >= 29 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[24] == 8 and data[28] == 0


def to_png(src, dst, max_width=MAX_WIDTH):
    """Any still image as an 8-bit PNG at most max_width wide. Returns (path, scale) where scale = new width / old width."""
    src, dst = Path(src), Path(dst)
    size = png_size(src)
    if size and png_plain(src) and size[0] <= max_width:
        return src, 1.0
    ff = shutil.which("ffmpeg")
    if ff:
        vf = f"scale='min({max_width},iw)':-2:flags=area,format=rgb24"
        r = _run([ff, "-v", "error", "-y", "-i", str(src), "-frames:v", "1", "-vf", vf, str(dst)], timeout=120)
        if r.returncode == 0 and dst.exists() and dst.stat().st_size:
            new = png_size(dst)
            return dst, (new[0] / size[0]) if size and new else 1.0
        if size and png_plain(src):  # ffmpeg failed on a PNG we can read anyway: read it at full size
            return src, 1.0
        raise IntakeError("ffmpeg could not read a picture from it: the file looks damaged, cut short or not an image. Save it again as PNG")
    if shutil.which("sips"):
        r = _run(["sips", "-s", "format", "png", "-Z", str(max_width), str(src), "--out", str(dst)], timeout=120)
        if r.returncode == 0 and dst.exists():
            return dst, 1.0
        raise IntakeError("macOS sips could not convert it. Save it as PNG and give that")
    if size and png_plain(src):
        return src, 1.0
    if size:
        raise IntakeError("this PNG is 16-bit or interlaced. Re-save it as an ordinary 8-bit PNG, or install ffmpeg")
    raise IntakeError("only PNG can be read without ffmpeg. Install ffmpeg, or save the image as PNG")


def pdf_pages(src, outdir, pages=6):
    """The first pages of a PDF as PNGs."""
    outdir = Path(outdir)
    if shutil.which("pdftoppm"):
        r = _run(["pdftoppm", "-png", "-r", "72", "-f", "1", "-l", str(pages), str(src), str(outdir / "page")], timeout=180)
        out = sorted(outdir.glob("page*.png"))
        if r.returncode == 0 and out:
            return out
        raise IntakeError("pdftoppm could not read it. Is the PDF password-protected or damaged? Export the pages as PNG instead")
    if shutil.which("sips"):
        dst = outdir / "page-1.png"
        if _run(["sips", "-s", "format", "png", str(src), "--out", str(dst)], timeout=120).returncode == 0 and dst.exists():
            return [dst]
    raise IntakeError("reading a PDF needs pdftoppm (brew install poppler, apt install poppler-utils). Or export the pages as PNG")


# ---------- video ----------
def probe(src):
    """{"duration", "width", "height", "fps", "frames"} from ffprobe, or an IntakeError."""
    fp = shutil.which("ffprobe")
    if not fp:
        raise IntakeError("needs ffprobe, which comes with ffmpeg (brew install ffmpeg, apt install ffmpeg)")
    r = _run([fp, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate,nb_frames,duration:format=duration",
              "-of", "json", str(src)], timeout=60)
    try:
        info = json.loads(r.stdout or "{}")
    except ValueError:
        info = {}
    st = (info.get("streams") or [None])[0]
    if r.returncode != 0 or not st:
        raise IntakeError("this file has no video picture ffmpeg can read (an audio file, or damaged?)")
    num, _, den = str(st.get("avg_frame_rate") or "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    dur = st.get("duration") or (info.get("format") or {}).get("duration")
    try:
        dur = float(dur)
    except (TypeError, ValueError):
        dur = 0.0
    frames = int(st["nb_frames"]) if str(st.get("nb_frames", "")).isdigit() else (round(dur * fps) if dur and fps else 0)
    return {"duration": round(dur, 2), "width": st.get("width"), "height": st.get("height"), "fps": round(fps, 2), "frames": frames}


CUT, MOVE, SAMPLE_FPS, W, H = 26.0, 1.5, 5, 64, 36


def _anchor(points, x):
    """Piecewise-linear: points are (dial, value) with value rising."""
    if x <= points[0][1]:
        return points[0][0]
    for (d0, v0), (d1, v1) in zip(points, points[1:]):
        if x <= v1:
            return d0 + (d1 - d0) * (x - v0) / (v1 - v0)
    return points[-1][0]


def motion_from_frames(frames, fps=SAMPLE_FPS):
    """Cuts, movement and holds from small grey frames (bytes of W*H each), sampled at fps.
    A cut is a frame that changes a lot at once; movement is a smaller change between frames that are not cuts."""
    diffs = []
    for a, b in zip(frames, frames[1:]):
        diffs.append(sum(abs(x - y) for x, y in zip(a, b)) / len(a))
    seconds = len(frames) / fps if frames else 0
    cut_at = [i + 1 for i, d in enumerate(diffs) if d >= CUT]
    moving = [d for d in diffs if MOVE <= d < CUT]
    still_runs, run = [], 0
    for d in diffs:
        if d < MOVE:
            run += 1
        else:
            if run:
                still_runs.append(run)
            run = 0
    if run:
        still_runs.append(run)
    shots = [b - a for a, b in zip([0] + cut_at, cut_at + [len(frames)]) if b > a]
    per_min = len(cut_at) / (seconds / 60) if seconds else 0.0
    share = len(moving) / len(diffs) if diffs else 0.0
    level = sorted(moving)[len(moving) // 2] if moving else 0.0
    m = {"seconds": round(seconds, 1), "cuts": len(cut_at), "cutsPerMinute": round(per_min, 1),
         "averageShot": round(sum(shots) / len(shots) / fps, 1) if shots else None,
         "movingShare": round(share, 3), "movementLevel": round(level, 1),
         "longestHold": round(max(still_runs) / fps, 1) if still_runs else 0.0,
         "cutTimes": [round(i / fps, 2) for i in cut_at]}
    # energy: half from how often the picture cuts, half from how much of the time something moves
    cut_score = _anchor([(8, 0), (20, 3), (40, 10), (60, 20), (80, 35), (95, 60)], per_min)
    move_score = _anchor([(5, 0), (20, 0.1), (40, 0.3), (60, 0.55), (80, 0.8), (92, 0.95)], share)
    m["energy"] = round(0.5 * cut_score + 0.5 * move_score)
    return m


def video_motion(src, info=None):
    """Measured motion of a video or animated GIF: small grey frames at 5 per second through ffmpeg."""
    ff = _ffmpeg()
    info = info or probe(src)
    r = _run([ff, "-v", "error", "-t", str(MAX_SECONDS), "-i", str(src), "-an", "-vf", f"fps={SAMPLE_FPS},scale={W}:{H}:flags=area,format=gray",
              "-f", "rawvideo", "-"], timeout=600, binary=True)
    if r.returncode != 0 or not r.stdout:
        raise IntakeError("ffmpeg could not decode the picture: the video looks damaged or uses a codec this ffmpeg lacks. Re-export it as MP4 (H.264)")
    size = W * H
    frames = [r.stdout[i:i + size] for i in range(0, len(r.stdout) - size + 1, size)]
    m = motion_from_frames(frames)
    m["duration"] = info.get("duration")
    m["readSeconds"] = min(float(info.get("duration") or m["seconds"]), MAX_SECONDS)
    return m


def scene_times(motion, duration, n=MAX_FRAMES):
    """The middle of each scene (between cuts); long scenes and a cut-free video get evenly spaced picks."""
    dur = float(duration or motion.get("seconds") or 0)
    if dur <= 0:
        return [0.0]
    edges = [0.0] + [t for t in motion.get("cutTimes", []) if 0 < t < dur] + [dur]
    shots = sorted(((b - a, a, b) for a, b in zip(edges, edges[1:]) if b - a >= 0.4), reverse=True)[:n]
    times = sorted(round((a + b) / 2, 2) for _, a, b in shots)
    if len(times) < min(n, 4):  # few scenes: also sample across the whole video
        k = min(n, max(3, int(dur // 5)))
        times = sorted(set(times) | {round(dur * (i + 0.5) / k, 2) for i in range(k)})[:n]
    return times


def video_frames(src, outdir, times, width=960):
    """One PNG per time."""
    ff, out = _ffmpeg(), []
    for i, t in enumerate(times):
        dst = Path(outdir) / f"frame-{i + 1:02d}.png"
        r = _run([ff, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1",
                  "-vf", f"scale='min({width},iw)':-2:flags=area,format=rgb24", str(dst)], timeout=120)
        if r.returncode == 0 and dst.exists() and dst.stat().st_size:
            out.append(dst)
    if not out:
        raise IntakeError("no frame could be taken from it")
    return out


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("doctor", "check"):
        print(__doc__)
        sys.exit(2)
    if args[0] == "doctor":
        d = doctor()
        print("Tools: " + ", ".join(f"{k} {'yes' if v is True else v if v else 'no'}" for k, v in d["tools"].items()))
        for k, ok in d["can"].items():
            print(f"  {'yes' if ok else 'no '}  {k}" + ("" if ok else f": {d['fix'][k]}"))
        return
    if len(args) < 2:
        sys.exit("check takes one or more inputs: URLs, files or folders.")
    tools = doctor()["tools"]
    for c in expand(args[1:]):
        need = c["needs"]
        ok = not need or any(tools.get(t.strip()) for t in need.split(" or "))
        print(f"{c['kind']:<13} {c['input']}\n              {c['how']}" + ("" if ok else f" (needs {need}, which this machine doesn't have)"))


if __name__ == "__main__":
    main()
