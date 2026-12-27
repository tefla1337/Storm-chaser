# Ski zones: a dashed outline in their own color (Dec 26 2026)
STATE: LIVE on Aybars's card "Yes, put them live". Aybars preferred an outline in another color over shading. Undo: revert this one commit.
WHY: 63 OpenStreetMap zones (bowls, glades, chute groups) are closed loops and were drawn like runs; Nostrils' crosses a 40 ft cliff.
HOW: `python zones.py <page in> <page out>`, page only. A loop ends within 5 m of its start. Color is ZC; run ratings keep their rating's color, dashed. It stops if a spot in the page moved. index.html already has it, so rerun it only on a page from before this commit.
CHECKED: read by Sonnet 5.6; every run line can still be tapped on all eight maps; 61 of 65 taps at a zone's middle name it (at the other four a run is nearer).
