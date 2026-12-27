# Jackson jumps, cliffs and trees, ready for the live maps once Aybars says yes (Dec 26 2026). Aybars said yes to names and trees Dec 26, 6:46 pm MT
Built on storm-maps d20c6b0. The page itself (index.html) does not change.
- maps/jackson-trees.bin and maps/jackson-tr.bin: replace. tr.bin is already packed, pack.py needs no rerun. If the live jackson-trees.bin is no longer the one in d20c6b0, rerun scripts/wmerge.py on it (blocks in ../trees/blocks.tar.gz).
- maps/local.json: set only the "jackson" key, from local-jackson.json. Leave the other mountains' keys alone.
- local-jackson.json also holds `v` (video links), which the live page shows since 8cfae44.
- Checked against 8e0c1b1 (Dec 26, 6:47 pm MT): both Jackson tree files are still the ones in d20c6b0, and local.json has no jackson key yet.
- Fixed after the read (Dec 26, 7 pm MT): no tree stands on a mapped building any more, 166,117 trees, and the old trees stay where the laser surveys have no data; five drop heights corrected. See ../../jackson.md, last section.
- Before the push: one read by a different model. After it: open Jackson on a computer and a phone, zoom in under the Sublette chair, tap Nightmare.
- Not done: the tree shade painted into the light pictures, and the far woods picture, still come from the old trees until the squares are redrawn. That shows most at the top (Rendezvous Bowl to East Ridge), where the live map had no trees at all.
- Why the top had none: the best scan has a hole there. The second scan fills it, but files its ground (under spring snow) as class 21, so a tool looking for class 2 finds no ground and no trees. The same trap applies to anything else built from WY_NConverse_3_2020.
