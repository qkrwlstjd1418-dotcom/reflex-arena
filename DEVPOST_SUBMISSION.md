# Devpost Submission — Reflex Arena

## Project name
Reflex Arena

## Elevator pitch (tagline, ≤200 chars)
A 30-second, zero-install reaction game built for a physical Cloud9 booth: 3×3 hex grid, combo multipliers up to 5×, synthesised audio, keyboard and touch, one single HTML file.

## Category
Cloud9 x JetBrains Hackathon — Category 3: Booth Mini-Game

## Inspiration
Category 3 asks for something a stranger can play at a booth. That is a much harder brief than it sounds. A booth visitor is standing up, holding a phone or poking at a laptop with one hand, in a noisy room, already thinking about the next thing. If the game needs a tutorial, a download, or a mouse, you have already lost them.

So we built the game around four hard constraints: zero install, zero explanation, two input models (keyboard and touch), and a score worth screenshotting. Everything else in the design follows from those four.

## What it does
Reflex Arena is a thirty-second reaction game on a 3×3 grid of hexagonal targets.

- Blue hex — 100 points, the bread and butter.
- Gold hex — 300 points, rarer, worth chasing.
- Red X — a trap. Hitting it costs 50 points and breaks your combo.
- Every five consecutive hits raises your multiplier, up to 5×.
- Miss a target and your combo resets.
- Thirty seconds. Your best score is saved locally.

The one rule doing all the work is the combo multiplier. It turns a reflex test into a risk decision: take the safe blue hex, or gamble on the gold one and risk the trap that ends your streak. Thirty seconds is long enough to build a combo and short enough that losing it hurts.

The difficulty curve is a single normalised value, t = elapsed / 30. Spawn interval falls from 620ms to 240ms; target lifetime falls from 1250ms to 650ms. Two knobs, tuned by feel in one afternoon.

## How we built it
The entire game is one index.html: no dependencies, no build step, no network requests. Roughly 600 lines, in four layers that never reach into each other:

- Input — pointerdown, keydown, blur.
- State — one G object holding score, combo, the nine cells, particles.
- Simulation — update(dt, now) handling spawn, expiry, and particles.
- Render — pure draw functions that never mutate state.

Key decisions:

- One state object. Debugging is console.log(G) and you see everything at once.
- Delta-time simulation, clamped to 50ms per frame, so a stuttering machine slows the game down instead of teleporting targets.
- Pure render functions, so the render layer can be called at any time in any order while you iterate on visuals.
- Grid as geometry, not DOM. Nine computed rectangles and nine bounds checks. This is why the same code runs on a laptop canvas and a scaled phone screen: coordinates are converted once, at the edge.
- Zero audio files. Every sound is synthesised at runtime with the Web Audio API. The combo pitch rises with the streak, so the player hears their own momentum.

## Challenges we ran into
- AudioContext starts suspended until a user gesture. Fixed by creating and resuming the context on the first pointerdown and keydown, so the menu is silent and the game is alive the instant you tap.
- A held key machine-gunned the grid. Checking e.repeat on keydown prevented a trivial scoring exploit.
- Fast double-tap triggered browser zoom on phones. user-scalable=no plus touch-action: none fixed it.
- Switching tabs mid-round left the timer running. The blur handler now ends the round cleanly and shows the score.
- Game feel. The first hit feedback was a flat particle burst — technically correct, felt dead. Screen shake scaled by target type, a colour flash, and a floating score popup fixed it. That came from playing the build, not from prompting.

## Accomplishments we are proud of
- One file, zero dependencies, zero network requests. Runs from a USB stick or a QR code.
- A 30-second loop that produces a screenshot-ready score and a persistent personal best.
- Two input models from a single hit-detection path.
- Synthesised audio with zero bytes of assets.
- A difficulty curve controlled by two parameters, tunable by feel in an afternoon.

## What we learned
AI compresses implementation time and expands the space of things you can try. It does not replace the loop of playing your own build and deciding it is not good enough yet. Every prompt that started with "make a fun game" produced something generic; every prompt that stated the exact rule set and constraint produced something usable. Specificity is the input the model needs to be useful.

## What's next
A persistent local leaderboard for the booth, a "sudden death" mode where the grid shrinks over time, and a physical scoreboard above the booth that updates over the local network. None of those change the core loop — they extend the social layer around it, which is what a booth actually is.

## Built with
javascript, html5, canvas, web-audio-api, css

## Try it out
Open index.html in a browser. No install, no build, no server required.

---

## Devpost form fields (short versions)

Tagline: A 30-second, zero-install reaction game for a physical Cloud9 booth — one HTML file, keyboard and touch, synthesised audio.

Tags: javascript html5 canvas web-audio-api game mini-game booth cloud9

GitHub / demo link: https://github.com/qkrwlstjd1418-dotcom/reflex-arena · https://reflex-arena.pages.dev/ · video https://youtu.be/NUanXB1EnO0

Video demo script (30–45s):
1. Show the start screen. Say: "One file, no install. Tap to start."
2. Play ten seconds on the keyboard. Point out the combo counter climbing.
3. Hit a red trap deliberately. Point out the combo break and the screen flash.
4. Switch to a phone, play with the thumb. Point out it is the same file.
5. End on the score screen with "New personal best."
