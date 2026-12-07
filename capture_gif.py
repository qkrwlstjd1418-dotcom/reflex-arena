"""Capture a short gameplay loop as docs/hero.gif (canvas only, no page chrome)."""
import pathlib, subprocess, time, shutil
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
DOCS = ROOT / "docs"
FRAMES = ROOT / "_gif_frames"
if FRAMES.exists():
    shutil.rmtree(FRAMES)
FRAMES.mkdir()

url = (ROOT / "index.html").as_uri()

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    page = b.new_page(viewport={"width": 960, "height": 640})
    page.goto(url)
    page.wait_for_timeout(700)
    page.click("canvas", position={"x": 480, "y": 320})
    page.wait_for_timeout(600)
    cv = page.locator("#game")
    n = 0
    t0 = time.time()
    while time.time() - t0 < 6.0:
        cv.screenshot(path=str(FRAMES / f"f{n:03d}.png"))
        n += 1
        page.wait_for_timeout(95)
    b.close()

print("frames", n)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "10",
       "-i", str(FRAMES / "f%03d.png"),
       "-vf", "scale=760:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=bayer:bayer_scale=3",
       "-loop", "0", str(DOCS / "hero.gif")]
subprocess.run(cmd, check=True)
print("gif bytes", (DOCS / "hero.gif").stat().st_size)
