# Highlands jumps, trees, half-meter ground and 3D rock, ready for the live maps once Aybars says yes (Dec 26 2026). NOT LIVE
Built on branch storm-maps at d20c6b0; no highlands file had changed there by 84d3dc4 (Dec 26, 7:19 pm ET). The page itself (index.html) does not change.
- highlands-maps.tar: unpack over the branch, all files go in maps/ (trees, tr.bin already packed, half-meter pieces and their lists for three snow depths, 3D rock). Check with SHA256SUMS.
- maps/local.json: set only the "highlands" key, from local-highlands.json. It holds `v` (videos) for three spots.
- maps/cliffs.json: set only the "highlands" key, from cliffs-highlands.json.
- maps/data.json: under highlands, runs, rename "Flip's Leap" to "Filip's Leap" (the resort's own sign). Do it in make/ as well, or a rebuild brings the old spelling back.
- pack.py needs no rerun: heights did not change and tr.bin is packed.
- Built by highlands/scripts/: get.py, conv.py, trees_all.py, merge_all.py (trees), fine_h.py, newmaps.sh (half-meter ground), b1 to b4.py with bld.sh (3D rock), hold.sh (accuracy test), test_h.sh, mkart_h.py (test copy), ready.sh (this folder).
- Not done: tree shade in the light pictures and the far woods picture still come from the old trees until the squares are redrawn.
- After the push: open Highlands on a computer and a phone, fly to each spot, tap a name.
