#!/usr/bin/env python3
"""Tests for intake.py and taste_index.py extract: every kind of input, and every way an input can be broken.
Standard library only. Tests that need ffmpeg, pdftoppm or Node with Playwright are skipped without them;
fixtures are made here (ffmpeg draws the test videos and images).

    python3 tests/test_intake.py
"""
import contextlib, io, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "skills" / "taste-index" / "scripts"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tests"))
import dials  # noqa: E402
import intake  # noqa: E402
import taste_index  # noqa: E402
from test_taste_index import png_bytes  # noqa: E402

FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")
PDF = shutil.which("pdftoppm")
NODE = shutil.which("node")
PLAYWRIGHT = bool(NODE) and subprocess.run([NODE, "-e", "require('playwright')"], capture_output=True).returncode == 0

PINK, PAPER, INK = (243, 134, 161), (247, 245, 240), (43, 38, 34)


def page_rows(w=96, top=PINK, bottom=PAPER):
    rows = [[top] * w for _ in range(200)] + [[bottom] * w for _ in range(240)]
    rows[300][10:40] = [INK] * 30
    return rows


def quiet():
    return contextlib.redirect_stdout(io.StringIO())


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, timeout=120)


class Classify(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d)

    def kind(self, name, data):
        p = self.d / name
        p.write_bytes(data) if isinstance(data, bytes) else p.write_text(data)
        return intake.classify(p)["kind"]

    def test_every_kind_by_its_first_bytes_or_name(self):
        self.assertEqual(intake.classify("https://example.com/about")["kind"], "url")
        self.assertEqual(intake.classify("file:///tmp/page.html")["kind"], "url")
        self.assertEqual(intake.classify("https://www.figma.com/design/abc/x")["kind"], "figma")
        self.assertEqual(intake.classify(self.d / "nope.png")["kind"], "missing")
        self.assertEqual(intake.classify(self.d)["kind"], "folder")
        self.assertEqual(self.kind("a.png", png_bytes(page_rows())), "png")
        self.assertEqual(self.kind("photo", b"\xff\xd8\xff\xe0" + b"\0" * 40), "image")  # a JPEG with no extension
        self.assertEqual(self.kind("x.webp", b"RIFF\0\0\0\0WEBPVP8 " + b"\0" * 20), "image")
        self.assertEqual(self.kind("x.heic", b"\0\0\0\x18ftypheic" + b"\0" * 20), "image")
        self.assertEqual(self.kind("x.gif", b"GIF89a" + b"\0" * 20), "gif")
        self.assertEqual(self.kind("x.pdf", b"%PDF-1.7\n"), "pdf")
        self.assertEqual(self.kind("clip.mp4", b"\0\0\0\x20ftypisom" + b"\0" * 20), "video")
        self.assertEqual(self.kind("clip.webm", b"\x1a\x45\xdf\xa3" + b"\0" * 20), "video")
        self.assertEqual(self.kind("page.json", json.dumps({"method": "computed", "values": {}, "surfaces": {}})), "page-capture")
        self.assertEqual(self.kind("quoted.json", json.dumps(json.dumps({"method": "computed", "values": {}}))), "page-capture")
        self.assertEqual(self.kind("scan.json", json.dumps({"summary": {}, "color": {}})), "scan")
        self.assertEqual(self.kind("site.tokens.json", json.dumps({"color": {"brand": {"$value": "#123456"}}})), "code")
        self.assertEqual(self.kind("bad.json", "{not json"), "unknown")
        self.assertEqual(self.kind("style.css", "body { color: #222 }"), "code")
        self.assertEqual(self.kind("empty.png", b""), "unknown")
        self.assertEqual(self.kind("notes.txt", "hello"), "unknown")

    def test_a_folder_opens_into_what_it_holds(self):
        (self.d / "shots").mkdir()
        (self.d / "shots" / "home.png").write_bytes(png_bytes(page_rows()))
        (self.d / "shots" / ".DS_Store").write_bytes(b"\0")
        (self.d / "css").mkdir()
        (self.d / "css" / "site.css").write_text("a { color: #2338ff }")
        (self.d / "node_modules").mkdir()
        (self.d / "node_modules" / "skip.png").write_bytes(png_bytes(page_rows()))
        kinds = sorted(c["kind"] for c in intake.expand([self.d]))
        self.assertEqual(kinds, ["code", "png"])  # node_modules and dotfiles left out; the code is one item
        (self.d / "empty").mkdir()
        self.assertEqual(intake.expand([self.d / "empty"])[0]["kind"], "unknown")

    def test_doctor_names_a_fix_for_each_thing_it_cannot_do(self):
        d = intake.doctor()
        self.assertTrue(d["can"]["PNG screenshots"])
        self.assertTrue(d["can"]["page capture (read_page.js output)"])
        for k, ok in d["can"].items():
            if not ok:
                self.assertIn(k, d["fix"])


class Motion(unittest.TestCase):
    def frames(self, pattern):
        """pattern: one letter per frame; the same letter is the same picture, '~' is the last picture moved a little."""
        out, last = [], bytes(intake.W * intake.H)
        for ch in pattern:
            if ch == "~":
                last = bytes((b + 6) % 256 for b in last)
            else:
                last = bytes([(ord(ch) - 96) * 50 % 256]) * (intake.W * intake.H)
            out.append(last)
        return out

    def test_a_still_video_is_calm(self):
        m = intake.motion_from_frames(self.frames("a" * 100))
        self.assertEqual((m["cuts"], m["movingShare"]), (0, 0.0))
        self.assertEqual(m["longestHold"], 19.8)
        self.assertLess(m["energy"], 15)

    def test_cuts_and_movement_read_as_energy(self):
        fast = intake.motion_from_frames(self.frames("a~~~~b~~~~c~~~~d~~~~e~~~~" * 4))
        self.assertGreater(fast["cutsPerMinute"], 40)
        self.assertGreater(fast["movingShare"], 0.6)
        self.assertGreater(fast["energy"], 80)
        slow = intake.motion_from_frames(self.frames("a" * 60 + "b" * 60))
        self.assertEqual(slow["cuts"], 1)
        self.assertEqual(slow["cutTimes"], [12.0])
        self.assertLess(slow["energy"], fast["energy"])

    def test_empty_and_single_frames_do_not_break(self):
        self.assertEqual(intake.motion_from_frames([])["cuts"], 0)
        self.assertEqual(intake.motion_from_frames(self.frames("a"))["movingShare"], 0.0)

    def test_one_frame_per_scene(self):
        t = intake.scene_times({"cutTimes": [4.0, 10.0], "seconds": 20}, 20)
        self.assertTrue(any(1.5 <= x <= 2.5 for x in t) and any(6.5 <= x <= 7.5 for x in t) and any(14.5 <= x <= 15.5 for x in t))
        self.assertLessEqual(len(intake.scene_times({"cutTimes": [i * 0.5 for i in range(1, 200)]}, 100)), intake.MAX_FRAMES)
        self.assertEqual(intake.scene_times({}, 0), [0.0])

    def test_video_energy_reaches_the_dial_only_when_ui_timing_is_missing(self):
        scan = {"method": "estimated", "kind": "video", "videoMotion": {"energy": 77, "cutsPerMinute": 30, "movingShare": 0.7}}
        e = dials.fit(scan)["dials"]["energy"]
        self.assertEqual((e["value"], e["confidence"]), (77, "low"))
        self.assertIn("video", e["basis"])
        page = {"motion": {"durationMultiplier": 1.0, "median": 275, "count": 4}, "videoMotion": {"energy": 95}}
        self.assertNotEqual(dials.fit(page)["dials"]["energy"]["value"], 95)  # measured interface timing wins


class BrokenFiles(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_damaged_pngs_say_what_is_wrong(self):
        good = png_bytes(page_rows())
        cases = {"cut.png": good[: len(good) // 2], "head.png": good[:40], "notpng.png": b"hello there",
                 "garbled.png": good[:60] + bytes(200) + good[260:]}
        for name, data in cases.items():
            (self.d / name).write_bytes(data)
            with self.assertRaises(ValueError, msg=name) as e:
                taste_index.read_png(self.d / name)
            self.assertTrue(str(e.exception).endswith(".") or "again" in str(e.exception), name)

    def test_screenshot_command_exits_with_words_not_a_traceback(self):
        (self.d / "bad.png").write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(30))
        with self.assertRaises(SystemExit) as e, quiet():
            taste_index.cmd_screenshot(str(self.d / "bad.png"), "bad", [], str(self.d), "inspiration")
        self.assertIsInstance(e.exception.code, str)

    def test_bad_estimates_are_refused(self):
        (self.d / "a.png").write_bytes(png_bytes(page_rows()))
        for est in ("radius=big", "accent=blue", "depth=lots", "colour=#fff"):
            with self.assertRaises(SystemExit, msg=est), quiet():
                taste_index.cmd_extract([str(self.d / "a.png")], "est-test", "inspiration", [est], str(self.d))


class Extract(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.d)

    def run_extract(self, inputs, iid="look", estimates=(), capture=False):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            out = taste_index.cmd_extract([str(x) for x in inputs], iid, "inspiration", list(estimates), str(self.d), capture)
        return json.loads(Path(out).read_text()), buf.getvalue()

    def test_nothing_readable_stops_with_a_reason_for_each_input(self):
        (self.d / "notes.txt").write_text("hi")
        buf = io.StringIO()
        with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(buf):
            taste_index.cmd_extract([str(self.d / "notes.txt"), str(self.d / "gone.png"), "https://example.com"], "x-look",
                                    "inspiration", [], str(self.d))
        self.assertIn("Nothing could be measured", e.exception.code)
        log = buf.getvalue()
        self.assertIn("not a kind the Taste Index reads", log)
        self.assertIn("no such file or folder", log)
        self.assertIn("read_page.js", log)  # a URL without --capture says how to read it

    def test_a_bad_input_does_not_stop_the_good_ones(self):
        (self.d / "home.png").write_bytes(png_bytes(page_rows()))
        (self.d / "about.png").write_bytes(png_bytes(page_rows(top=(30, 60, 200))))
        (self.d / "empty.png").write_bytes(b"")
        scan, log = self.run_extract([self.d / "home.png", self.d / "about.png", self.d / "empty.png", self.d / "gone.mov"],
                                     estimates=["radius=8", "depth=borders"])
        self.assertEqual([x["status"] for x in scan["intake"]], ["used", "used", "skipped", "failed"])
        self.assertEqual(scan["pages"], 2)
        self.assertEqual(scan["estimated"], {"radius": "8", "depth": "borders"})
        ix = taste_index.load_index(str(self.d), "look")
        self.assertIn("#f386a1", [c["hex"] for c in ix["colors"]] + [taste_index.css_scan.hex_norm("#f386a1")])
        self.assertIn("roundness", ix["dials"])
        self.assertEqual(next(c for c in ix["components"] if c["name"] == "edges")["status"], "estimated")

    def test_pixels_alone_never_claim_there_are_no_shadows(self):
        (self.d / "home.png").write_bytes(png_bytes(page_rows()))
        scan, log = self.run_extract([self.d / "home.png"])
        self.assertNotIn("depth", dials.fit(scan)["dials"])
        ix = taste_index.load_index(str(self.d), "look")
        self.assertNotIn("edges", [c["name"] for c in ix["components"]])
        self.assertIn("--estimate", log)  # it asks for the agent's estimates

    def test_principles_written_by_hand_survive_a_new_draft_and_pass_the_check(self):
        (self.d / "home.png").write_bytes(png_bytes(page_rows()))
        self.run_extract([self.d / "home.png"])
        with quiet():
            for i in range(5):
                taste_index.cmd_set("look", "add-principle", [f"Rule {i}", f"what is seen {i}", f"why {i}"], str(self.d))
            taste_index.cmd_set("look", "never", ["Gradients"], str(self.d))
        self.run_extract([self.d / "home.png"])  # draft again
        ix = taste_index.load_index(str(self.d), "look")
        added = [p for p in ix["principles"] if p.get("added")]
        self.assertEqual(len(added), 5)
        self.assertEqual(added[0]["status"], "inferred")
        errs, _ = taste_index.check(ix)
        self.assertEqual([e for e in errs if "principle" in e], [])
        with self.assertRaises(SystemExit), quiet():
            taste_index.cmd_set("look", "add-principle", ["only a name"], str(self.d))

    def test_a_page_capture_wins_over_pictures_and_code(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from test_taste_index import capture
        (self.d / "page.json").write_text(json.dumps(capture()))
        (self.d / "home.png").write_bytes(png_bytes(page_rows()))
        (self.d / "site.css").write_text("a { color: #2338ff }")
        scan, log = self.run_extract([self.d / "page.json", self.d / "home.png", self.d / "site.css"], estimates=["radius=4"])
        self.assertEqual(scan["kind"], "url")
        notes = " ".join(scan["intakeNotes"])
        self.assertIn("declared values were not merged", notes)
        self.assertIn("pictures are kept to look at", notes)
        self.assertIn("--estimate is only used for pictures", notes)

    def test_an_incomplete_capture_and_empty_code_stop_with_words(self):
        (self.d / "page.json").write_text(json.dumps({"method": "computed", "values": {"colors": "oops"}, "surfaces": {}}))
        with self.assertRaises(SystemExit) as e, quiet():
            taste_index.cmd_extract([str(self.d / "page.json")], "x-look", "inspiration", [], str(self.d))
        self.assertIn("read_page.js", str(e.exception.code))
        (self.d / "src").mkdir()
        (self.d / "src" / "app.js").write_text("console.log(1)")
        with quiet():
            try:
                taste_index.cmd_extract([str(self.d / "src")], "y-look", "inspiration", [], str(self.d))
            except SystemExit as e2:
                self.assertIsInstance(e2.code, str)

    @unittest.skipUnless(FFMPEG, "ffmpeg not installed")
    def test_other_image_formats_and_16_bit_png(self):
        (self.d / "home.png").write_bytes(png_bytes(page_rows()))
        ff("-i", str(self.d / "home.png"), "-q:v", "2", str(self.d / "home.jpg"))
        ff("-i", str(self.d / "home.png"), str(self.d / "home.webp"))
        ff("-i", str(self.d / "home.png"), "-pix_fmt", "rgb48be", str(self.d / "deep.png"))
        (self.d / "broken.jpg").write_bytes((self.d / "home.jpg").read_bytes()[:200])
        scan, log = self.run_extract([self.d / "home.jpg", self.d / "home.webp", self.d / "deep.png", self.d / "broken.jpg"])
        self.assertEqual([x["status"] for x in scan["intake"]], ["used", "used", "used", "failed"])
        self.assertIn("damaged", scan["intake"][3]["detail"])
        page = taste_index.css_scan.hex_norm(scan["surfaces"]["pageBg"])
        self.assertTrue(abs(int(page[1:3], 16) - PAPER[0]) <= 8, page)  # JPEG shifts colours a little, never far

    @unittest.skipUnless(FFMPEG, "ffmpeg not installed")
    def test_a_wide_image_is_scaled_down_first(self):
        ff("-f", "lavfi", "-i", "color=c=0xf7f5f0:s=3200x800", "-frames:v", "1", str(self.d / "wide.png"))
        p, scale = intake.to_png(self.d / "wide.png", self.d / "small.png")
        self.assertEqual(intake.png_size(p), (intake.MAX_WIDTH, 400))
        self.assertAlmostEqual(scale, 0.5)

    @unittest.skipUnless(FFMPEG, "ffmpeg not installed")
    def test_video_scenes_and_motion(self):
        ff("-f", "lavfi", "-i", "color=c=0xf386a1:s=320x180:d=3", "-f", "lavfi", "-i", "testsrc=s=320x180:d=3",
           "-f", "lavfi", "-i", "color=c=0xf7f5f0:s=320x180:d=3", "-filter_complex", "[0][1][2]concat=n=3:v=1[v]",
           "-map", "[v]", "-pix_fmt", "yuv420p", str(self.d / "clip.mp4"))
        scan, log = self.run_extract([self.d / "clip.mp4"])
        vm = scan["videoMotion"]
        self.assertEqual((scan["kind"], vm["cuts"]), ("video", 2))
        self.assertEqual(vm["readSeconds"], 9.0)
        self.assertGreater(vm["movingShare"], 0.2)  # the test pattern moves for a third of the clip
        self.assertIn("energy", taste_index.load_index(str(self.d), "look")["dials"])
        frames = sorted((self.d / "taste-indexes" / "_scans" / "look.intake").rglob("frame-*.png"))
        self.assertEqual(len(frames), 3)  # one per scene
        rules = " ".join(r["rule"] for r in taste_index.load_index(str(self.d), "look")["motion"]["rules"])
        self.assertIn("cuts a minute", rules)

    @unittest.skipUnless(FFMPEG, "ffmpeg not installed")
    def test_gifs_still_and_animated_and_a_file_that_is_not_a_video(self):
        ff("-f", "lavfi", "-i", "testsrc=s=160x90:d=2:r=10", str(self.d / "anim.gif"))
        ff("-f", "lavfi", "-i", "color=c=0xf386a1:s=160x90", "-frames:v", "1", str(self.d / "still.gif"))
        (self.d / "fake.mp4").write_bytes(b"\0\0\0\x20ftypisom" + bytes(500))
        scan, log = self.run_extract([self.d / "anim.gif", self.d / "still.gif", self.d / "fake.mp4"])
        st = {Path(x["input"]).name: x for x in scan["intake"]}
        self.assertIn("frame(s)", st["anim.gif"]["detail"])
        self.assertIn("still GIF", st["still.gif"]["detail"])
        self.assertEqual(st["fake.mp4"]["status"], "failed")

    @unittest.skipUnless(PDF and NODE and PLAYWRIGHT, "pdftoppm or Playwright not installed")
    def test_pdf_pages(self):
        pdf = self.d / "doc.pdf"
        subprocess.run([NODE, "-e", "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
                        "await p.setContent('<body style=\"background:#f7f5f0\"><h1 style=\"color:#2338ff\">Hi</h1></body>');"
                        f"await p.pdf({{path:{json.dumps(str(pdf))}}});await b.close()}})()"], check=True, timeout=120)
        (self.d / "locked.pdf").write_bytes(b"%PDF-1.7\n garbage")
        scan, log = self.run_extract([pdf, self.d / "locked.pdf"])
        self.assertEqual([x["status"] for x in scan["intake"]], ["used", "failed"])
        self.assertIn("page(s)", scan["intake"][0]["detail"])

    @unittest.skipUnless(NODE and PLAYWRIGHT, "Node with Playwright not installed")
    def test_capture_a_page_in_a_headless_browser(self):
        page = self.d / "page.html"
        page.write_text("<!doctype html><style>body{margin:0;background:#f7f5f0;color:#2b2622;font:17px/1.6 Georgia,serif}"
                        "h1{font-size:56px;font-weight:400;margin:80px 48px}p{max-width:600px;margin:0 48px 20px}"
                        ".btn{display:inline-block;margin:24px 48px;background:#2d5a3d;color:#f7f5f0;padding:12px 20px;border-radius:4px;"
                        "transition:opacity .2s ease}</style><h1>Quiet tools for careful work</h1>"
                        "<p>We make small tools that you open every day and never think about, and you can read how each one works.</p>"
                        "<a class=btn href=#>Read the notes</a>")
        scan, log = self.run_extract([page.as_uri(), "file:///no/such/page.html"], capture=True)
        self.assertEqual(scan["kind"], "url")
        self.assertEqual([x["status"] for x in scan["intake"]], ["used", "failed"])
        ix = taste_index.load_index(str(self.d), "look")
        self.assertIn("roundness", ix["dials"])
        self.assertTrue(list((self.d / "taste-indexes" / "_scans" / "look.intake" / "pages").glob("shot-1.png")))


if __name__ == "__main__":
    unittest.main()
