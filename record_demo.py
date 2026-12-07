"""Record a ~45s silent demo video of the live build for the Devpost submission."""
import pathlib, shutil, subprocess, time
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
REC = ROOT / "_rec"
if REC.exists():
    shutil.rmtree(REC)
REC.mkdir()
URL = "https://reflex-arena.pages.dev/"

CAPTION_JS = """(text) => {
  let el = document.getElementById('__cap');
  if (!el) {
    el = document.createElement('div');
    el.id = '__cap';
    el.style.cssText = 'position:fixed;left:50%;bottom:14px;transform:translateX(-50%);' +
      'background:rgba(6,12,24,.86);border:1px solid rgba(46,230,255,.45);color:#eaf6ff;' +
      'font:500 17px/1.35 -apple-system,Segoe UI,Roboto,sans-serif;padding:9px 18px;border-radius:12px;' +
      'white-space:nowrap;pointer-events:none;z-index:99999;letter-spacing:.2px';
    document.body.appendChild(el);
  }
  el.textContent = text;
}"""

SAMPLE = """(cells)=>{const c=document.getElementById('game').getContext('2d');const o=[];
for(const [x,y] of cells){const d=c.getImageData(Math.round(x)-2,Math.round(y)-2,5,5).data;let r=0,g=0,b=0,n=0;
for(let k=0;k<d.length;k+=4){r+=d[k];g+=d[k+1];b+=d[k+2];n++}o.push([r/n,g/n,b/n])}return o}"""

def geom(vw, vh):
    ar = vw / vh
    portrait = ar < 1.0
    if portrait:
        W = 430; H = round(min(940, max(700, W / ar))); GAP = 14
    else:
        H = 640; W = round(min(1440, max(820, H * ar))); GAP = 18
    side = min(W - 36, H * (0.60 if portrait else 0.74))
    CELL = round((side - GAP * 2) / 3)
    gw = 3 * CELL + 2 * GAP
    gx = round((W - gw) / 2)
    gy = round((H - gw) / 2 + H * 0.055) if portrait else round((H - gw) / 2 + 30)
    return dict(W=W, H=H, C=CELL, G=GAP, gx=gx, gy=gy)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": 1280, "height": 720},
                        record_video_dir=str(REC), record_video_size={"width": 1280, "height": 720})
    page = ctx.new_page()
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1200)
    page.evaluate(CAPTION_JS, "Reflex Arena — one HTML file. No install, no build, no network.")
    page.wait_for_timeout(4200)

    st = page.evaluate("()=>{const r=document.getElementById('game').getBoundingClientRect();return {w:r.width,h:r.height,l:r.left,t:r.top}}")
    page.evaluate(CAPTION_JS, "Tap or press Space. 30 seconds. Blue = 100, gold = 300, red X breaks your combo.")
    page.mouse.click(st["l"] + st["w"] / 2, st["t"] + st["h"] / 2)
    page.wait_for_timeout(2600)

    page.evaluate(CAPTION_JS, "Every five clean hits raises the multiplier, up to 5x.")
    g = geom(1280, 720)
    cells = [(g["gx"] + (i % 3) * (g["C"] + g["G"]) + g["C"] / 2,
              g["gy"] + (i // 3) * (g["C"] + g["G"]) + g["C"] / 2) for i in range(9)]
    t0 = time.time()
    while time.time() - t0 < 24:
        for (x, y), px in zip(cells, page.evaluate(SAMPLE, cells)):
            r, gg, bb = px
            if r > 150 and gg < 130:
                continue
            if (bb > 150 and gg > 140 and r < 160) or (r > 140 and gg > 150 and bb < 140):
                page.mouse.click(st["l"] + x * st["w"] / g["W"], st["t"] + y * st["h"] / g["H"])
        page.wait_for_timeout(75)

    page.evaluate(CAPTION_JS, "Same file on a phone: the grid fills the screen, thumb-sized tiles.")
    page.wait_for_timeout(6000)
    page.evaluate(CAPTION_JS, "Best score stays in the browser. reflex-arena.pages.dev")
    page.wait_for_timeout(3800)
    page.close()
    ctx.close()
    b.close()

webm = sorted(REC.glob("*.webm"))[0]
out = ROOT / "docs" / "demo.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(webm),
                "-c:v", "libx264", "-crf", "23", "-preset", "veryfast",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
print("mp4", out, out.stat().st_size)
subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1", str(out)])
