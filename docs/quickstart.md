# GridForge for developers

[Back to the README](../README.md)

## Install from source

Use Python 3.10 or later. If you prefer the CLI or Python API, run these commands in PowerShell from the GridForge checkout. The installed package has no third-party runtime dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
python -I -m unittest discover -s tests
gridforge poses
```

For a [geometry-only comparison](media/hulls.png) without game data, run `python examples/demo.py`. The tests use synthetic data. You can list the 24 rotations and available paints with `gridforge poses` or inspect the format with `gridforge schema` before setting up SE2.

**For real layouts**, [build a local catalogue](native.md#catalogue) from your own game installation. On first use, run the [native batch](native.md#run-a-native-batch-from-a-clean-checkout) once. Reuse its catalogue for offline design work. Keep it outside version control. The examples below assume you saved it as `local/catalog.json`. Set `GRIDFORGE_CATALOG` once per shell or use `gridforge --catalog <path> <command>`.

## Build your first project

Generate the [Plant site](media/gridforge.svg) and its parked vehicle. Choose a fresh output filename for each design. Keep the seed, catalogue, Python version and GridForge version fixed to reproduce the layout.

```powershell
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
$env:GRIDFORGE_SDK = Read-Host 'Full path to the matching Mod SDK'
gridforge generate Plant local/plant.json --seed 23
gridforge logistics local/plant.json
gridforge inspect local/plant.json --mounts --isolated --output local/views --cut 14
```

Open **`local/views/preview.html`** in a browser. Drag to orbit, scroll to zoom and lower the cut plane to look inside. Pick a block to find its original row in the plan. Follow the route from the door to the controls, storage and exit. The same folder contains a four-view PNG, individual SVG drawings, a JSON index and the inspection report.

On the reference catalogue this example has **198 blocks on two independent grids**. The isolation check rejects face contact between the vehicle and the site. Once the checks pass, export both grids together.

```powershell
gridforge export local/plant.json --mounts --isolated --namespace Example.Construction
```

| Generated file | What goes into your mod |
| --- | --- |
| `generated/Forge.cs` | Shared C# runtime, included once for the namespace |
| `generated/Layout_Plant.cs` | Placement instructions and the `Spawn_Plant` method |

Include both files in the same simulation assembly. Your server code chooses a safe transform and queues `Example.Construction.Forge.Spawn_Plant(host, position, forward, up)` once. Track the returned entities so loading a save does not spawn duplicates. [Follow the integration guide](integration.md) for the host lifecycle.

**Players need only the mod.** Python, the local catalogue, test probes and agent tools stay on the development machine. Sentry’s Hostile Frontiers uses this split to share GridForge’s geometry and export code while keeping its encounters, patrols and spawning rules in the mod.

## Author a plan in Python

Place a cube on a ten-metre square deck. Coordinates give the minimum occupied cell of each block. Four cells span one metre. Here the deck covers 40 × 40 cells at Y = −1 and the cube starts at Y = 0.

```python
from gridforge import Plan

p = Plan("MiningOutpost")
p.deck(0, -1, 0, 4, 4, "Steel")
p.put("ArmorCubeLight50", 0, 0, 0, "Amber")
p.validate()
p.export("generated", namespace="Example.Construction")
```

For a larger example, inspect [Threshold](../examples/threshold.py) to see how a battery, lights and door controls fit around a passage. Keep separate output directories for different namespaces.

## Author a plan in JSON

Use `gridforge schema` for structured output and `gridforge query SlidingDoor` to look up exact catalogue names. Save this minimal example as `plan.json`.

```json
{
  "name": "Probe",
  "blocks": [
    {"kind": "ArmorCubeLight50", "x": 0, "y": 0, "z": 0, "paint": "Amber", "pose": "N"}
  ]
}
```

Run `gridforge validate plan.json`. If placements overlap, `gridforge preview plan.json` can still show the conflict. Use `gridforge repair plan.json candidate.json --mounts` to try bounded vertical moves. Review the proposed edits and recheck access before accepting them.
