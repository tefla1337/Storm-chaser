# Videos on the known jumps, cliffs and chutes
Asked for by Aybars, Dec 26 2026: click a spot and a video of it shows beside the map, starting right before the jump.
- `clips.py <index.html> <out>` adds the card, the list of spots and the flight; `addvideos.py <local.json> <out>` adds the videos (field `v`, format in place-spots/PROCESS.md). Both stop if what they change has moved.
- `trypage.py` makes the trial page: `maps/try-videos.html` with `maps/local-try.json`. Nothing links to it. Delete both once the live page has the videos.
- Tests: `act.js` (desk, desk2, phone, embed, blocked), `fix.js` (embed, late, turn), `all.js <mountain>`; they expect the page at localhost:8130/maps/, with A-Basin's and Jackson's names in local.json too.
- Nothing is asked of YouTube until a card is opened (one still), and the player loads on Play. The player's address takes whole seconds, so a start such as 16.7 s is asked for once it answers.
