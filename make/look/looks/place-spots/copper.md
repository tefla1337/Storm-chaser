# Copper spots: placed, evidence, ruled out (Dec 26 2026)
Test copy: https://claude.ai/artifact/PSsF9RwpNUJbhZZJp2W18A (buttons fly to each spot, one swaps new and live trees). Files to go live: copper/ready/. Map meters as in PROCESS.md.
## Bush jump: x 1326.6, y 3794. Aybars: "I trust you on the primary bush jump then"
- https://www.youtube.com/watch?v=qv0Pi2u4OUI at 0:14.6. Camera worked out from both forest edges, the big trees on the right, the station roof and lift towers: best spot 1322 to 1326, 3794. The lower bushes (1347,3787), which Aybars first suspected, fit ten times worse: the big trees would already be behind the skier.
- One bush, 6 to 7 ft in the 2016 scan, on an even 38 to 40 degree slope. No rock or lip, so no cliff is drawn.
- cables.py calls Sierra's line 31 to 37 m off. False alarm from trees: tower shadows in the photo sit on the mapped line.
## Upper bush hit: x 1276, y 3868 (within 15 ft). Aybars asked for it: "I would like to see that second hit as well marked"
- Same video, 0:03.6 to 0:04.5: the skier ahead gets air, then the camera crosses the bushes with the lone tree (1292,3848) ahead. Bushy edge of a bench just below the third tower. Name is ours, not a local one.
## Onion Roll: x 1476, y 3957
- https://www.youtube.com/watch?v=fO7okipIuhA at 0:07.2 and https://www.youtube.com/shorts/YSEK4zhxYLc . Camera fit from Rendezvous's tower, both forest edges, a tree clump, a roof and the skyline; rolls.py finds the same roll by itself. Ground and snow, not rock. NFkoKvSHsTU shows nothing useful.
## Contest rock: x 713, y 4482 (within 15 ft)
- https://www.youtube.com/watch?v=PYdsgqJ6xQs . 0:01: Jacque Peak, the peak right of it and the ridge line put the drone at 828,4430, 60 m up, looking 247; the rock pair under the people is this one and its neighbour (723,4472). 0:18, looking the other way: Mountain Chief's top station, the ridge edge and two rocks behind (804,4386 and 818,4391) fit this rock with a cost of 49; the next best spot is its own neighbour (82), other rocks 97 and up. Script g6.py, picture copper/contest-rock-match.jpg.
- Taken to be the same rock at 0:28 and 0:40 (same shape); those frames were not fitted.
- 0:18 is NOT looking at Sierra's top station; that guess cost an hour.
## Not placed
- Motorcycle jump: the one written source only says Upper Enchanted Forest, from the second Lillie G gate, near a natural half pipe. Watched yAnn0Lisj8A, gJMa-pFvgbI, DJq-9wiyLMo, U9s4uRfrSNo, Y3e6GBvBUHM: none shows it. Gullies that could be the half pipe: 2130,3850 (steepest walls), 2350,3850, 2285,3900. Needs a local's word.
- Tan cliff in the trees: PYdsgqJ6xQs 0:34 to 0:38 (two different rocks) and Oqkf-YoA4Uk 0:55. Lower slope below the West Ridge; candidates near 985,4512, 1025,4535 and 890,4608. No skyline in the frames, nothing settles it.
- Largest rock on that face: 956,4409, about 45 ft within 20 ft, beside Bradley's Plunge. No video or name tied to it.
## Trees
- 309,974 to 311,672. Boxes: x1206-1900 y3430-4144 (Sierra, Union Peak), x700-1120 y4180-4720 (West Ridge), and bushes down to about 3 ft in x1206-1360 y3740-3920 (findlow.py, only near the two bush hits). Checked on the summer photo; six dots on bare rock or a sign, and one boulder, taken out by hand.
- findtrees.py here cuts the points to the box first, which fixes the IndexError and false trees along the edge.
## Method worth reusing
- Drone frames: g5.py and g6.py. Fix one landmark (lift top or peak), use people's height for the distance, score the ridge edge. A wide USGS height map (10 m, 12 by 14 km) gives the peaks behind.
