# Storm maps on a phone: faster and smoother, same detail (night of Dec 24-25, 2026)

State: built and tested on storm-maps tip e3be6da. NOT live. Goes live only on Aybars's yes, pushed by the thread "Get sharper terrain for storm maps".

## To put it on the page
1. `python3 pack.py <maps folder>` makes `<map>-h.bin` (heights) and `<map>-tr.bin` (trees) and proves they unpack to the same numbers. RUN AGAIN whenever a `-h.png` or `-trees.bin` is redrawn, or the page shows the old ones. Keep the originals, the make scripts read them.
2. `python3 speed.py <index.html in> <index.html out>`. Every edit must match exactly once, so a changed page stops it instead of breaking.
3. Tests: use.js, sw2.js (switch mountains), pinch2.js, seat2.js (trees sit on the ground), emb.js (small version), ab.sh (old v new).
mkcopy.py makes the phone test copy (see also /mnt/project-files/trees-mockup/).

## Scores, fixed before the tries
Phone emulation: processor 4 times slower, 12 Mbps, 60 ms delay. Seconds to first view and to trees, processor time per frame while pinching and dragging, gaps between frames, longest freeze, MB. Drawing cost: software drawing of fixed views, with pictures compared. Timings drift up to 10% between runs, so old and new take turns. Tuned on Jackson, Steamboat, A-Basin. Held out: Copper, Alta/Snowbird, Highlands, Snowmass, Winter Park.

## Result on tip e3be6da, all eight mountains, two runs each side
First view 43 to 45% sooner (Steamboat 6.7 to 3.4 s, Snowmass 7.3 to 3.6, Winter Park 6.2 to 3.0, Copper 5.9 to 2.9, Highlands 4.5 to 2.4, A-Basin 3.8 to 2.1, Alta 5.6 to 4.1, Jackson 3.8 to 2.9). Trees 19% sooner. Processor time per moving frame down 21 to 23%. Gaps between frames down 22%. Worst freeze Jackson 355 to 134 ms, Alta 431 to 162; the other six already 60 to 80 and unchanged within noise. MB to first view down 25 to 27%.
Drawing cost (page 8c57553): 14 to 19% lower on the tuning mountains, 7 to 15% on three held-out ones.
Longest single block while loading (0.8 to 1.9 s, the light picture going to the graphics chip) did not improve. That is the next thing to go after.
Detail: heights and the full tree set identical on all eight (same.js).

## Kept
grid, rects (screen sizes read once), early (map files asked for at the top of the page), dates, labels and snow numbers (glide while moving, full layout when still or tapped), windstart (wind built in pieces), ground, plain, trim, chunks (less drawing that nobody sees), trees, sunlater (sun colors only when asked for), packed (heights and trees), memo.

## Tried, not kept
front (nearest trees first), decode, glide2 with blend32: no gain. webps: 7 to 8% fewer MB, no time saved, more upkeep. streaks: within noise. blendfast: no evidence of its own.

## Checks
Two reads by Sonnet 5.6. The first found still wind with reduced motion, the small version downloading a map early, and tap targets lagging; fixed. The second found nothing new. Not tested on a real phone or graphics chip.
Old quirk, live too, not fixed here: the second tap of a double tap zooms and also picks what was under the finger.

## Next ideas
Split or shrink the light picture upload; pack the heights of the fine squares.
Rechecked Dec 25, 8:15 am MT on storm-maps 7f0d9ec (small cliffs back): both patches apply, seat2/sw2/pinch2/same.js pass on the new squares, all eight mountains. use.js fails 'plan comes back' and one click on the live page too.
Rechecked Dec 25, 11:45 am MT on storm-maps a7545ab (half-meter ground, computers only): both patches apply; same.js and seat2 pass on all eight, pinch2 passes, sw2 settles (it logs a caught 'finer' error that the live page logs too), half-meter ground draws at Jackson and Alta (tests/desk.js).

## Dec 27 2026: phones stop carrying the computers' close-up look

The ground's drawing code holds a block for computers only (between `/*C1*/` and `/*C2*/`). Phones never ran it, but having it in the program slowed every dot of ground. `maps/index.html` now takes it out where the pointer is a finger.

One picture, Chromium on a GitHub Mac with an Apple graphics chip, 660 x 810 dots, median of 48:

| View | Before | After |
|---|---|---|
| Jackson, Tower Three Chute | 15.0 ms | 5.5 ms |
| Highlands, Filip's Leap | 12.8 ms | 3.5 ms |
| Alta/Snowbird, Cirque | 13.4 ms | 3.9 ms |

Not timed on a real iPhone; there the drop may be smaller. Safari's engine gave no usable times.
Looks the same: seven views on three mountains (sun, cloud, contour lines, a wind and steepness layer, the photo ground) differ from the old picture by no more than about 0.04% of color values, and two drawings by the old page differ by nearly as much.
Undo: revert the commit.
