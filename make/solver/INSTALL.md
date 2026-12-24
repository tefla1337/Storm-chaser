# WindNinja's momentum solver in a cloud container (worked Dec 24 2026, Ubuntu 24.04, about 10 minutes)
1. WindNinja 3.13 from conda-forge (package `windninja`, with micromamba). Its `share/windninja/ninjafoam` has templates for OpenFOAM 2.2.0, 8 and 9.
2. OpenFOAM 9: `curl -L https://dl.openfoam.org/ubuntu/dists/jammy/main/binary-amd64/openfoam9_20220602_amd64.deb` (89 MB; check its SHA256 against the `Packages` file beside it), `dpkg -x` it, copy `opt/openfoam9` to /opt. `apt-get install --no-install-recommends openmpi-bin libopenmpi-dev flex`.
3. `git clone --depth 1 https://github.com/firelab/windninja`; with `env.sh` sourced, `wmake libso .` in a copy of `src/ninjafoam/9`, then `wmake` in its `utility/applyInit`.
4. `mom.sh <mountain> <direction> <cells> <threads> <iterations>` runs one; `all.sh <cells> <mountain...>` runs eight directions, two at a time. Turn processor binding off (env.sh does), or two runs share the same cores and take twice as long.
Time: 100,000 cells, 300 iterations: about 100 s on 4 threads, about 3 minutes on 2.

- WindNinja 3.13 from conda writes zeros in its last step after a momentum run: use `output.raw` through `grid.py <run folder>`, which prints OK or BAD. Runs that blow up (means far above 15 m/s) were redone with `alls.sh` (steadier settings, see RULE-9.md).
- Result Dec 24 2026: worse than the fast solver at the weather stations. Don't rerun at this mesh size.
