# Sharper and smoother storm maps (night of Dec 26 to 27, 2026)

Live since Dec 27 on Aybars's "Yes, computers and phones". Every step below is a small script that edits `maps/index.html`; each edit must match exactly once or it stops.
They were run in this order on the page of 07489aa: even, foot, still (+ still.js), reach, bands, phone, slim, fast, phone2, linecliff. They have done their work: change the page itself from now on.
`run.js` with `lib.js` and `memhook.js` times a page on an Apple chip, `boot.js` in the desktop app's browser pane.

A layer that changes the picture without changing `key()` or `soft()` in STILL must call `STILL.changed()`, or the kept picture hides it.

Test pages are on branch `claude/maps-bench` (safe to delete). Pictures and the test page: project files, sharper-terrain/overnight/.

| Round | Change | Kept | What it did |
|---|---|---|---|
| 1 | Timing on an Apple chip (GitHub macOS runner) and on the RTX 3090 (desktop app's browser pane) | yes | Phones are limited by dots drawn; the hidden sheet behind rock edges cost 4.5 of 16.7 ms |
| 2 | `still`: view held still is redrawn up to 96 times with the sun's disc, the sky and one bounce, and averaged | yes | True soft shade, clean trees and edges; works in sun and cloud |
| 2 | `even`: 5 cm steps in the half-meter heights smoothed within 2.6 cm | yes | No more terraces in low light |
| 2 | `foot`: snow edge at rock | yes | Saw teeth gone |
| 3 | `reach`: squares in 128 m tiles skipped off screen; 28 squares not 12, far ones in a lighter grade; old grade stays until the new one is built | yes | Real rock on about 15 squares, not 5. RTX 3090 at 1600 x 1000: 1.65 ms against 1.66 live |
| 3 | bigger drawn grain on holes in the scan | no | Barely visible |
| 4 | `bands`: expected snow drawn from the inches themselves | yes | Crisp edges with inches on them, colors hold in shade, trees tinted. Numbers unchanged |
| 5 | `phone`: the computer's look on phones once still; 16-bit ground pictures | yes | Nearly the desktop picture at Tower Three |
| 5 | `slim`: 20 bytes a corner instead of 36 | yes | Less memory, same picture |
| 6 | Shader code the phones never use taken out (LIVE, storm-maps 07489aa, reviewed) | yes | Apple Mac chip, 660 x 810: Tower Three 15.0 to 5.5 ms, Highlands 12.8 to 3.5, Alta/Snowbird 13.4 to 3.9. Same picture |
| 6 | `fast`: on phones a short shader text while moving, the full one when still | yes | Tower Three 3.6 ms with four squares |
| 7 | `phone2`: phones draw up to seven squares, far ones lighter | yes | 4.4 to 5 ms (live after the fix: 6.2). About 30 MB more graphics memory (240 against 210, same count), 3 to 4 MB more download |
| 8 | Two code reviews (Sonnet), 13 finds | yes | All fixed: flash at the start of a still picture, blowing snow kept the picture from sharpening, a hole after the graphics card resets, and smaller ones |
| 8 | Hollow measure carried past a square's edge | yes | Faint line between squares gone |
| 9 | Lifts hang in the air on phones | yes | The tram was painted down the cliff face |

## Measured at the end (page dab8da04)
- RTX 3090, 2400 x 1500, moving: Tower Three 2.1 ms (live 2.2), from across 4.0 (live 2.8). One still picture 5.1 ms, so 96 take about half a second. Graphics memory about 1.2 GB (live about 1.15). All squares in 14 to 22 s (live 10, with half the squares).
- Weak Apple chip (GitHub's virtual Mac), computer page at 1288 x 720, moving, Tower Three: 100 ms, live 102. Both too slow to be smooth there. Idea, not built: computers with a weak chip could use the phones' short shader text while moving.
- Looked at with no page error: Jackson, Alta/Snowbird, Highlands, Winter Park, Steamboat, Copper, A-Basin, each at its steepest spot (pics/six-other-maps.jpg); reset of the graphics card at Jackson.
- NOT done: a real iPhone, Safari timing, an older computer with its own graphics chip.

## Lessons
- An Apple chip pays for shader code that never runs. Write what is always 0 as 0 so the compiler drops it.
- Test pages on claude.ai: `.bin`, `.glb` and `.ktx2` files may be refused (415) when the page fetches them; JSON works. `copy/pack.py` does it.
- The desktop app's browser pane: front the tab before timing, or the map is drawn at 450 x 225.
- Third review (Sonnet) of the exact page that went live: one find, fixed (the picture could stay black if the graphics card reset while it was sharpening).
