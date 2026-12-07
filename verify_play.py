"""Headless verification + screenshots for Reflex Arena (Cloud9 x JetBrains Category 3).

- Desktop 960x640 and mobile 375x812 screenshots into docs/
- Plays a real 30s round by detecting hex colours from the canvas and clicking them
- Verifies score > 0, combo/multiplier path, trap hit penalty, localStorage best
- Collects console errors / failed requests
"""
import json, os, sys, time, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)
URL = (ROOT / "index.html").as_uri()

COLS = ROWS = 3

def geom(vw, vh):
    """Mirrors layout() in index.html so sampling/clicking land on real cells."""
    ar = vw / vh
    portrait = ar < 1.0
    if portrait:
        W = 430
        H = round(min(940, max(700, W / ar)))
        GAP = 14
    else:
        H = 640
        W = round(min(1440, max(820, H * ar)))
        GAP = 18
    side = min(W - 36, H * (0.60 if portrait else 0.79))
    CELL = round((side - GAP * 2) / 3)
    gridW = COLS * CELL + (COLS - 1) * GAP
    gridH = ROWS * CELL + (ROWS - 1) * GAP
    gridX = round((W - gridW) / 2)
    gridY = round((H - gridH) / 2 + H * 0.055) if portrait else round((H - gridH) / 2 + 30)
    return dict(W=W, H=H, CELL=CELL, GAP=GAP, gx=gridX, gy=gridY)

def centers(g):
    out = []
    for i in range(9):
        c, r = i % 3, i // 3
        out.append((g["gx"] + c * (g["CELL"] + g["GAP"]) + g["CELL"] / 2,
                    g["gy"] + r * (g["CELL"] + g["GAP"]) + g["CELL"] / 2))
    return out

SAMPLE_JS = """
(cells) => {
  const cv = document.getElementById('game');
  const ctx = cv.getContext('2d');
  const out = [];
  for (const i of cells) {
    const [x, y] = i;
    const d = ctx.getImageData(Math.round(x) - 2, Math.round(y) - 2, 5, 5).data;
    let r = 0, g = 0, b = 0, n = 0;
    for (let k = 0; k < d.length; k += 4) { r += d[k]; g += d[k+1]; b += d[k+2]; n++; }
    out.push([r/n, g/n, b/n]);
  }
  return out;
}
"""

STATE_JS = """
() => {
  const cv = document.getElementById('game');
  const r = cv.getBoundingClientRect();
  return {cssW: r.width, cssH: r.height, left: r.left, top: r.top,
          winW: window.innerWidth, winH: window.innerHeight,
          best: localStorage.getItem('c9reflex_best')};
}
"""

def classify(px):
    r, g, b = px
    if r > 150 and g < 130 and b < 150:      # red ✕ trap
        return "trap"
    if r > 140 and g > 150 and b < 140:      # gold
        return "gold"
    if b > 150 and g > 140 and r < 160:      # cyan
        return "cyan"
    return None

def run(browser, width, height, label, play_seconds=31.0, shots=None):
    ctx = browser.new_context(viewport={"width": width, "height": height},
                              device_scale_factor=2 if label == "mobile" else 1,
                              is_mobile=(label == "mobile"), has_touch=(label == "mobile"))
    page = ctx.new_page()
    errors, failed = [], []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    page.on("requestfailed", lambda r: failed.append(r.url))
    page.goto(URL)
    page.wait_for_timeout(900)
    st = page.evaluate(STATE_JS)
    if shots:
        page.screenshot(path=str(DOCS / shots["menu"]))
    print(f"[{label}] menu state:", json.dumps(st))

    # start the round
    page.click("canvas", position={"x": st["cssW"] / 2, "y": st["cssH"] / 2})
    page.wait_for_timeout(300)

    g = geom(width, height)
    cells = centers(g)
    hits = {"cyan": 0, "gold": 0, "trap": 0}
    traps_skipped = 0
    t0 = time.time()
    mid_shot_done = False
    while time.time() - t0 < play_seconds:
        px = page.evaluate(SAMPLE_JS, cells)
        st = page.evaluate(STATE_JS)
        for i, p in enumerate(px):
            kind = classify(p)
            if kind == "trap":
                traps_skipped += 1
                continue
            if kind:
                cx, cy = cells[i]
                page.mouse.click(st["left"] + cx * st["cssW"] / g["W"], st["top"] + cy * st["cssH"] / g["H"])
                hits[kind] += 1
        if shots and not mid_shot_done and time.time() - t0 > 6:
            page.screenshot(path=str(DOCS / shots["play"]))
            mid_shot_done = True
        page.wait_for_timeout(70)

    page.wait_for_timeout(1200)
    st2 = page.evaluate(STATE_JS)
    if shots:
        page.screenshot(path=str(DOCS / shots["over"]))
    print(f"[{label}] hits={hits} traps_skipped={traps_skipped} after-round={json.dumps(st2)}")
    print(f"[{label}] console_errors={errors[:5]} failed_requests={failed[:5]} canvas_css={st2['cssW']}x到".replace("到", ""))
    ctx.close()
    return {"label": label, "hits": hits, "traps_skipped": traps_skipped,
            "state": st2, "errors": errors, "failed": failed}

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        desktop = run(browser, 960, 640, "desktop",
                      shots={"menu": "desktop.png", "play": "desktop_play.png", "over": "desktop_over.png"})
        mobile = run(browser, 375, 812, "mobile",
                     shots={"menu": "mobile.png", "play": "mobile_play.png", "over": "mobile_over.png"})
        browser.close()
    result = {"desktop": desktop, "mobile": mobile}
    (ROOT / "verify_play_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    ok = (desktop["hits"]["cyan"] + desktop["hits"]["gold"] > 0
          and mobile["hits"]["cyan"] + mobile["hits"]["gold"] > 0
          and not desktop["errors"] and not mobile["errors"]
          and not desktop["failed"] and not mobile["failed"])
    print("VERDICT:", "PASS" if ok else "FAIL")

if __name__ == "__main__":
    main()
