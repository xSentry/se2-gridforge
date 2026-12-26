# Parametric components and seeded layouts

Use the generator when the brief fits a control room between a marked landing pad and a vehicle apron. The result is a starting point for editing. This is a geometry model with declared operating assumptions. No native power, stair, wheel or traversal trial has been performed for generated designs.

## Generate a project

Set `GRIDFORGE_SDK` to the installed Mod SDK root. Use a matching local catalogue with source paths. The room has two side-by-side stores with facing large ports. The rover feeds its cockpit from the cargo row and carries the battery aft. Both networks are checked independently. The older layout placed a battery between the cockpit and cargo. Regenerating a seed changes placement indices, so review scenario references. Save this options object in `local/options.json`.

```json
{"bays": 4, "depth": 3, "pad": 5, "axles": 2, "paint": "Amber"}
```

```powershell
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
gridforge generate Plant local/plant.json --seed 7 --options local/options.json
gridforge analyze local/plant.json --isolated
gridforge preview local/plant.json --cut 8 --output local/plant-view
gridforge export local/plant.json --namespace Example.Construction --output local/plant-cs
```

Choose a fresh project filename for regeneration. Hold generator version, Python version, catalogue, parameters and seed fixed for reproducibility. Keep the emitted project if exact geometry matters across upgrades. The local random stream varies door positions, service side and accent. An explicit paint overrides the accent without changing coordinates. Some seeds can produce identical layouts.

| Parameter | Default | Supported values |
| --- | --- | --- |
| `bays` | 4 | 3–10 facade bays of 2.5 m each |
| `depth` | 3 | 3–10 interior bays |
| `pad` | 5 | 3–10 tiles per side. The clear square excludes four cells on each edge |
| `axles` | 2 | 0 omits the garage and rover. 2 and 3 include a separate dynamic root |
| `paint` | seeded | A runtime paint from `gridforge poses` |
| `ratings` | omitted | Map of exact block keys to one assumed supply or load each |

For example, `{"Battery150":{"supply":100},"InteriorLight50":{"load":1}}` is a synthetic ratings map. These numbers illustrate input units only. Declare all relevant consumers and producers using compatible units before interpreting the sums. Each matching placement is counted once per root. Omitting ratings skips the power budget. Battery placement by itself proves no available wattage or charge.

## Work from the route

X increases towards the pad. Approach from −Z across the apron and enter the glazed facade. The player route explicitly visits the door aperture, operator panel, battery and cargo service positions and the rear door. Side routes connect the front approach to the pad, cab and tailgate. Inspect them with [engineering checks](engineering.md). A closed door test should block the declared route even when a path exists around the exterior.

```python
from gridforge.components import industrial
from gridforge.engineering import analyze

plans, checks = industrial("Plant", seed=7, axles=3)
result = analyze(plans, checks)
assert result["ok"], result["issues"]
checks["doors"][0]["open"] = False
assert not analyze(plans, checks)["ok"]
```

Coordinates refer to 25 cm cells. The walking envelope is three cells square and eight tall. Declared open doors reserve four cells of clear width. The pad reserves a ten-metre vertical approach. The rover envelope includes lateral allowance for wheels, a three-cell suspension gap beneath the chassis and a straight 7.5 m departure. Confirm the true door opening, wheel travel, landing craft footprint, terrain transition, brakes and character eye line separately. Host code must handle parking brake, ownership, charging, LCD data, controls and saved identity.

## Reuse the pieces

Import the following functions from `gridforge.components`. Each mutates the supplied plan through checked placements. Rebuild a fresh plan after a failed compound operation. Constraint errors identify invalid dimensions and the affected coordinates. Preserve local placement order when editing the returned door and power references.

| Function | Frame and return value |
| --- | --- |
| `bay(plan, x, y, z, finish="wall", rear=False)` | Z marks the interior boundary. The panel projects towards −Z unless rear is true. Choose wall, window or door. Doors return a declared aperture |
| `service_core(plan, x, y, z, bays=4, depth=3, entrance=1, exit_bay=1, mirrored=False)` | Interior floor starts at the given cell. Provide deck at Y−1 extending a full tile around the footprint. Door indices are zero-based interior bays. Returns checks for doors, routes and service areas |
| `stairs(plan, x, y, z, width=1)` | One to eight adjacent flights rising towards +Z. Tie the landing to a roof at Y+10 and supply the lower deck. Returns clearance beside the rail. The stair prefab is treated as solid, so no claim is made for pathfinding on its steps |
| `landing_pad(plan, x, y, z, tiles=5)` | Creates the deck at Y−1 plus four marker lights. Returns clearance |
| `chassis(plan, x, y, z, axles=2)` | Dynamic plan. X is the centre line, Y the frame bottom, Z the nose. Returns frame length in cells |
| `rover(plan, x, y, z, axles=2)` | Same frame with cockpit, battery, cargo, gyros and paired headlights. Returns frame length |
| `parking(plan, x, y, z, axles=2, travel=30)` | Y is the first free cell above the deck. Places the rover, then returns a −Z sweep for 1–200 cells |

All component options after Z are keyword-only. The Python generator returns plans in static-site then vehicle order plus a JSON-compatible engineering specification. Validate independently after edits. Retain the generated part indices when reporting a blocked cell.
