# Alta/Snowbird: 3D rock for the gaps near black runs (Dec 26). Aybars said yes Dec 26, 7:56 pm Eastern; handed over to be pushed
files/ replaces 11 cliff files in maps/: 0_3 1_3 2_2 2_3 3_1 3_2 3_3 4_1 6_3 7_2 7_3. Nothing else changes (cliffs.json already lists them, no page change). Checksums: SHA256SUMS. Built on storm-maps c97af83's trees and today's bare ground.
- WHY: the first build only made rock where a rock picture showed it. These add all treeless ground over 50 degrees. Steep face near black and double black runs without 3D rock: see the card; measured by place-spots/scripts/sharp.py.
- CHECKED: 10% of laser points held back in 1_3 and 7_2: 90% within 17 and 14 cm of the new rock, 67 and 61 cm for the half-meter ground. A Sonnet read: all files decode as the page reads them, nothing lost, 0 of 30 random new patches wrong (20 rock, 1 road edge, 9 unclear in shadow). It found the walls of a building at 2332,822 (3_1); taken out in b1.py.
- LOOKED AT: Gadzooks glade (1108,2395) and a 50 ft tower the live map draws as a column of snow (5623,2036).
- KNOWN: some small rocks stop flat at a square's edge ((904,2304), (2495,768), (5788,2304), (210,2304)); snow line at the foot is toothed up close.
- TO GO LIVE, only after Aybars's yes: copy files/ to maps/, one commit. Undo is one revert.
