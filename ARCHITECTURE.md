# From blocks to simulation entities

| Component | Input and output | Responsibility |
| --- | --- | --- |
| `tools/probes/Catalog.cs` | Native prefab definitions → local log | Read inclusive pivot bounds and mount group directions |
| `mods.py`, `_profile.py` | Steam and local projects → private profile | Resolve dependencies, definition references, generated geometry, overrides and optional probe data |
| `_mod_mesh.py`, `bridge/` | Compiled content → temporary mesh data | Read static LOD 0 from registered resources with installed libraries |
| `src/gridforge/catalog.py` | Log plus Armors and Blocks server definitions → JSON | Join by prefab GUID and retain relative filenames |
| `plan.py` | Catalogue and ordered placements → occupied cells | Rotate about pivots, reject overlaps, join face-adjacent boxes |
| `_prefabs.py`, `_outfit.py`, `_toolbar.py`, `_assembly.py`, `_joints.py` | Plans and optional configuration → equipment and connected roots | Resolve installed defaults, check device types and stack limits, align joint pivots and assign bundle references |
| `_categories.py`, `_groups.py`, `_equipment.py` | Equipment → terminal groups and private reports | Share family labels across exports, reuse entity aliases and bind custom item JSON to the binary grid |
| `bridge/`, `blueprint.py`, `blueprint_write.py` | Local archives ↔ native scenes | Isolate engine libraries, join composite identities, render full transforms, stage verified payloads |
| `_edit*.py` | Native import + patch → staged copy | Resolve original addresses, preserve child keys, rebuild aliases, reuse untouched native components and verify the edited archive |
| `motion.py`, `_sweep.py`, `_colliders.py`, `_dynamics.py`, `_loads.py`, `_motion_view.py` | Native import + timing and load assumptions → local replay | Solve joint frames, bound swept convex travel, estimate inertia and elastic reactions, check sampled deflections |
| `_prefabs.py` | Matching game and SDK definitions → component defaults and snapshot rows | Follow SDK inheritance, apply keyed changes, resolve the pivot block definition and sum PCU ratings |
| `patterns.py` and `vehicle.py` | Plan and dimensions → more placements | Reuse the same checked placement path |
| `comparison.py` | Plans → silhouettes and visible paint counts | Compare solid projections independently of the engineering verdict |
| `systems.py` and `operations.py` | Local SDK and timed profiles → equipment, reserves and cardinal visibility | Resolve inherited ratings, debit stock and identify obstructions |
| `mobility.py` | Selected root, SDK ratings and operating assumptions → acceleration, braking and power report | Check propulsion, swept travel and counterexamples without modifying the plan |
| `_sdk.py`, `render.py` and `_shading.py` | Private SDK, catalogue and plans → local PNGs | Resolve visual assets, instance posed geometry and shade offscreen without changing occupancy |
| `_library.py`, `_viewer_link.py` | Design folders and optional launch URL → viewer inputs | Identify plans and native folders, skip private import copies and launch fixed inputs from a time-limited loopback link |
| `viewer.py`, `_viewport.py` | Plans, imported JSON or trusted blueprint folders → local GLFW window | Share SDK uploads and shading with PNGs, retain the previous scene, redraw on input and resize only the frame targets |
| `export.py` | Plans → partial class and packaged runtime | Validate roots, emit in caller order and set the namespace |
| `runtime/Forge.cs` inside the package | Session, world transform and block calls → native entity | Resolve server prefabs, paint, set progress and build one root |
| `tools/Compiler` | Local game assemblies and C# directory → diagnostics | Run the installed parser, generators and analyzers in a separate process |

The wheel carries C# source as package data. Only exported C# belongs in a consuming mod. The catalogue, probes, compiler and test driver stay separate.

## Coordinates

Catalogue entries map the exact server filename stem to `prefab` (GUID), `min` (signed pivot offset), `size` (positive cell counts), `faces` (local direction names) and optional `source`. Inclusive size is high − low + 1. Local cell centres are spaced 0.25 metres apart. Grid world position and rotation are supplied independently at spawn.

| Pose | Forward | Up |
| --- | --- | --- |
| N | −Z | +Y |
| E | +X | +Y |
| S | +Z | +Y |
| W | −X | +Y |
| D | −Y | −Z |
| U | +Y | +Z |
| R | −Z | +X |
| L | −Z | −X |

For each output axis select the corresponding input axis. If its inclusive interval is [m, m+n−1], the rotated minimum is m for a positive axis and 1−m−n for a negative axis. Subtract that minimum from the requested lower cell to obtain the native pivot. The orientation test independently reconstructs right as forward cross up and transforms every corner of an asymmetric block.

`parts` stores placements in insertion order. `cells` maps a tuple to its part index. `progress` stores incomplete indices. Treat these and the loaded catalogue as read-only. A rejected `put` leaves state intact. Compound helpers may have placed earlier blocks before a failure, so rebuild from the input after editing. A disjoint-set pass joins placements by probing positive exterior faces. Each box is internally connected. Edge and corner contact leave components separate. Occupancy memory scales with total box volume.

The eight aliases above retain their original meaning. The other sixteen rotations use Forward_Up direction pairs such as `Right_Down`. Enumerate the exact keys using `gridforge poses`. The generator keeps only signed permutations with determinant +1. Opposing mount directions use the same signed axes as pivots. Per-face patches, when available, are arrays of pivot-relative integer cell triples under `mounts`. A contact can be blocked, possible or geometrically confirmed. Incomplete construction keeps compatible contacts uncertain.

## Editor and analysis pipeline

[Schemas 1 and 2](docs/contract.md) bridges the library, agent commands and [procedural components](docs/components.md). The [engineering model](docs/engineering.md) evaluates declared openings and clearance volumes without changing plan geometry. [Preview](docs/preview.md) can retain collisions in separate diagnostic roots and maps them back to input rows. The host can copy the package runtime into its simulation assembly and inject individual methods with `from gridforge.export import method, runtime_source`. The shared runtime supports late placement through `SpawnAt`.

## Reuse and export

`gridforge.patterns` supplies plinth, step, bollard, rail, foundation and room. Foundation adds slabs under existing Y = −1 deck panels. Rail repeats along Z (N) or X (E). Room assumes 10-cell bays, floor below Y = 0, absolute entrance and rear exit X positions aligned to bays, window X positions, space for exterior controls and a front overhang. Its original Red and Amber presets change control placement or trim. Verify the surrounding deck and approach separately.

`gridforge.vehicle.axle(plan, x, y, z)` mirrors a pair of wheel modules about a 10-cell-wide chassis centre line. Use `Plan("Cart", dynamic=True)` and provide a connected chassis. Steering, ownership, parking and docking require host-side work.

For populated plans sharing one integer frame, call `validate_roots([base, cart], isolated=True)` to require a gap. Then call `export("Group", [base, cart], "generated", namespace="Example.Construction")` using functions imported from `gridforge`. Default export allows adjacent roots and rejects shared cells. Roots have unique identifier names. The generated `Forge.Spawn_Group` creates independent builders at a common world transform and returns entities in order. Separate exports allow unrelated world transforms but provide no cross-check between them. Spawning has no rollback if a later build fails.

`plan.source(start=k)` with k greater than zero checks the complete plan and emits only the suffix as an Add method. Call it on a builder already populated with the prefix. Keep the same method out of other partials. Normal export writes the full plan. Use one output folder per namespace and unique names even on case-insensitive disks. Regenerate into a clean folder when updating the runtime.

Paint presets are Coal, Steel, Red, Amber, Oxide, Violet and Chalk. Material variants come from the chosen prefab. No independent material replacement API is implied. Progress is a positive single-precision fraction up to 1. Equal ordered inputs and namespace produce deterministic LF source without timestamps.
