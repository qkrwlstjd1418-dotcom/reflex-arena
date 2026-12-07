# Reflex Arena

![Hackathon](https://img.shields.io/badge/hackathon-Cloud9%20%C3%97%20JetBrains%20%C2%B7%20Category%203-2ee6ff)
![Single file](https://img.shields.io/badge/build-one%20index.html-111827)
![Dependencies](https://img.shields.io/badge/dependencies-0-22c55e)
![Audio assets](https://img.shields.io/badge/audio%20assets-0-8b5cf6)
![License](https://img.shields.io/badge/license-MIT-blue)

**A 30-second, zero-install reaction game for a physical Cloud9 booth.** One HTML file. Keyboard and touch. Every sound synthesised at runtime. A score worth screenshotting.

[![Play Reflex Arena](docs/hero.gif)](https://reflex-arena.pages.dev/)

**[▶ Play it live](https://reflex-arena.pages.dev/)** — no install, no login, no download.

Demo video: [`docs/demo.mp4`](docs/demo.mp4) — 43 s, captioned screen capture of the live build ([same file here](https://reflex-arena.pages.dev/docs/demo.mp4)).

| Files | Dependencies | Round | Inputs | Audio files |
|---|---|---|---|---|
| **1** `index.html` | **0** | **30 s** | **Keyboard + touch** | **0** |

## Screenshots

| Desktop 960×640 | Phone 375×812 (portrait) |
|---|---|
| ![Desktop menu](docs/desktop.png) | ![Mobile menu](docs/mobile.png) |
| ![Desktop play](docs/desktop_play.png) | ![Mobile play](docs/mobile_play.png) |

## How to play

- A blue hex appears on the 3×3 grid. Hit it — **100 points**.
- Gold hex — **300 points**, appears less often.
- Red ✕ — a trap. Hitting it costs **50 points** and resets your combo.
- Every five consecutive hits raises the multiplier, up to **5×**.
- Miss a hex and your combo resets. The round is **30 seconds**; your best score stays in the browser.

| Input | Action |
|---|---|
| Tap / click a tile | Hit that tile |
| Keys 1–9 (or numpad) | Hit the matching tile, reading order |
| Space / Enter / tap | Start a round, or restart after it ends |

## What makes it a booth game

- **Zero explanation.** The start screen is one sentence; a visitor who has never seen it can play immediately.
- **Zero install.** No download, no login, no permissions — a QR code to the page is the whole onboarding.
- **Two input models.** Keyboard for the booth laptop, touch for a phone held in one hand.
- **A score worth screenshotting.** The combo multiplier turns a reflex test into a risk decision: take the safe blue hex, or chase gold through the trap that ends your streak.
- **Fits the screen it is on.** Landscape gets a wide arena; a phone held upright gets a full-width grid instead of a letterboxed strip.

## Technical notes

- Canvas 2D, single file, no build step, no network calls. Runs from a USB stick or a QR code.
- Layout adapts to the viewport: the internal resolution follows the window aspect, so a 375×812 phone fills the screen and a 960×640 laptop gets a wide arena.
- All audio is synthesised with the Web Audio API — zero audio bytes. The combo pitch rises with the streak, so the player hears their own momentum.
- `AudioContext` is created and resumed on the first user gesture (browser policy), so the menu is silent and the game is alive the instant you tap.
- Delta-time simulation clamped to 50 ms per frame, so a stuttering machine slows the game down rather than teleporting targets.
- Round ends cleanly if the window loses focus — a visitor who looks away gets a score instead of a dead round.
- Difficulty is two knobs: spawn interval 620 ms → 240 ms, target lifetime 1250 ms → 650 ms, both driven by `t = elapsed / 30`.

## Verified, not assumed

`verify_play.py` drives the game headlessly (Playwright/Chromium) at 960×640 and 375×812, detects live hexes by sampling canvas pixels, clicks them, and plays a full 30-second round on each layout.

Latest run (`verify_play_result.json`):

- Desktop 960×640 — 66 hits, 0 console errors, 0 failed requests, final score **23,300**, new personal best persisted.
- Phone 375×812 — 47 hits, 0 console errors, 0 failed requests, final score **6,700**, best score persisted.

Reproduce: `pip install playwright && playwright install chromium && python verify_play.py` (screenshots land in `docs/`).

## Tuning

Two values control the whole difficulty curve, both in the DIFFICULTY CURVE block:

```js
function spawnInterval() { return 0.62 - 0.38 * t01(); }  // 620ms → 240ms
function targetLife()    { return 1.25 - 0.60 * t01(); }  // 1250ms → 650ms
```

Change the constants to make the round easier or harder. Nothing else needs to move.

## File map

```
index.html                    the entire game (single file, no assets)
docs/hero.gif                 6-second gameplay loop
docs/desktop*.png             desktop screenshots (menu / play / score)
docs/mobile*.png              portrait phone screenshots
verify_play.py                headless play test + screenshot capture
verify_play_result.json       last verification output
capture_gif.py                regenerates docs/hero.gif
BLOG_SUBMISSION.md            bonus-track blog post ($1,000 bonus)
DEVPOST_SUBMISSION.md         Devpost submission copy (title, tags, built-with)
pitch_and_readme_layout.md    45-second booth pitch script (Korean)
```

## License

MIT — use it, fork it, run it at your own booth. See [LICENSE](LICENSE).
