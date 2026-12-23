# Simulated wind test (written Dec 23 2026, before any simulated map was compared with snow depth)
The April 19 2019 snow-depth file has been seen already: the current map scored 0.31 Copper main box, 0.21 Breckenridge, 0.01 A-Basin (rank correlation after elevation and slope; mean 0.18). So this is a comparison on known data, not a fresh test. One set of settings, chosen from physics and the current map's own values; no second try on this file.
## What is run
- Wind: WindNinja 3.13 (US Forest Service), conservation-of-mass solver, neutral air, grass surface, 40 m mesh, 16 directions, same terrain as ext-*.npz. Each field is scaled so the mean speed over the highest 5% of cells is 10 m/s.
- Snow: carrying capacity E = u^2 x max(0, u-5) (the current map's threshold). Drifting snow q adjusts to E over L = 100 m along the simulated wind: dq/ds = (E-q)/L. Deposit d = (q-E)/L. Score = tanh(d / 90th percentile of |d| on open ground).
- Winter mix: the same hours and the same weights by direction as the current map.
- Candidate A: the simulated score. Candidate B: the average of A and the current map, each divided by its spread on open ground.
## Counts as better (for A, then for B)
1. mean correlation of the three places at least 0.05 above the current map's; 2. no place falls by more than 0.05; 3. at least two of three places beat 6 of 7 turned maps; 4. mean correlation after also removing sun is not lower than the current map's.
If both pass, use the one with the higher mean after sun. If neither passes, the page keeps the current method.
Then, description only: the local claims in areas/CLAIMS.md.
Known limits: this solver bends and speeds up wind around ridges but does not make the swirling eddies behind them; one storm is not a winter; nobody else has reviewed this.
