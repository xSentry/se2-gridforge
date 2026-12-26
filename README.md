# GridForge

[![Space Engineers 2](https://img.shields.io/badge/Space_Engineers_2-Grid_authoring-E5B64C?style=flat-square)](https://store.steampowered.com/app/1133870/Space_Engineers_2/)
[![Python 3.10 or later](https://img.shields.io/badge/Python-3.10%2B-496D92?style=flat-square&logo=python&logoColor=white)](#install-from-source)
[![Authoring contract 1](https://img.shields.io/badge/JSON_schema-1-496D92?style=flat-square)](docs/contract.md)
[![Development build](https://img.shields.io/badge/Development-0.1.0.dev1-34556E?style=flat-square)](CHANGELOG.md)

![GridForge for Space Engineers 2. Isometric cutaway of a control room between a parked vehicle and a landing pad.](docs/media/gridforge.svg)

Give a coding agent a building brief. GridForge lets it compare silhouettes, render **Space Engineers 2** blocks from the local Mod SDK, inspect a cutaway and revise the design **without launching the game**. The same tools work from Python or the command line.

[Design guide and Workshop studies](docs/design.md) · [Set up the optional SDK renderer](docs/render.md) · [Check flight and driving](docs/mobility.md) · [Trace supplies and test docking](docs/engineering.md#trace-supplies-before-adding-the-shell)

[Agent setup](#work-with-an-agent) · [First project](#build-your-first-project) · [Mod integration](docs/integration.md) · [Verification](docs/evidence.md) · [Roadmap](ROADMAP.md)

## Work with an agent

**1. Set up once.** Keep a GridForge checkout beside your mod. Use Python 3.10+ and a private catalogue for your game build. If you have no catalogue yet, [collect it once from SE2](docs/native.md#run-a-native-batch-from-a-clean-checkout). Run this in PowerShell from the **mod folder**.

```powershell
$catalog = Read-Host 'Full path to catalog.json'
$sdk = Read-Host 'Full path to the matching Mod SDK'
python ..\se2-gridforge\tools\setup_agent.py . --live --catalog $catalog --sdk $sdk
.\.gridforge\gridforge.cmd query SlidingDoor
```

Live setup reads the sibling checkout, guides, examples and skill on each new invocation. Keep project-specific plans and the catalogue in the mod. Omit `--live` to install a private snapshot instead.

The SDK is required for conveyor checks, including validation and export of plans with logistics devices. Geometry-only drafts and previews can omit it. For textured renders, install the [render extra](docs/render.md) in the environment used for setup. The standard setup includes silhouette comparison, the design guide and occupied-volume previews.

**2. Open the mod folder in your coding agent.** Start a fresh session so agents with project skill discovery can find GridForge. The first line below also works for agents that need an explicit file path. [Setup details and troubleshooting](docs/integration.md#agent-setup)

```text
Read .agents/skills/gridforge/SKILL.md and use GridForge from the mod root.
Build a freight checkpoint with a public loading bay, a restricted control
room and a parked utility vehicle. Keep the vehicle clear of the entrance.
Compare three distinct silhouettes with the same payload and routes.
Trace every connector, machine and refill point to storage or gas supply.
Inspect the network alone and break a branch in a copy. Check the truck
with the wheels turned both ways under compression.
Budget the plant through a calm night and the loaded truck through its return.
Run operate and validate with --require-operations on the completed plan.
Repeat the drive estimate with low traction.
Develop the strongest one and explain its trade-off. Show the approach
at eye height and the weakest view before and after revision. Use the SDK
renderer when available. Check walking, battery access and vehicle exit.
Inspect the images and fix problems until the checks pass. Return the plan,
preview, report and staged C# files. List anything that needs an SE2 trial.
Keep this pass offline.
```

**3. Review the result.** Open the comparison PNG, the renderer's eight-view `sheet.png` and the separate inspection folder's four-view `sheet.png`. Use `preview.html` to orbit and select occupied boxes. Ask for changes in the same conversation.

```text
Keep the public entrance and vehicle in place. Move the battery to the
service side. Show the approach and a cutaway before and after the edit.
Check that a mechanic can reach the battery with the truck parked.
```

**4. Rehearse a shift offline.** Give the agent the following request once the layout is usable.

```text
Add a gate attendant and a porter to the plan as an NPC scenario.
Give them separate work routes and a home post. Interrupt the attendant
with an alarm halfway through the job. Verify they return to finish it.
Test an obstructed doorway and a casualty as counterexamples. Run
gridforge npc with --replay shift.html. Show me the timeline and conflicts.
```

Scrub the timeline offline in **shift.html**. [Try the worked example](docs/npc.md) · [Example shift](examples/shift.json). This checks planned movement, roles and timing. Your mod supplies native AI, inventory actions and spawning.

The editable blueprint is **GridForge JSON**. Your agent can also write Python layouts and export C# builders for a scripted encounter. GridForge has [no native blueprint importer or writer](docs/blueprints.md). Inspection shows occupied volumes. SDK rendering uses local meshes and textures with approximate shading. Verify the final appearance, interaction and physics in SE2. Your mod controls NPCs, objectives and persistence.

## Choose a starting point

| I want to… | Start here |
| --- | --- |
| Verify cargo, gas and production lines | [Brindle with receiving stand](examples/brindle.py) and [conveyor and berth checks](docs/engineering.md) |
| Build a ship, rover or station | [Design studies](docs/design.md#run-the-studies), [Dart rescue cutter](examples/dart.py), [Marmot tender](examples/marmot.py), [Meridian exchange](examples/beacon.py) |
| Check production shifts, fuel, lift through changing air and weapon coverage | [Operating profiles and examples](docs/operations.md) |
| Estimate loaded braking, thrust, traction and power | [Offline mobility checks](docs/mobility.md) and [wheel and door poses](docs/render.md#inspect-a-change-of-state) |
| Find steps and gaps in the actual mesh before painting | [Outline and clay views](docs/render.md#separate-shape-from-paint) and [contour exercises](docs/design.md#remove-unintended-steps) |
| See the actual cockpit, slopes, wheels and paint | [Studio renders and eye-level cameras](docs/render.md) |
| Generate a site with a parked vehicle | [Seeded layouts and component options](docs/components.md) |
| Place each block myself | [Python example](#author-a-plan-in-python) and [Threshold, a powered doorway](examples/threshold.py) |
| Give an agent a design brief and review its changes | [Agent workflow](#work-with-an-agent) and [JSON contract](docs/contract.md) |
| Inspect an obstruction from several angles | [Interactive preview, cutaways and source rows](docs/preview.md) |
| Check a route, vehicle clearance or power loss | [Engineering checks and assumptions](docs/engineering.md) |
| Add generated grids to a scripted mod | [Integration guide](docs/integration.md) and [native checks](docs/native.md) |

## Install from source

Use Python 3.10 or later. If you prefer the CLI or Python API, run these commands in PowerShell from the GridForge checkout. The installed package has no third-party runtime dependencies.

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

## Verification and development

[Native trials](docs/evidence.md#walking-driving-and-crew) cover walking through a powered door, a worker reaching a post and returning, cargo access, all twelve lights, a physical grid split and an occupied rover driving out and reversing back. The tests used a disposable world. [Playtest compatibility](docs/native.md#host-supplied-builders) is limited to filling host-provided builders.

**Development build 0.1.0.dev1** · Windows retail 4.1.1.97 · [Threshold passed the native power cycle and reload check](docs/evidence.md#native-threshold-on-windows-retail-41197).

GridForge models occupied boxes and available mount data. A doorway, vehicle envelope or electrical load needs explicit assumptions. Confirm physical attachment, traversal, power, suspension and same-version persistence in SE2. Finish implementation and pass the offline suite before batching native checks. See [recorded evidence](docs/evidence.md) for the scope of each result.

[Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Blueprint feasibility](docs/blueprints.md) · [Distribution status](docs/distribution.md)
