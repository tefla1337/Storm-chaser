# Mountain model (research/PLAN.md section 89)
Winters 2020-21 to 2025-26 and Nov 1 to Dec 28 2026. What each file is and how to make it again (scripts on `main`, `research/`):

| File | What | Made by |
|---|---|---|
| `stations.csv` | 841 SNOTEL gauges | `mountain_model.py stations DIR` |
| `gauges.csv.gz` | daily water and snowpack (USDA, AWDB) | `mountain_model.py gauges DIR`, 6 minutes |
| `runs-<winter>.tar` | 1,195 past ECMWF and GEFS runs at the gauges and as grids | `mountain_model.py pull DIR`, 95 GB read, 80 minutes, 11 GB of memory |
| `ground.npz` | ground around each gauge, PRISM normals | `mountain_fit.py ground DIR`, 15 minutes |
| `tries-*.csv` | the settings tried | `mountain_fit.py choose DIR` |
| `numbers-*.npz` | every method's forecast for the scored winters | `mountain_fit.py score DIR --reviewed`, 10 minutes |
| `result.md`, `result-snowpack.md` | the tables | `mountain_fit.py report DIR` |

`mountain_fit.py table DIR` first joins them (20 s). The large files are in the project's files, `mountain-model/`; the small ones on `research-data`, `mountain-model/`.
Sources: ECMWF IFS ENS and NOAA GEFS forecast data processed by dynamical.org from ECMWF Open Data and NOAA (CC BY 4.0); USDA NRCS SNOTEL; AWS Terrain Tiles; PRISM Group, Oregon State University, https://prism.oregonstate.edu, accessed 29 Dec 2026.

## Added Dec 30 2026 (research/PLAN.md section 105)
- gem-sites.csv, gem-result.md: the 169 gauges and the tables of the Canadian model test. In the project's files only: gem-runs.tar.gz (Open-Meteo's hourly columns, CC BY 4.0, data from Environment and Climate Change Canada; `research/mountain_gem.py pull`, some two hours at its free limits), gem-days.npz, gem-numbers.npz.
