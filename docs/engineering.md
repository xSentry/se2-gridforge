# Engineering checks

For a mobile design, also run the [flight or drive check](mobility.md) against local SDK ratings. A route or sweep alone cannot establish propulsion.

Attach a `checks` object to a GridForge JSON project, or call `gridforge.engineering.analyze(plans, checks)` with all the roots in a common coordinate frame. The analysis validates root occupancy, leaves the plans unchanged and returns a JSON-ready report. Unknown fields, invalid dimensions, repeated equipment ratings and bad root or placement references raise `ValueError`.

Each check uses the same quarter-metre grid as `put`. Coordinates are absolute in the shared grid. Positions for bodies and swept volumes refer to the **lower corner**. Sizes count cells in X, Y, Z order. A reference such as `{"root":"Threshold","index":6}` selects the seventh placement **within that root**. Update indices after changing insertion order.

Use [operating profiles](operations.md) to check timed demand, fuel, braking, lift and armament against the local SDK. A manual `power` check remains a separate scenario. It does not configure the SDK estimate or initial inventories.

## Trace supplies before adding the shell

Choose an actual job. For a workshop, name the arriving ore, storage hatch, machine inputs and outputs, finished item, collecting player and waste or return path. Check which recipes and inventory restrictions the installed definitions support. For a refill point, allow space to deliver ice, run an O2/H2 generator and reach the use face. Size power for simultaneous loads and test the dark or failed-source case. Count each load once, including auxiliary equipment. State what is assumed to be installed, fuelled and switched on.

Run `gridforge logistics local/layout.json` with `GRIDFORGE_SDK` set or append `--sdk <folder>`. This uses the standard library, a matching catalogue with server sources and the installed SDK. It returns a graph per root. Every index refers to the original placement order. Look for each terminal's `cargo_path` to the first cargo container, `large_path` where available, and `generator_path` for gas consumers. Follow `ports[].peer` for the actual joint, including alternate routes. An unused face on a multiport block is fine.

| Test | What must be true |
| --- | --- |
| Socket | Rotate the model marker position and outward normal with the placed block. Opposite normals, equal square widths and a shared face centre are required. The model marker must land on the outer face, within 0.24 cell axially and 0.12 cell transversely of its nearest half-cell grid point. A dummy inside a solid volume cannot bridge a gap. |
| Cargo | All recognised equipment on one root shares storage. Use full 1.5 m routes for stores, production and connectors with large ports. A reducer permits a smaller service branch. It cannot restore full item clearance through a bottleneck. |
| Through paths | Only conveyor pieces, cargo and the internal ports of connectors relay paths. A machine, tank, tool, cockpit or refill point terminates a branch. A line needs two distinct neighbours. A decorative pipe has no edge. Each grid needs its own supply even when docked. A connector also needs one cell of free depth across its mating face on its own root. Test the actual visitor separately. |
| Production | Check the converter, a nonempty recipe queue configuration, and input and output inventories registered on the server. `production_links` lists full-size paths where one machine’s explicit output list intersects another’s accepted items. Type-only filters need manual review. `converter_load` sums active gas and item conversion demand in SDK units. Account for all other loads separately. |
| Gas | An ice-fed converter must supply the required gas IDs with positive conversion rates. Match tank and survival kit or medical room interaction resources to local oxygen and hydrogen definitions. Hydrogen thrusters require a hydrogen path. A tank alone cannot keep a refill point supplied indefinitely. |
| Failures | A missing SDK, stale prefab, mismatched bore, unfinished device, unsupported sorter or isolated branch blocks approval. Turn one bin, break one riser and remove a gas feed in separate copies. Check failure locations, then rerun the original. |

`generate`, `repair`, `validate`, `analyze`, `inspect` and both C# export targets enforce the network on plans containing recognised devices. Python source and export functions do too. `mobility` checks the selected root, including disabled equipment. `dock` checks both participants. The low-level geometry functions, declared engineering scenarios and visual tools still allow work on drafts. Use `gridforge render local/layout.json --network --output local/lines` for an isolated view even on a broken network. Read the verdict in `render.json`. A successful render only means the image was drawn.

The policy is conservative for vanilla designs. Manual-only stores, independently supplied compartments and externally refuelled grids can fail. Mechanical subgrids, sorters, mods and new block families need separate support. Verify every expected terminal appears in the device list. The check assumes internal continuity of supported blocks and two-way passage across matching ports. It cannot certify inventory filters, item-specific fit, recipes in queue, throughput, ownership, charge, pressure or actual flow. For a real trial, isolate each source in turn and measure the inventory or suit change at the far end.

## Check a working berth

Give the berth a visitor. Keep each root in its own plan first. Inspect the empty lane, pedestrian route, inventory face and access for repairs. Then put both in the same integer frame at the intended stop. A single port on an exterior wall cannot establish fit.

Use your own two-grid plan and substitute its root names, connector indices and camera positions.

```powershell
gridforge logistics local/transfer.json
gridforge render local/transfer.json --network --view 145 22 --output local/lines
gridforge inspect local/transfer.json --mounts --output local/transfer-review
gridforge dock local/transfer.json --host Store 0 --visitor Hauler 0 --gap 0 --travel 52
gridforge render local/transfer.json --look 14 6 4 0 4 4 --look 7 6 11 2 4 10 --output local/coupling
gridforge mobility local/transfer.json drive --root Hauler --mass 14000 --gravity 9.81 --speed 5 --stop 8 --radius 0.5 --friction 0.55 --auxiliary 120
```

Each reference is a root and a zero-based placement index. The host can be a ship held stationary. The visitor must be a separate dynamic root. Both must be complete. Local forward is assumed to point out of the mating face. The command checks the SDK connector size identifier, opposing directions, transverse face centres and `--gap` in whole cells. Zero puts the faces flush. One leaves 25 cm of free space. The gap is a design input. Capture distance, latch state and power remain unknown.

The visitor starts 52 cells out along the host normal and moves straight to the authored pose. Each visitor box sweeps through the scene against the other roots. This tests the same space on departure. A nonzero gap also needs a clear host face. Check both steering locks, suspension travel, thruster plumes and deployable parts separately. No angular motion or native collision meshes are modeled.

As a negative test, shift every visitor block one cell sideways in a copy. Expect `alignment`. Try a bollard inside the swept lane and expect `approach`. Turn the receiver to a face with a smaller port and expect `bore`. Run `inspect` separately on every state. Check access to the receiving hatch with the visitor in place. A successful screen establishes neither locking nor inventory flow.

## Check the boundary as well as the destination

Use the [complete task](design.md#prove-the-complete-task) as the acceptance test. A route from inside a room to a panel can pass when nobody can enter. In this small vanilla example, the approach deck is a test fixture. The second run moves it away by one cell while leaving the kiosk unchanged. Run with the matching catalogue configured.

```python
from gridforge import Plan
from gridforge.engineering import analyze

def station(gap=0):
    approach = Plan("Approach")
    approach.put("DeckPanel250", 0, -1, -10 - gap)
    kiosk = Plan("Kiosk")
    kiosk.put("DeckPanel250", 0, -1, 0)
    for y in (0, 2, 4):
        kiosk.put("ArmorCubeLight50", 4, y, 7)
    kiosk.put("ControlPanel25", 4, 5, 6)
    return [approach, kiosk]

outside, threshold, operator = [3, 0, -7], [3, 0, -1], [3, 0, 3]
body = [3, 8, 3]
checks = {
    "routes": [dict(name="Visit", size=body,
                    points=[outside, threshold, operator, threshold, outside])],
    "clearance": [dict(name="UsePanel", lower=operator, size=body,
                       eye=[4, 6, 4], target=[4, 5, 6], reach=4)],
}
normal = analyze(station(), checks)
broken = analyze(station(gap=1), checks)
assert normal["ok"], normal["issues"]
assert not broken["ok"] and broken["issues"][0]["code"] == "support"
print(normal["routes"][0]["path"], broken["issues"][0])
```

The route crosses the seam in both directions. Its working position is also the lower corner of the panel check. The gap must fail on floor support even though the sightline and interior floor remain clear. Inspect the panel face from the same eye. A clear ray to an occupied cell does not establish a working prompt or a device response.

**Steps and slopes need special care.** The route solver requires level support under every footprint cell at each visited position. A deep footprint straddling a riser can fail even with a nonzero `step`. Retain that result. Inspect the actual surface and check the full body envelope separately. A short foot slice can diagnose the transition, but cannot prove traversal. For a jetpack or suspended load, check the swept volume, launch, arrival and recovery instead of claiming a walking route. For moving grids use the [assembled poses and motion report](blueprints.md#design-a-moving-assembly).

### Check simultaneous occupancy

Routes, clearance volumes and sweeps are tested separately against the scene. The operator does not automatically remain in the scene during another check. For a service lift, the technician may be standing exactly where the component must move.

1. In a copy, split the part being removed into its own dynamic root at its installed position. Remove its original placement and update dependent checks. Use that root in the sweep from the actual starting pose. Include the whole component and its path back.
2. Represent the technician's occupied volume at the control as a separate solid fixture. Run the sweep. If it hits the technician, keep the failure and add an explicit retreat before lifting. Check how the technician starts or stops the lift from there.
3. Verify the path to the waiting position, repeat the lift with the fixture there, then check the return and replacement sequence. Include any other occupants, open panels and vehicles present at that point. Document any missing handler, control or moving geometry.

## Model the task

All six check lists are optional. Supply the positive case and at least one failure that ought to be caught. A successful empty check list says nothing about accessibility.

| List | What to specify | What the check establishes |
| --- | --- | --- |
| `doors` | One `root`, `index`, `lower`, `size`, `open` per declared aperture | Removes only the stated box inside the placement while open. All undeclared geometry stays solid. Apertures affect routes, clearance and sweeps. Set the state explicitly for each scenario. |
| `routes` | `name`, two or more `points`, optional `size` (default 3 × 8 × 3), `step` (default zero) and `support` (list of allowed floor block kinds) | A* searches four horizontal neighbours for each ordered leg. Every cell under the footprint needs support. Every cell in the body must be clear. A step is a maximum rise or drop in cells per move, strictly below body height. The lower side needs extra headroom for the transition. Include the return point to check a round trip. |
| `clearance` | `name`, `lower`, `size`, optionally both `eye` inside the box and `target` on a placement, plus `reach` (default 16 cells) | An empty service or approach volume. If a target is specified, its occupied cell must be within reach and the sight line between cell centres clear of other parts. Add a route to the service position to require floor support and access. |
| `sweeps` | `name`, `size`, two or more `points` and optional dynamic `root` | Continuous linear translation of a fixed axis-aligned envelope along each leg, including diagonals. A named moving root must fit the starting envelope and is excluded from obstacles. Touching a face is allowed. Include wheels and expected movement margins. |
| `power` | One `root` and `index` per device, nonnegative `supply` and/or `load` in the same unit, optional `enabled` (default true) | Simultaneous declared demand versus supply on each root. Disabling a device zeros its contribution. No power crosses between roots. Omitted devices do not contribute. |
| `damage` | `root` and a non-empty `remove` list of unique placement indices | Each row starts from the undamaged layout. Remove those placements from the mount graph and recompute connected components and declared power per surviving component. Zero or multiple components fail. Routes and door states are independent of damage. |

For a straight drive out and back, a sweep row could be `{"name":"Exit","root":"Cart","size":[20,14,24],"points":[[-10,0,-12],[-10,0,-42],[-10,0,-12]]}`. A sweep checks free space. To require an actual driving surface, add a route or floor checks along the lane. Rotation and suspension need separate margins.

## Read the report

- `ok` means the declared scenarios have no failures under the listed `assumptions`. Check the `uncertain` flag on each damage row even when `ok` is true.
- `issues` gives the check, code, advice and affected cell. Look up `root` and `index` for an obstruction. A failed route records the zero-based leg, destination and a nearby obstruction or missing support. A sweep reports the earliest contact fraction along the blocked leg. A deficit identifies the affected load indices and, after damage, the scenario and surviving component.
- `routes` includes the cell path up to the last completed leg. The search can take a detour around obstacles. Add waypoints where specific approaches matter.
- `power` contains signed reserve per declared root. In `damage`, `components` includes possible contacts, while `confirmed_components` counts only confirmed patch contacts. Different partitions mean connectivity depends on uncertain mounts. The component power estimate uses the optimistic partition.

No result here establishes native pathfinding, valid mount strength, electrical switching, working use prompts, safe steering or collision mesh clearance. Supply calibrated suit dimensions and model both door states. Verify workload and geometry assumptions against eligible evidence before claiming in-game behaviour.
