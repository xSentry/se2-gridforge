# GridForge

Build Space Engineers 2 grids in Python, check occupied cells offline and generate C# for a mod's simulation scripts. The game runs native GridBuilder code. No Python, AI service or extra plugin runs in the game.

**Private development snapshot · 0.1.0.dev0**. Compiled on Windows with retail 4.1.1.97. The standalone example still needs a live spawn. Original tooling uses [zlib](LICENSE). The simulation runtime, lab probes and GridForge-authored output fragments use [0BSD](LICENSE-0BSD). Game content and user designs are outside these grants. See [evidence](docs/evidence.md), [distribution](docs/distribution.md) and [alpha gates](ROADMAP.md).

## Start with the offline checks

From a checkout in PowerShell, use Python 3.10+ and a recent pip. The wheel has no runtime dependencies. Building it requires setuptools 77.0.3+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
python -m unittest discover -s tests -v
```

Tests create synthetic definitions in temporary directories. To design with real blocks, [create a local catalogue](docs/native.md) once per game build. Set `GRIDFORGE_CATALOG` or put `catalog.json` in the working directory. An explicit `catalog=` path or CLI `--catalog` takes priority.

```powershell
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
gridforge query SlidingDoor
python examples/threshold.py
```

[Threshold](examples/threshold.py) is the original powered doorway test layout. Expect `generated/Forge.cs` and `generated/Layout_Threshold.cs`. Both belong in the same simulation assembly. Export does not register a mod or spawn anything. [Wire up the server callback](docs/native.md) to test it.

## Author a plan

```python
from gridforge import Plan

p = Plan("MiningOutpost")
p.deck(0, -1, 0, 4, 4, "Steel")
p.put("ArmorCubeLight50", 0, 0, 0, "Amber")
p.validate()
p.export("generated", namespace="Example.Construction")
```

Coordinates specify the smallest occupied cell on each axis. One cell spans 25 cm. Here the deck covers 40 × 40 cells at Y = −1. The cube starts at Y = 0. Width and depth count deck **tiles**. `put` takes a block key, X, Y, Z, optional paint and pose, then keyword-only `progress`. See [geometry and multiple grids](ARCHITECTURE.md).

## Work with JSON

Save a layout as `plan.json`. Use exact keys from `query`, including trailing spaces.

```json
{
  "name": "Probe",
  "dynamic": false,
  "blocks": [
    {"kind":"ArmorCubeLight50","x":0,"y":0,"z":0,"paint":"Amber","pose":"N","progress":0.75}
  ]
}
```

```powershell
gridforge --catalog local/catalog.json validate plan.json
gridforge export plan.json --namespace Example.Construction --output local/scripts
```

Success prints JSON on stdout. Data errors return 1 with JSON on stderr. Command syntax errors use argparse and return 2. Validation stops at the first error. JSON describes a single root. Use Python for patterns and multiple roots. Use trusted catalogues and sensible bounds because memory scales with occupied volume.

## What the checks mean

Eight poses, rectangular occupancy, six-neighbour connectivity, seven HSV paints and partial builds are supported. Hollow and sloped prefabs can produce conservative overlap errors. Face adjacency cannot verify mounts, usable doors, structural integrity, power or moving clearances. There is no preview yet.

[Agent workflow](skills/gridforge/SKILL.md) · [Contributor guide](CONTRIBUTING.md) · [Project instructions](AGENTS.md) · [Changes](CHANGELOG.md)
