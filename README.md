# GridForge

[![Space Engineers 2](https://img.shields.io/badge/Space_Engineers_2-Grid_authoring-E5B64C?style=flat-square)](https://store.steampowered.com/app/1133870/Space_Engineers_2/)
[![Python 3.10 or later](https://img.shields.io/badge/Python-3.10%2B-496D92?style=flat-square&logo=python&logoColor=white)](#install-from-source)
[![Authoring contract 1](https://img.shields.io/badge/JSON_schema-1-496D92?style=flat-square)](docs/contract.md)
[![Development build](https://img.shields.io/badge/Development-0.1.0.dev1-34556E?style=flat-square)](CHANGELOG.md)

![GridForge for Space Engineers 2. Isometric cutaway of a control room between a parked vehicle and a landing pad.](docs/media/gridforge.svg)

Design **Space Engineers 2** stations, vehicles and equipment in Python or JSON. Check whether a player can reach a control panel, change a battery or drive out of a bay. Inspect the layout offline and export C# builders that run inside your mod.

[First project](#build-your-first-project) · [Mod integration](docs/integration.md) · [Agent skill](skills/gridforge/SKILL.md) · [Verification](docs/evidence.md) · [Roadmap](ROADMAP.md)

## Choose a starting point

| I want to… | Start here |
| --- | --- |
| Generate a site with a parked vehicle | [Seeded layouts and component options](docs/components.md) |
| Place each block myself | [Python example](#author-a-plan-in-python) and [Threshold, a powered doorway](examples/threshold.py) |
| Give an agent a design brief and review its changes | [Agent workflow](#work-with-an-agent) and [JSON contract](docs/contract.md) |
| Inspect an obstruction from several angles | [Interactive preview, cutaways and source rows](docs/preview.md) |
| Check a route, vehicle clearance or power loss | [Engineering checks and assumptions](docs/engineering.md) |
| Add generated grids to a scripted mod | [Integration guide](docs/integration.md) and [native checks](docs/native.md) |

## Install from source

Use Python 3.10 or later. Run these commands in PowerShell from the checkout. The installed package has no third-party runtime dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
python -I -m unittest discover -s tests
gridforge poses
```

The tests use synthetic data. You can list the 24 rotations and available paints with `gridforge poses` or inspect the format with `gridforge schema` before setting up SE2.

**For real layouts**, [build a local catalogue](docs/native.md#catalogue) from your own game installation. On first use, run the [native batch](docs/native.md#run-a-native-batch-from-a-clean-checkout) once. Reuse its catalogue for offline design work. Keep it outside version control. The examples below assume you saved it as `local/catalog.json`. Set `GRIDFORGE_CATALOG` once per shell or use `gridforge --catalog <path> <command>`.

## Build your first project

Generate the site shown above. Choose a fresh output filename for each design. Keep the seed, catalogue, Python version and GridForge version fixed to reproduce the layout.

```powershell
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
gridforge generate Plant local/plant.json --seed 23
gridforge analyze local/plant.json --isolated
gridforge preview local/plant.json --output local/views --cut 14
```

Open **`local/views/preview.html`** in a browser. Drag to orbit, scroll to zoom and lower the cut plane to look inside. Pick a block to find its original row in the plan. Follow the route from the door to the controls, storage and exit. The preview folder also contains four SVG drawings and a JSON index.

On the reference catalogue this example has **198 blocks on two independent grids**. The isolation check rejects face contact between the vehicle and the site. Once the checks pass, export both grids together.

```powershell
gridforge export local/plant.json --mounts --isolated --namespace Example.Construction
```

| Generated file | What goes into your mod |
| --- | --- |
| `generated/Forge.cs` | Shared C# runtime, included once for the namespace |
| `generated/Layout_Plant.cs` | Placement instructions and the `Spawn_Plant` method |

Include both files in the same simulation assembly. Your server code chooses a safe transform and queues `Example.Construction.Forge.Spawn_Plant(host, position, forward, up)` once. Track the returned entities so loading a save does not spawn duplicates. [Follow the integration guide](docs/integration.md) for the host lifecycle.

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

For a larger example, inspect [Threshold](examples/threshold.py) to see how a battery, lights and door controls fit around a passage. Keep separate output directories for different namespaces.

## Work with an agent

Give the agent the [GridForge skill](skills/gridforge/SKILL.md), your catalogue path and a task a player should be able to complete. Ask it to return the plan, diagnostics and preview together. For example, try this brief.

> Design a service bay where a mechanic can reach the battery with the vehicle parked. Show the maintenance route, check the exit clearance and identify anything that still needs a game trial.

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

## Verification and development

**Development build 0.1.0.dev1** · Windows retail 4.1.1.97 · [Threshold passed the native power cycle and reload check](docs/evidence.md#native-threshold-on-windows-retail-41197).

GridForge models occupied boxes and available mount data. A doorway, vehicle envelope or electrical load needs explicit assumptions. Confirm physical attachment, traversal, power, suspension and same-version persistence in SE2. Finish implementation and pass the offline suite before batching native checks. See [recorded evidence](docs/evidence.md) for the scope of each result.

[Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Blueprint feasibility](docs/blueprints.md) · [Distribution status](docs/distribution.md)
