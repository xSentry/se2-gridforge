# GridForge

Author Space Engineers 2 grids in Python or JSON. Inspect their geometry offline, check the routes and equipment a player needs and export native C# builders. The runtime has no Python, AI service or external plugin dependency.

**Development build 0.1.0.dev1** · Windows retail 4.1.1.97 compilation checked · Fresh game verification pending · Private, no distribution licence selected.

## Start with a checkout

Use Python 3.10+ and a recent pip. The wheel has no runtime dependencies. Building it requires setuptools 68+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
python -I -m unittest discover -s tests -v
gridforge poses
gridforge schema
```

Tests use synthetic data. Real layouts require a [local catalogue](docs/native.md). Set `GRIDFORGE_CATALOG` or put `catalog.json` in the working directory. An explicit `catalog=` path or CLI `--catalog` takes priority. The repository and wheel contain no game catalogue.

## Generate, inspect and export

Use a fresh destination for the project file. The seed fixes the door positions, accent and service side for a given generator and Python version.

```powershell
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
gridforge query SlidingDoor
gridforge generate Plant local/plant.json --seed 23
gridforge analyze local/plant.json --isolated
gridforge preview local/plant.json --output local/views --cut 8
gridforge export local/plant.json --mounts --isolated --namespace Example.Construction
```

Open `local/views/preview.html` to orbit, cut through the building and select a placement. Four SVGs and a JSON index share its part IDs. Inspect the work position, route and egress before accepting a layout. See [generator options](docs/components.md), [engineering scenarios](docs/engineering.md) and [preview controls](docs/preview.md).

The final command writes `generated/Forge.cs` and `generated/Layout_Plant.cs`. Include both in a mod's simulation assembly. The host chooses a world transform and queues `Example.Construction.Forge.Spawn_Plant(host, position, forward, up)` once. It owns clearance, identity, persistence and recovery. Export alone does not install or activate anything.

## Author a plan

```python
from gridforge import Plan

p = Plan("MiningOutpost")
p.deck(0, -1, 0, 4, 4, "Steel")
p.put("ArmorCubeLight50", 0, 0, 0, "Amber")
p.validate()
p.export("generated", namespace="Example.Construction")
```

Coordinates specify minimum occupied cells, four per metre. The 4 × 4 deck covers 40 × 40 cells at Y = −1. The cube starts at Y = 0. See the [original powered doorway](examples/threshold.py) for lighting, a door, controls and battery placement. Run it in its own output directory when using a different namespace.

## Work with agents

A minimal `plan.json` uses one root. For multiple roots, use the [project contract](docs/contract.md).

```json
{"name":"Probe","blocks":[{"kind":"ArmorCubeLight50","x":0,"y":0,"z":0,"paint":"Amber","pose":"N","progress":0.75}]}
```

Use `gridforge validate plan.json`, then `gridforge preview plan.json` even after a collision. `gridforge repair plan.json candidate.json --mounts` tries bounded vertical moves and reports edits. Review the candidate before adoption. Keep exact catalogue keys, including trailing spaces.

All 24 proper rotations are available. Overlap and connectivity use conservative boxes. Mount group directions leave socket overlap uncertain. Openings, vehicle envelopes and power ratings come from explicit declarations. Only native evidence can establish physical traversal, actual supply, working suspension and save safety.

[Agent skill](skills/gridforge/SKILL.md) · [Architecture](ARCHITECTURE.md) · [Native checks](docs/native.md) · [Evidence](docs/evidence.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Distribution](docs/distribution.md)
