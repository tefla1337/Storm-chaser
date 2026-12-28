# Squares prepared away from the page, several at once (Dec 27 2026; live since Dec 28 2026)
Aybars asked if the maps could be 10 times faster with more detail, tried a private copy on a phone, and said yes on Dec 27. Undo: revert the merge of PR 349.

## Where the time went (RTX 3090, Ryzen 5800X3D, Chrome, files from this computer, 1400 x 900)
Drawing was never the wait on this computer: 1.5 to 2.3 ms a picture. Getting to full detail was: 10 to 13 s after flying to a steep spot, one square after another on the page's own thread, with freezes of 0.5 to 0.9 s. The download was a small part (23 MB; 12.8 s at 100 Mbit/s against 10.4 to 11.5 s with none).

## What changed
- `maps/square.js` : a worker that makes a square (base, half-meter ground, 3D rock, slopes). Up to 8 run at once, 2 on phones. A square stays with one worker. The nearest squares are finished first.
- The page only hands the results to the graphics chip. The picture is the same (0.004% of dots differ by more than 8 of 255 at Tower Three).
- Shader programs are readied while the mountain loads.
- Computers: 40 squares, not 28; half-meter ground on 36, not 22; 3D rock on 32, not 18. No new files: the site grows only by square.js (14 KB).
- The old way stays in the page: `?plain=1`, a browser without workers, or a worker that fails, doesn't start in about 20 s or doesn't answer in about 85 s. That ends all the workers and brings back the old limits (28, 22, 18). Tested with workers made silent and with a `square.js` that never came: full detail came back in both. The workers start with the first square, so a page without the map (`?embed=1`) starts none.

## Run
`python patch.py <page in> <page out>` ; every edit must match exactly once. The live page is storm-maps 2d6d5515 with this patch, which is in `maps/index.html` now: running it again on that page stops at the first edit. `mkcopy.py` makes the private test copy.
**The steps in square.js are copies of load(), finer(), cliffs() and relief() in the page. Change both.** Raise `?v=` in patch.py when square.js changes.

## Measured
| | before | after |
|---|---|---|
| Jackson, Tower Three: full detail | 10.4 to 12.8 s | 2.3 to 2.6 s |
| Alta/Snowbird, Cirque | 11.6 s (28 squares) | 3.8 s (40 squares), 2.5 s with 28 |
| Highlands / Steamboat | 11.1 / 12.0 s | 2.3 / 2.9 s |
| Rock on the 8 nearest squares, Tower Three | 6.5 s | 1.3 to 1.8 s |
| Longest freeze | 0.5 to 0.9 s | about 0.1 s, once 0.2 (one early Alta run 0.4) |
| Graphics memory, Alta/Snowbird from across | 1.06 GB | 1.41 GB |
| One picture, same view | 2.2 ms | 2.9 ms |

Phone-sized page on the same computer: 4.7 s to 1.5 s, and 7.3 s to 1.7 s with the main thread slowed 2 times (that slowing does not reach workers). Longest freeze 0.83 s to about 0.05 s from the second view on; the first view after opening still has one of about 0.5 s (0.8 to 1.2 s before). 
Real iPhone (iOS 18.7, inside the Claude app, Dec 27 2026), all in one page load, no crash. Tower Three 6.8 s today, 3.3 s new; Corbet's 5.5 and 2.8 s (each the average of 2). Six views in a row 18.0 and 14.4 s. Longest freeze mostly 0.15 to 0.25 s today, 0.1 s new; right after opening the new way had 0.4 s in 2 of 4 loads.
Going back to Tower Three: 0.1 s today, 1.5 s new. Not a slowdown: at phone size on the computer, today's way stays with a leftover square (1_3 instead of 2_3), the new way brings the right one.
An earlier test loaded the page anew for each step and crashed right after today's way had finished. Seen once, cause not proven. (The next test's restart was Aybars reloading by mistake.)
Memory at phone size on the computer: page 0.80 GB at most today, 0.85 GB new; graphics 1.38 and 1.35 GB. It does not grow over 20 views.
Tested without errors: quick switches between all seven maps, snow depth, photo, lost graphics chip, workers failing.

## Checked again on the ski plan change (Dec 28 2026, storm-maps 2d6d5515)
All seven maps at a steep spot, computer size, full detail before and after: Jackson 12.3 and 2.5 s, Alta/Snowbird 12.8 and 3.5, A-Basin 5.6 and 1.5, Highlands 9.0 and 2.0, Steamboat 10.2 and 2.4, Winter Park 6.4 and 2.2, Copper 3.1 and 1.1. At most 0.004% of dots differ by more than 8 of 255.
Ski plans: 112 small versions (seven maps, four hours, today and three days and winds picked by hand) say word for word what the page before said.
