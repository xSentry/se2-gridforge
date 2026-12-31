# Offline SE2 blueprints

Use the installed CLI on Windows with PowerShell 7, a trusted SE2 installation, the matching .NET desktop SDK and a local catalogue. The bridge compiles a private helper in a temporary directory. It never starts SE2 or downloads definitions. Use only trusted inputs. Native deserialization runs with your account's permissions. Keep native copies, metadata and renders private.

For installed Workshop or local blocks, first [build a mod profile](mods.md). Use schema 2, the matching catalogue and the accompanying mod manifest throughout creation, import, editing and review. For a structural test in SE2, use the [guarded standalone paste](native.md#blueprint-paste) on a trusted single-grid export.

## Import and inspect

Set `$game` to the installation root containing Game2, `$folder` to one blueprint directory and `$sdk` to the Mod SDK root. Set `GRIDFORGE_CATALOG` to the matching snapshot for the render and plan commands. Use new output paths.

```powershell
gridforge blueprint list
gridforge blueprint list $workshopDirectory
gridforge blueprint catalog --game $game
gridforge blueprint import $folder --game $game --output local/ship
gridforge render local/ship/blueprint.json --sdk $sdk --output local/views
gridforge render local/ship/blueprint.json --sdk $sdk --align 0 7 --output local/seat
```

For interactive inspection, run `gridforge view local/ship/blueprint.json --sdk $sdk --detach` or open a trusted folder directly with `gridforge view $folder --game $game --sdk $sdk`. See [3D controls](render.md#explore-in-3d).

Default discovery covers local libraries and Steam UGC caches in both roaming profiles. Use a Workshop content directory for other downloads. Check copies separately if the counts disagree. The importer accepts either a binary grid with its snapshot or a legacy grid.json. It rejects ambiguous folders. The output includes the original payloads in `native/` and an editable `blueprint.json`. Its report includes declared and observed counts, pose frequencies, unresolved identities and conversion issues.

Each grid has a world transform. Each block has a local pivot in metres (`p`), XYZW quaternion (`q`), `hsv` with alpha, original packed colour, construction progress and composite ID. Cardinal blocks with known bounds also have a GridForge pose and minimum cell. Rendering uses the original transforms and HSV values directly. Use `--align GRID BLOCK` with zero-based indices to frame a cockpit upright. Compare the sheet against the original icon. Motion, light state, detailed materials and incomplete construction are approximate. Unknown blocks appear as magenta diamonds at their pivots, which may be occluded.

## Catalogue and version handling

Repeat `--game` to select the oldest supplied build at least as recent as the metadata. Without metadata, select the intended installation explicitly. Each import checks the standalone cache identity against the simulation DLL, server definitions, version and available Steam build ID. It rechecks the identity before finishing. A trusted external same-build snapshot can be passed via `--catalog` before `blueprint`. Its provenance is weaker than a matching cache. `--preview` allows a different catalogue build for viewing when the indexed prefab identities still match. This cannot establish unchanged bounds.

`blueprint catalog` reports changed catalogue entries and server files outside the catalogue. Those include subparts. A server file alone does not establish a placeable block. If an unknown ID has candidate server files, verify the bounds with a matching [completed probe](native.md) and reimport. If no source matches, retain the native payload and look for the original version or mod. Do not assign another block by similarity. An offline run cannot refresh engine-only bounds without an existing extraction. The regular setup path can refresh them only when a game launch is allowed.

## Create a ship from scratch

Start with a [schema 1 plan](contract.md) with connected, fully built blocks within each root. Set `dynamic` to true for a ship. Supply a matching retail catalogue, game installation and Mod SDK. Run from the installed CLI. None of the following commands reads a blueprint library or starts the game.

```powershell
gridforge validate local/ship.json --sdk $sdk --mounts --require-operations
gridforge blueprint create local/ship.json --game $game --sdk $sdk --output local/new-ship
gridforge blueprint import local/new-ship --game $game --output local/reopened
gridforge render local/reopened/blueprint.json --sdk $sdk --output local/review
```

The first command checks an embedded [operations profile](operations.md). The writer itself checks geometry and serialization. A successful export alone says nothing about thrust, charge or power balance. Use `--no-thumbnail` on create to run without the optional rendering dependencies. Alternatively, set `GRIDFORGE_SDK` and omit `--sdk` to use the SDK only for definitions.

The writer resolves the grid prefab and each placed block from the installation. SDK partial definitions identify the base prefabs. Component keys identify inherited defaults and overrides even where the component order changes. Each instance gets independent equipment data. The writer applies the plan's transforms and colours, sets completed construction and produces a matching component snapshot. Block PCU values come from the corresponding installed block definition or its parent. The new folder contains grid.json.vrb, snapshot.vrb, .container-info and an optional icon.png.

The optional legacy `--template` mode is restricted to one plain structural grid. Incomplete builds remain unsupported.

## Configure devices, cargo and joints

Keep a separate JSON file beside the plan. Omit it for a single grid with installed equipment defaults. A configuration applies only to template-free creation. Operations profiles remain independent estimates. Include cargo mass and auxiliary demand in those estimates yourself.

```powershell
gridforge blueprint items --game $game --sdk $sdk
gridforge blueprint create local/ship.json --config local/outfit.json --game $game --sdk $sdk --output local/equipped
```

This example assumes the first root is named `Hull` and begins with a cockpit, cargo container and piston. A dynamic root named `Mast` starts with the matching piston head and a light. Every reference uses the exact root name and a zero-based index in its blocks array. Check the indices again after reordering blocks.

```json
{
  "devices": [
    {"block":["Hull",0],"kind":"Cockpit150","settings":{"name":"Pilot","target_based_gyro":true}},
    {"block":["Hull",1],"kind":"CargoContainer150","inventory":[{"item":"ComponentSteelPlate","amount":8}]},
    {"block":["Mast",1],"kind":"LightPanel50","settings":{"enabled":true,"brightness":75,"color":[1,0.5,0.125]}}
  ],
  "links": [
    {"base":["Hull",2],"head":["Mast",0],"extension":0.5,"velocity":0}
  ]
}
```

Use one device entry per block. The required `kind` guards against selecting a different block type. Unspecified fields retain installed defaults.

| Setting | Accepted input |
| --- | --- |
| `name`, `show_on_hud` | Printable name up to 128 characters and a boolean on functional or powered blocks |
| `enabled` | Boolean on powered blocks |
| `target_based_gyro`, `stall_warning` | Cockpit booleans |
| `brightness`, `color`, `cockpit_control` | Light brightness 0–100, RGB channels 0–1, boolean on lights with cockpit switching |
| `override_power` | Thruster value 0–1 |
| `fill_ratio` | Fraction 0–1 on the prefab's existing resource cell, including batteries |

### Terminal groups

New template-free blueprints and generated spawn scripts automatically create K-menu groups per root. The [category list](../src/gridforge/_categories.py) combines size variants and propulsion types. For example, ion, atmospheric and hydrogen thrusters belong to **Thrusters**. Gatling cannons and turrets belong to **Gatlings**. Oxygen and hydrogen tanks have separate groups. Recognized equipment gets a group even when only one block is present. Structural blocks, mechanical heads and unclassified kinds stay ungrouped. Existing imports and repaints retain their original groups.

Use `--no-auto-groups` on `blueprint create` or `export` to disable generated groups. The Python script exporter accepts `auto_groups=False`. A builder-only host has a [post-build grouping step](native.md). For native creation you can also set `"auto_groups": false` in the configuration file. Explicit groups are still written.

In this example, the cockpit is block 0 and four thrusters are blocks 1 through 4. The first toolbar slot targets a subgroup. The second targets a generated tank group on a linked grid.

```json
{
  "groups": [
    {"root":"Hull","name":"Drives","subgroups":[
      {"name":"Port","blocks":[1,2]},
      {"name":"Starboard","blocks":[3,4],"show_in_terminal":false}
    ]}
  ],
  "devices": [
    {"block":["Hull",0],"kind":"Cockpit150","toolbar":[
      {"page":1,"slot":1,"target":{"root":"Hull","group":["Drives","Port"]},"action":"toggle"},
      {"page":1,"slot":2,"target":{"root":"Pod","group":"Hydrogen Tanks"},"action":"charge"}
    ]}
  ]
}
```

Block indices start at zero on the named root. Each block can belong directly to one group. Put related groups under a parent to share actions. Sibling names must be unique ignoring case. Every group must contain equipment directly or through its children. Terminal visibility defaults to true. Explicit membership takes priority. If an explicit name matches a generated group, remaining blocks go into a separate group prefixed with `Other `.

Target paths run from parent to child with exact spelling. Every member must support the same command. A toolbar on any root can target a group on another root. A single group's members must share a root.

To inspect the stored result, run `gridforge blueprint import <folder> --game $game --equipment --output local/review`. The private `equipment.json` report lists grid names, group paths and direct members, occupied toolbar slots with native references and actions, and inventory stacks. Grid and block indices start at zero. An unresolved member appears as null.

### Toolbar slots

Add a `toolbar` array to a device with an installed toolbar, such as a cockpit or timer. This entry binds a light on another grid and reverses the piston on the main grid.

```json
{
  "block": ["Hull",0],
  "kind": "Cockpit150",
  "toolbar": [
    {"page":1,"slot":1,"target":["Mast",1],"action":"toggle"},
    {"page":1,"slot":2,"target":["Hull",2],"action":"reverse"}
  ]
}
```

Page and slot numbers start at **1**. The target block index starts at **0**. The writer checks installed page sizes, rejects occupied slots and resolves targets by their grid and block references. It uses installed icons and the configured name or block kind. Review targets after reordering the plan.

| Target | Actions |
| --- | --- |
| Resource tank or battery | `auto`, `charge`, `discharge` |
| Powered block | `toggle`, `on`, `off` |
| Piston, rotor or hinge | `reverse` |
| Door | `open`, `close` |
| Timer | `trigger`, `start`, `pause`, `reset`, `restart` |
| Connector | `connect`, `disconnect` |
| Magnetic block | `lock`, `unlock` |

Ownership and arbitrary native type injection remain unsupported.

### Stock and special items

Use exact names from `blueprint items`. Supply positive integer counts of distinct plain stackable components or ammunition. The writer checks installed mass and stack limits. It accepts empty unrestricted cargo containers and empty item inventories with explicit matching allowlists. It rejects ambiguous names, unsupported filters and volume limits.

Special items require an unrestricted cargo container. Add a separate entry with `amount` 1 for each instance, even for identical item types. The item list reports the supported metadata field and maximum for each special item. For example, a cargo device can contain this array.

```json
[
  {"item":"ComponentPowerCell","amount":1,"metadata":{"fill_ratio":0.75}},
  {"item":"ComponentPowerCell","amount":1,"metadata":{"fill_ratio":0.25}},
  {"item":"WeaponRifle","amount":1,"metadata":{"ammo":19}}
]
```

Power cells and modules take a fraction from 0 to 1. Pistols, rifles and handheld rocket launchers take an integer from zero through the installed server prefab's initial ammunition count. The projectile comes from the same prefab.

### Custom item metadata

For a complete native record, use the `native` example from `blueprint items` in place of the shorthand `metadata` object. The example uses the maximum value. Change `FillRatio` or `Ammo` as appropriate. The type and projectile must match the installed item. The retail libraries inspected expose two concrete item metadata types, for resource containers and guns.

For arbitrary JSON, use `custom` on any supported stack. Both forms can coexist.

```json
{"item":"ComponentPowerCell","amount":1,"metadata":{"fill_ratio":0.75},
 "custom":{"locker":"Port","service":{"cycles":4,"last":null},"tags":["reserve"]}}
```

GridForge stores `custom` in `gridforge-items.json` alongside the native files. Keep this companion with the blueprint for offline work. SE2 does not consume these annotations. They are tied to the exact binary grid by SHA-256 and addressed by grid, block and stack. Import automatically produces the equipment report when a companion is present. Repainting preserves the annotations and updates the binding. A mismatched companion fails import. If SE2 or another tool rewrites the binary, retain the original files together and review the new inventory before reapplying annotations.

## Design a moving assembly

When the [design comparison](design.md#compare-fixed-and-moving-prototypes) calls for motion, keep its baseline and build the alternative in a separate revision. Use the examples below to learn the joint setup. Replace their fixtures with the actual host structure and payload before comparing designs.

Choose the [working states and axes](design.md#choose-what-moves) first. Sketch the chain from the supporting grid to the tool. Write down what each joint carries, which way its axis points, its parked and working values and what must remain clear. A lift needs a landing clear at both ends. A rotating boom needs clearance at the counterweight as well as the tip. Test a chain in the order the operator will use it.

1. **Build the smallest working section.** Include the actual base, matching head, payload, neighbouring hull, stops and any moving cables or guards. Query the active catalogue for exact names, mounts and poses. Allow room to replace the motor. Choose which parts travel with the head. Check reach and repair access with the load in place.
2. **Separate the frames.** Put the main grid first and each moving grid in its own dynamic root. A child can carry the next base. Use [links](#joint-starting-positions) to join roots in template-free native creation. A plain plan render, comparison, validation or mobility check sees the root coordinates without the joint transforms. Validate each local root separately. Review the assembled geometry on the reimport. Independent spawned roots alone do not create mechanical links.
3. **Design the controls.** Place a working station outside the sweep. Give operators a view of the moving end, a reachable return command and a plan for a jam or power loss. Check the installed velocity, direction, force and limits. [Toolbar reverse](#toolbar-slots) changes direction. It cannot define an endpoint, start a zero-speed drive or coordinate several motors by itself. Identify any required sequencing or interlock separately. Verify the saved references and settings. Check each grid's supplies and flag unverified power and material transfer across joints.
4. **Exercise the assembled device.** Reimport with equipment. Start the first motion track at the saved value of each axis. Sweep out and back with real surroundings and plausible load. Check the closest intermediate pose, an interrupted return and an adverse combination such as rotating before retracting. Test mismatched timing on shared supports. Inspect speed, contacts, unresolved intervals, available power, load balance and drive limits. A missing SDK collider leaves a coverage gap. Record any box fallback and keep the affected clearance open.
5. **Compare against the baseline.** Render the fixed version and reimported parked and deployed copies from the same operator and exterior views. Record the original failed check alongside its result on the alternative. A clear joint sweep alone cannot establish reach, walking, load transfer or control access. A prescribed stop partway through a simulation checks geometry only. Actual behaviour after losing power needs separate evidence. Inspect how the mount transfers load into the frame and how the parked assembly fits the silhouette. Test the first command from the saved state. Reversing a zero-speed drive cannot start it.
6. **Repeat on the finished build.** Include the full moving mass in vehicle estimates and check exhaust, landing, access and line of sight again. Keep the plan, configuration, scenario and reports together. Distinguish the saved starting state, simulated motion and live operation.

Check the handoff from the operator to the machine. Match the reachable control to the reimported target and action, then compare the saved speed, direction and available travel to the requested movement. A timed simulation can stop between native limits even if a single reverse command cannot. Identify how the player will stop and reset the device. Keep any unsupported control or interlock open. When a collider is missing, rerun with `"collision": "auto"` and inspect the fallback block through its closest approach. Preserve the original coverage failure and the value of `summary.review_required`.

### Try a rotor, piston and hinge together

This four-grid test rig turns, extends and tilts an empty tray, then returns all axes together. Each downstream base rides on the previous head's grid. The fixed deck is a simulation assumption. The battery represents equipment on the parent. The example has no operator station, programmed motion or external load.

Run this Python in a new private directory on the matching vanilla catalogue. It writes three inputs. Keep the block order when reproducing the example.

```python
import json
from pathlib import Path

def block(kind, x, y, z, pose="N"):
    return dict(kind=kind, x=x, y=y, z=z, pose=pose)

def grid(name, *blocks):
    return dict(name=name, dynamic=True, blocks=blocks)

axis = "Right_Backward"
roots = [
    grid("Deck", block("Rotor50", 0, 0, 0), block("Battery50", 0, -2, 0)),
    grid("Turret", block("RotorHead50", 0, 0, 0),
         block("ArmorCubeLight50", 0, 1, 0), block("Piston150", 0, 1, 2, axis)),
    grid("Boom", block("PistonHead150", 0, 0, 0, axis),
         block("Hinge50", 0, 0, 1, axis)),
    grid("Tray", block("HingeHead50", 0, 0, 0, axis),
         *[block("ArmorHalfLight50", x, 1, 2, "U") for x in (-2, 0, 2)]),
]
links = [
    dict(base=["Deck", 0], head=["Turret", 0], angle=0),
    dict(base=["Turret", 2], head=["Boom", 0], extension=0),
    dict(base=["Boom", 1], head=["Tray", 0], angle=90),
]
tracks = [
    dict(base=[0, 0], angle=[0, 60, 60, 0]),
    dict(base=[1, 2], extension=[0, 0, 1, 0]),
    dict(base=[2, 1], angle=[90, 90, 60, 90]),
]
cycle = dict(seconds=18, steps=180, fixed=[0], profile="smooth", tracks=tracks,
             collision="sdk", loads="auto", gravity_m_s2=[0, -1.62, 0])
for name, data in [("plan", dict(schema=1, name="TransferArm", roots=roots)),
                   ("outfit", dict(links=links)), ("cycle", cycle)]:
    Path(name + ".json").write_text(json.dumps(data, indent=2), encoding="utf-8")
```

With the render dependencies installed and the project CLI, catalogue, `$game` and `$sdk` configured, run these steps from the same directory. Check each result before continuing. For the standalone launcher use paths relative to its workspace or absolute paths.

```powershell
foreach ($root in (Get-Content plan.json -Raw | ConvertFrom-Json).roots) {
    $file = "$($root.name).json"
    $root | ConvertTo-Json -Depth 10 | Set-Content $file
    gridforge validate $file --mounts --sdk $sdk
    if ($LASTEXITCODE) { throw "Check $file" }
}
gridforge blueprint create plan.json --config outfit.json --game $game --sdk $sdk --output parked --no-thumbnail
gridforge blueprint import parked --game $game --equipment --output reread
```

Compare all three links in `reread/equipment.json` with the named links above. The motion file uses numeric imported addresses. Here the rotor base is grid 0 block 0, the piston is grid 1 block 2 and the hinge is grid 2 block 1. Confirm these after any edits. To inspect the 12-second pose in SDK meshes, stage a separate copy.

```powershell
gridforge blueprint motion reread/blueprint.json --game $game --sdk $sdk --scenario cycle.json --output travel
@'
{"links":[
  {"base":[0,0],"head":[1,0],"angle":60},
  {"base":[1,2],"head":[2,0],"extension":1},
  {"base":[2,1],"head":[3,0],"angle":60}
]}
'@ | Set-Content deploy.json
gridforge blueprint edit reread/blueprint.json --game $game --sdk $sdk --patch deploy.json --output deployed --no-thumbnail
gridforge blueprint import deployed --game $game --equipment --output open
gridforge render reread/blueprint.json --sdk $sdk --view 90 0 --view 125 23 --output stowed-views
gridforge render open/blueprint.json --sdk $sdk --view 90 0 --view 125 23 --output working-views
```

Inspect the [motion report](#simulate-mechanical-motion) and compare the two sets of renders. Try a slower return, a larger tray or an obstruction near the tip in a new revision. Repeat with the actual payload and mounting structure before applying the mechanism to a design.

### Adapt the test to a hinged ramp

For a two-grid geometry study, use the same `block` and `grid` helpers in a fresh directory. Replace the definitions from `roots` through `tracks` with the following. Keep the cycle and file-writing code, changing the project name to `RampStudy` and the timing to 12 seconds and 120 steps.

```python
def section(name, joint, stations):
    return grid(name, block(joint, 0, 0, 0, axis),
                *[block("ArmorHalfLight50", x, 1, z, "U")
                  for z in stations for x in (-2, 0, 2)])

roots = [section("Hull", "Hinge50", [-2]),
         section("Ramp", "HingeHead50", range(2, 14, 2))]
links = [dict(base=["Hull", 0], head=["Ramp", 0], angle=175)]
tracks = [dict(base=[0, 0], angle=[175, 70, 175])]
```

Use the same workflow with a single deployment patch `{"links":[{"base":[0,0],"head":[1,0],"angle":70}]}`. In this orientation the raised panel is 5° from vertical and the deployed panel slopes down 20° from horizontal. Confirm direction on the actual mount. This fixture has a narrow hinge at the threshold, no terrain and no operator. Inspect the hinge gap, footing and toe height before claiming a continuous walking route.

### Joint starting positions

The first root anchors a new assembly. Model each additional grid in its own local frame, set it to dynamic and connect it to the assembly. Declare each base and head explicitly. The installed base definition must identify that head prefab. Each endpoint can participate in one link. A grid can carry several endpoints, so two supports can drive the same beam and a link can close a loop back to an earlier grid.

GridForge solves positions and rotations in both directions. All paths to a grid must agree within 0.1 mm and about 0.001° of rotation. Conflicting paths stop the write and report the discrepancy. Specify compatible starting positions for every joint. GridForge does not choose free angles or travel distances for you.

Use `vertical_offset` in metres for a supported rotor. Positive values move the head along the base's local up axis, including on an inverted mount. The installed definition supplies the limits. The default on creation is zero. Editing keeps the native value unless you set it, including an explicit zero to reset it. Import with `--equipment` to see the stored offsets in `equipment.json`.

For example, the Port and Starboard grids below support a shared Beam. A third rotor mounted upside down on the Beam links back to Port. This assumes matched mount heights, three compatible rotors and separate heads.

```json
{
  "links": [
    {"base": ["Port", 0], "head": ["Beam", 0], "vertical_offset": 0.09},
    {"base": ["Beam", 1], "head": ["Port", 1], "vertical_offset": 0.09},
    {"base": ["Starboard", 0], "head": ["Beam", 2], "vertical_offset": 0.09}
  ]
}
```

Add `"angle": 32.5` to a rotor or hinge link for a fractional starting angle in degrees. Rotors accept −360 to 360, defaulting to zero. Hinges accept 0 to 180, with 90 straight by default. Pistons accept `extension` in metres in 0.25 m steps, defaulting to zero. Optional `velocity` and `force` use native values bounded by the installed definition.

Creation and editing check the initial pose. Clearance uses oriented catalogue boxes, allows overlap between mating parts and approximates the centre of a bent hinge as rounded. It cannot prove mesh clearance or safe travel. Check the reimported preview. Piston stages use the native extension and measured SDK mesh bounds, sharing travel equally. Reimport older scenes to obtain the extension field. A scene without this field shows retracted pistons.

In-game attachment, toolbar operation, motion, charge, power distribution, item retention and transfer still need live verification. Geometry-only conversion cannot recover this configuration. Keep both authoring files.

## Simulate mechanical motion

Start from an intact binary import with known, on-cell blocks. Read the base addresses in `equipment.json`. Run one scenario per path or timing combination. The command uses the matching local game and SDK definitions and writes a new private report folder. It never writes to the blueprint.

```powershell
gridforge blueprint motion local/original/blueprint.json --game $game --sdk $sdk --scenario local/lift.json --output local/trial
```

For the [three-rotor beam](#joint-starting-positions), save this as `local/lift.json`. It raises all three offsets to 100 mm in two seconds and returns over two seconds. The 900 kg mass and off-centre load are example assumptions.

```json
{
  "seconds": 4,
  "steps": 40,
  "fixed": [0, 2],
  "tracks": [
    {"base": [0, 0], "vertical_offset": [0, 0.1, 0]},
    {"base": [1, 1], "vertical_offset": [0, 0.1, 0]},
    {"base": [2, 0], "vertical_offset": [0, 0.1, 0]}
  ],
  "profile": "smooth",
  "collision": "sdk",
  "supports": "rigid",
  "drives": [
    {"base": [0, 0], "stiffness_n_m": 10000000, "stiffness_nm_rad": 1000000},
    {"base": [1, 1], "stiffness_n_m": 10000000, "stiffness_nm_rad": 1000000},
    {"base": [2, 0], "stiffness_n_m": 20000000, "stiffness_nm_rad": 1000000}
  ],
  "loads": [{"grid": 1, "mass_kg": 900, "center_m": [0.75, 0.625, 0.125]}]
}
```

Open `replay.html` locally to play, scrub, orbit or zoom. The replay shows catalogue boxes and sampled poses. Select a timeline mark to jump to the nearest sampled pose. Salmon marks indicate contacts under load. Read `motion.json` for interval times, zero-based block pairs, shaft labels, speed violations, grid transforms, reactions and peak demands. The command reports findings even when a scenario fails. Inspect `summary.review_required`, coverage and any conflict before relying on the result. A conflict at the first pose yields only JSON.

### Timing and clearance

- Each track has an original `[grid, block]` motor address and one of `angle` in degrees, `extension` or `vertical_offset` in metres. Use an array of equally timed values or `"full"` to sweep the allowed range once. An unrestricted rotor sweeps 0 to 360 degrees. Untracked properties retain their imported settings. The first key defines the initial simulated pose.
- Set optional `start` and `end` times in seconds per track. The default `"profile": "linear"` holds outside the window and changes speed instantly at keys. Use `"smooth"` for quintic moves that stop at each key with zero acceleration. Peak speed rises to 1.875 times the segment average. Set `delay_s` on a drive to delay both its tracks. An explicit end shifts too and must still fit. An omitted end stays at the scenario duration. All tracks use the same clock. Requested rates beyond installed angular or piston speed limits are flagged in rad/s or m/s. The simulation follows the requested timing. Offset changes are geometric inputs without an assumed motor speed.
- Static grids stay fixed. By default grids without incoming motors are fixed too. Supply `fixed` to choose supports explicitly. Each remaining floating assembly anchors its first grid. The solver checks loop closure at each sampled pose and stops at a detected conflict. The default 32 intervals are supplemented with key times and intervals of at most 5 degrees or 0.1 m per track. Increase `steps` for finer synchronization and load sampling.
- The default `"collision": "auto"` uses NumPy and local SDK data when available. `collision_sources` identifies each kind. Use `"sdk"` to reject any box fallback or `"boxes"` for a dependency-free coarse sweep. Fallback boxes trigger review. The SDK reader supports rigid box, cylinder and convex glTF primitives, selected Havok TAG0 20230100 convex bodies, moving piston stages and convex envelopes of armour plates. It retains separate bodies around openings. Rounded skins, cylinders and plate envelopes are conservative approximations. The replay draws boxes in every mode.
- For linear translation the sweep intersects projected overlap times. For rotation and easing it bounds travel between poses, tightens direct hinge arcs in the base frame and subdivides ambiguous intervals up to six levels. Events for curved motion bracket observations. Short events can fall between replay frames. Inspect unresolved intervals. The sweep excludes paired bearings and each shaft's own endpoints. It tests other blocks, including the shaft's grid. Box mode uses the base cross-section for shafts.
- Run separate scenarios for independent paths, actuator delays and reversals. The command checks the prescribed path. Closure, load peaks and deformed contacts are sampled. A speed limit or overload warns without clipping the motion.

### Load assumptions

Omit `loads` for geometry alone. Load estimates require NumPy, included in the render extra. Set `"loads": "auto"` to estimate free-grid masses using the installed minimum mass and density curves, catalogue cell counts and inventory quantities times item mass. Contents act at block centres. Hollow or partial blocks, fuel and construction state can change actual mass. Inspect `resolved_loads` and `inertia_kg_m2` in the report.

For measured loads, specify each free grid's total mass including contents and local centre in metres. Optional `inertia_kg_m2` is a diagonal triple or symmetric 3×3 tensor about that centre in grid axes. Otherwise the solver distributes mass across solid catalogue boxes by volume. Default world gravity is `[0, -9.81, 0]` m/s². Set `gravity_m_s2` explicitly for space or a different orientation.

The solver propagates linear and angular accelerations, including centripetal, Coriolis and gyroscopic terms. Linear key jumps exclude impulses. Reactions are world forces on the head and opposite forces on the base. Weight fractions may exceed 100% as a grid accelerates or carries another grid. Rigid supports carry forces and moments. Pinned supports carry forces alone. Review unbalanced cases and unconstrained degrees of freedom (`free_modes`) even when the forces balance.

Without stiffness, redundant reactions use a minimum-norm solution with a 1 m moment arm. For elastic sharing supply positive translational stiffness on every joint and rotational stiffness on every rigid support as in the example. The solver minimizes spring energy and rechecks contacts at the displaced poses. `peak_deflection_m` measures grid-origin translation. `load.contacts` lists all overlaps in the deflected pose. Compare these with rigid events. This small-deflection calculation assumes isotropic springs. It does not feed contact forces back into the trajectory.

Optional drive `friction` is sliding resistance in N or Nm and `viscous` adds resistance per m/s or rad/s. Both default to zero. Signed power uses the commanded piston or angular speed. Rotor offsets are geometric inputs. Compare demand against saved drive limits and installed maxima. A null saved limit means unknown. Bearing capacity, static friction, actuator control and impact response still require independent checks.

## Edit an existing blueprint

Start with an intact binary import from the same game build and catalogue. Keep `blueprint.json` and `native/` unchanged. The editor reads the native bundle directly. Converting to a plan first discards equipment information.

```powershell
gridforge blueprint import $folder --game $game --equipment --output local/original
gridforge blueprint edit local/original/blueprint.json --patch local/refit.json --game $game --sdk $sdk --name "Refit" --output local/refit
gridforge blueprint import local/refit --game $game --equipment --output local/review
gridforge render local/review/blueprint.json --sdk $sdk --output local/views
```

Write `local/refit.json` for your ship. For example, this patch assumes a cockpit at block 0, cargo at 1, an existing Drives group and room for the new light. Replace the addresses and coordinates using your own import.

```json
{
  "blocks": [
    {"remove": [0, 111]},
    {"move": [0, 108], "lower": [10, 4, 8], "pose": "E"},
    {"grid": 0, "add": "beacon", "kind": "LightPanel50", "lower": [10, 4, 6], "pose": "U", "paint": "Amber"}
  ],
  "devices": [{"block": [0, "beacon"], "settings": {"name": "Docking beacon"}}],
  "groups": [
    {"grid": 0, "path": "Drives", "rename": "Flight"},
    {"grid": 0, "path": "Beacon", "members": ["beacon"]}
  ],
  "toolbar": [
    {"block": [0, 0], "page": 2, "slot": 4, "clear": true},
    {"block": [0, 0], "page": 1, "slot": 7, "target": {"grid": 0, "group": "Beacon"}, "action": "toggle"},
    {"block": [0, 0], "page": 1, "slot": 8, "target": [0, "beacon"], "action": "on"}
  ],
  "inventory": [
    {"block": [0, 1], "stack": 0, "amount": 12},
    {"block": [0, 1], "stack": 1, "metadata": {"fill_ratio": 0.93}},
    {"block": [0, 1], "stack": 2, "remove": true},
    {"block": [0, 1], "add": {"item": "ComponentPowerCell", "amount": 1, "metadata": {"fill_ratio": 0.6}}}
  ]
}
```

All sections are optional. GridForge applies them in the order shown. Use zero-based `[grid, block]` addresses from the **original** scene throughout one patch. Use new addresses from the review import for a subsequent patch. Only toolbar pages and slots start at one.

- **Blocks** use minimum corners in local 0.25 m cells. A move can change just the pose or just the corner. Added blocks use installed defaults and a unique label per grid. Moving keeps the original device and updates direct toolbar target cells. Removing a block discards its contents and settings in the copy. Remove its group membership and clear or replace references in the same patch.
- **Devices** accept partial [settings](#configure-devices-cargo-and-joints). Existing terminal groups stay manual. A group path can be a name or an array such as `["Flight", "Port"]`. In listed order, set `members` to replace direct membership or create a group, set `show_in_terminal`, rename the last path segment, or use `"remove": true` to delete a subtree. Renames update nested toolbar paths. Adding members to a targeted group requires clearing or reassigning the affected [slots](#toolbar-slots) to validate the action.
- **Inventory** edits require a single inventory component. Use original stack indices. Set a stackable amount, change [typed metadata](#stock-and-special-items), replace `custom`, use `"clear_custom": true`, remove a stack or add one supported item stack. Installed resource cells have removal restrictions. Keep the companion file for [custom annotations](#custom-item-metadata).

The editor checks final box clearance and face connectivity on affected grids. It allows retained overlaps. It rejects geometry changes when required bounds or poses are unknown and rejects unsupported entity layouts. Equipment-only edits can retain unresolved blocks. Editing requires a binary import. Box checks cannot prove mount compatibility or moving clearance.

To repair older GridForge output, supply an empty patch (`{}`). SE2 reads the local title from `BaseMetadata.Title`. If this is missing, GridForge fills it from the legacy display name or the supplied `--name`. Renaming updates the native title and any legacy display name together. A title-only repair preserves both binary files and the icon.

Creation writes `Grid_ServerComposite` for every grid and the exact kind plus `_ServerComposition` for each block. Editing and export fill missing or blank `DebugName` fields and preserve nonblank names, including those on unknown blocks. A missing name on an unresolved entity stops staging. Inspect `repaired_debug_names` for the count. A name-only repair keeps the icon. An empty patch copies the native pair byte for byte when no repair is needed. For changed grids the bridge reuses unchanged native components, checks a control serialization for edited components, then rereads the result and compares the snapshot and fields with float tolerance. The binary encoding can change. Omit `--name` to keep the container name. Keep private copies of the original and the patch. A successful reread does not prove that the game will load or operate the refit.

When the native grid changes, the editor renders a new 200 × 200 PNG from the verified result. Install the render extra or use `--no-thumbnail` to copy the original icon if present. A failed render stops the edit before publishing the output folder. Name-only and annotation-only changes retain the icon.

### Transfer blocks and rewire joints

Use the `links` list in the imported `equipment.json` to identify motor bases and their current heads. Here an armour block and a light trade places across grids, a replacement rotor takes over the existing head, the piston extends to two metres and the hinge starts at 75 degrees. The addresses and clearances depend on your ship.

```json
{
  "blocks": [
    {"move": [0, 111], "grid": 3, "lower": [2, 2, 0]},
    {"move": [3, 2], "grid": 0, "lower": [10, 4, 8], "pose": "U"},
    {"move": [0, 114], "lower": [0, 6, 12]},
    {"grid": 0, "add": "replacement", "kind": "Rotor50", "lower": [2, 6, 14]}
  ],
  "links": [
    {"base": [0, 114], "head": null},
    {"base": [0, "replacement"], "head": [1, 0], "angle": 45, "velocity": 0, "force": 100000},
    {"base": [1, 1], "head": [2, 0], "extension": 2},
    {"base": [2, 1], "head": [3, 0], "angle": 75}
  ],
  "groups": [
    {"grid": 3, "path": "Work lights", "remove": true},
    {"grid": 0, "path": "Deck lights", "members": [[3, 2]]},
    {"grid": 0, "path": "Rotors", "members": [114, "replacement"]}
  ],
  "toolbar": [
    {"block": [0, 0], "page": 2, "slot": 3, "target": {"grid": 0, "group": "Deck lights"}, "action": "toggle"}
  ]
}
```

- A move with `grid` uses that destination's local minimum corner and pose. Omit `pose` to retain the local orientation. Use the original address throughout this patch. Transfers append after resident blocks and additions. The editor carries device state, inventory and annotations over, remaps direct toolbar references and resolves duplicate child keys.
- Groups are grid-local. Explicitly remove the transferred member from its source group or delete the group. In a destination group use a full original address, for example `"members": [[0, 111]]` for a functional block. Update affected group toolbar slots. Both grids must remain nonempty and connected.
- Set `head` to a compatible block on a different grid, or to `null` to detach and leave the child in place. Detaching disables automatic top spawning. A replacement head overwrites the previous link. Detach an old motor when reusing its head. Remove a connected base in a subsequent patch after detaching. Use one entry per motor.
- When changing a loop or a shared support, update all affected joints in one patch using the original numeric addresses. The editor follows downstream links and checks every incoming constraint, including unedited supports. Static grids and unaffected parents stay fixed. A floating loop without a fixed parent retains the original pose of the first grid in that affected component.
- The editor updates both endpoints and positions the affected descendants. Supply optional [joint settings](#joint-starting-positions) in degrees and metres. Omitted settings on existing motors retain the stored values, including fractional piston travel. New angle and travel requests must satisfy local limits. Check detached clearances and the whole motion path separately. Connector docking is outside this operation.

## Convert or stage a local copy

```powershell
gridforge blueprint plan local/ship/blueprint.json --output local/geometry.json
gridforge blueprint export local/ship/edited.json --game $game --name Repaint --sdk $sdk --output local/repaint
```

- **Plan** projects one grid into schema 1 with the nearest preset in RGB space. It drops equipment state. It refuses unknown blocks, non-cardinal poses, fractional cell pivots and overlapping boxes. Keep the native import as the reference. Validate a converted plan before using it.
- **Export** requires a binary import. Copy blueprint.json to edited.json beside it. Change only block `hsv` arrays, for example `[0.55, 0.7, 0.9, 1]`. The packed value records the original. Other grid edits fail. The bridge reopens the hashed original, applies changes to native builders and copies its snapshot. When paint and native names need no changes it copies both payloads byte for byte. The original owner or equipment data may still exist in the grid. Never redistribute these files automatically.

Both writers require matching versions and a new staging directory. A separate process rereads the output and compares grid transforms, motion, block IDs, poses, positions, paint and progress. Creation also compares the snapshot and every authored field, including nested equipment data, allowing native defaults and floating-point rounding. This cannot prove that the game will accept the container. Neither command installs it in your library.

## Offline experiment

The private probe used retail 4.1.1.97 with .NET 9 and Playtest 4.2.0.1565 with .NET 10. Copies came from the Steam Workshop installation, retail UGC cache and Playtest blueprint library. Deduplicating by the contents of both binary files gave 22 distinct pairs from 52 copies. These include two versions of one Workshop item. The 21 retail-compatible pairs passed on retail. The remaining pair referenced a cockpit member retail could not read and passed on Playtest. Select the matching build before reading.

1. Load the matching VRage and Game2 assemblies in an isolated process. Push them through `MetadataManager.Instance.PushContext` and initialize the thread's `BumpAllocator`.
2. Give each stream a named `SerializationContext`, a fresh `EntityProxySerializationContext` and a definition resolver. The probe used GUID placeholders. Abstract projectile references required looking up the concrete definition type in installed data. Placeholders lack simulation behavior. The native `CountBlocks` helper asserted on a placeholder grid.
3. Use `BinaryArchiveReader.ReadMainChunk<EntityBundle>()` for `grid.json.vrb` and `ReadMainChunk<EOBUpdateContext>()` for `snapshot.vrb`. The latter contains component schema and migration information. Inspect each builder's hierarchy children for block and child transform data. Preserve the distinction between roots and builders.
4. Join each block's composite GUID to `$Value._entity.Definition` in the catalogue entry's server definition. Check the file's `$Value.Guid` against the catalogue prefab first. All 361 local entries yielded distinct composite IDs. Directly comparing composite IDs with prefab IDs misses the mapping.
5. Write each main chunk to a new stream with `BinaryArchiveWriter.AddMainChunk` and Brotli compression. Dispose the writer before reading the bytes. Compare a second serialization after rereading with the first output. Original archives may use different versions or compression.

Across 105,241 direct block children (95 to 41,396 per sample), the probe compared root count, ordered builder and block composite IDs, local positions, quaternions, packed paint and build progress. All 22 pairs stabilized byte-for-byte on the second write. Changing the first block's paint survived rereading in each case. Restoring it reproduced the initial reserialized grid bytes. A separate process reopened the edited 95-block grid and its snapshot from disk. A distinct 6,930-block legacy `grid.json` also passed the selected field comparisons after reading with `JsonStreamSerializer<EntityBundle>` and writing binary.

**Limits.** Comparisons start after native deserialization, which may migrate or discard source data. They cannot prove lossless import, correct mechanical relationships or equipment state. Five composite IDs across 27 placements in three designs were absent from the retail catalogue. One cached grid contained 837 blocks against 838 declared. Its Steam installation counterpart had 838. Report such differences and preserve the source. Never combine files from different copies.

## In-game API

The installed Game2.Simulation assembly and XML expose `Keen.Game2.Simulation.GameSystems.Blueprints.BlueprintHelpers`. Inspection showed that `SerializeGrid` takes a live grid and a block through replication-aware wrappers. Its result is a network operation carrying a detached EntityBundle. The local documentation describes connected entities in the bundle. This is a server operation. It does not specify a portable disk format.

A minimal local script calling `CountBlocks(EntityBundle)` and `ValidateBundle(EntityBundle, bool, bool)` passed the retail compiler. `ValidateOverlappingBlocks` takes an entity object builder. None of these observations proves a working write, a stable format, permission to distribute native data, or safe loading of an arbitrary external bundle.

## Preservation requirements

| Category | GridForge schema 1 | Unresolved native boundary |
| --- | --- | --- |
| Placement | Exact block key, lower corner, proper orientation, paint preset, construction fraction | Resolve server GUID against the matching catalogue, recover pivot from native transforms, reject nonintegral offsets |
| Roots | Ordered static or dynamic plans sharing a coordinate frame | Mechanical constraints, subgrids, moving transforms and ownership |
| Equipment | Declared loads, access points and checks | Actual charge, terminal settings, inventories, hotbars and scripts |
| Identity | Local authoring names | World entity identifiers, ownership, factions and player data must stay local |

The [standalone paste trial](evidence.md#native-blueprint-paste) checked a fully built mixed grid. Paint, incomplete progress and equipment state need separate checks. Keep [distribution review](distribution.md) separate from technical feasibility.
