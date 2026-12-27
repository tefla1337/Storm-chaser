# Winter Park, ready for the live maps. Aybars said yes on a card, Dec 26 2026, 7:47 pm ET
Built on storm-maps d20c6b0. index.html does not change. Read by Sonnet 5.6 on Dec 26; its text fixes are in.
- winterpark-maps.tar: maps/ with 294 files (21.8 MB, the site grows by 4.7 MB), checked by SHA256SUMS. Heights, half-meter ground, rock and light pictures of 11 squares at three snow depths, tiles.json, fine.json, trees, packed trees (pack.py needs no rerun) and 14 cliff files. No file is removed.
- If any Winter Park file on storm-maps changed since d20c6b0, rerun scripts/assemble.py on the new one instead of copying tiles.json and fine.json.
- cliffs.json: set only the "winterpark" key, from cliffs-winterpark.json. local.json: same, from local-winterpark.json. Leave the other mountains' keys alone.
- The field `v` (video) needs the page part from thread "Add videos to cliff spots"; without it the page ignores it.
- After the push: open Winter Park on a computer and a phone, zoom in on Danger Cliffs and Hole in the Wall, tap a spot. Undo is one revert.
