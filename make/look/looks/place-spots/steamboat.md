# Steamboat, ready to push once Aybars says yes (Dec 26 2026, evening). NOT approved yet
Built on storm-maps d20c6b0. The thread "Get sharper terrain for storm maps" pushes.
- local-steamboat.json: maps/local.json, key `steamboat` (2 spots). Touch no other key.
- cliffs.json (maps/): add key `steamboat`: 3_0 4_0 4_3 4_5 5_0 5_1 5_4 6_0 6_1 7_0 7_1 7_2 7_3 8_2 8_3. Touch no other key.
- steamboat-trees.bin, steamboat-tr.bin (already packed): maps/. 366,898 -> 466,759 trees.
- files/: copy over maps/ (steamboat-d34/ and steamboat-d184/ are the thin and record snow versions). Twelve squares: 5_0, 6_0, 6_1, 7_0, 7_1, 7_2, 7_3, 8_2, 8_3 (ground changed) and 4_3, 5_1, 5_4 (only half-meter pieces and rock pictures are new): heights, half-meter pieces, rock, light; steamboat-tiles.json and steamboat-fine.json for each depth; 15 steamboat-t*-cliff.bin (3D rock, computers only).
- About 11 MB more on the site (measured against the live files), 834 to about 845 MB.
- Checked: redrawing from the old ground gives the live heights within 0.02 m and the live light within 3 of 255 outside the changed spots (5_0, 7_3). No height gap over 0.05 m where squares meet, average snow.
- Not redone: the wide far-away picture and heights, and the baked tree shade outside the twelve squares.
- Check after the push: both names, rock in Boulder Field at each depth, a phone with the larger tree list.
- Undo: one revert.
