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

The [Brindle example](../examples/brindle.py) produces the same hauler alone or at a simple receiving stand. With the local catalogue and Mod SDK configured, run these from the checkout.

```powershell
python examples/brindle.py local/hauler.json
python examples/brindle.py local/transfer.json --rack
gridforge logistics local/transfer.json
gridforge render local/transfer.json --network --view 145 22 --output local/lines
gridforge inspect local/transfer.json --mounts --output local/transfer-review
gridforge dock local/transfer.json --host Store 0 --visitor Brindle 0 --gap 0 --travel 52
gridforge render local/transfer.json --look 14 6 4 0 4 4 --look 7 6 11 2 4 10 --output local/coupling
gridforge mobility local/transfer.json drive --root Brindle --mass 14000 --gravity 9.81 --speed 5 --stop 8 --radius 0.5 --friction 0.55 --auxiliary 120
```

Each reference is a root and a zero-based placement index. The host can be a ship held stationary. The visitor must be a separate dynamic root. Both must be complete. Local forward is assumed to point out of the mating face. The command checks the SDK connector size identifier, opposing directions, transverse face centres and `--gap` in whole cells. Zero puts the faces flush. One leaves 25 cm of free space. The gap is a design input. Capture distance, latch state and power remain unknown.

In the example, both centres are at (−0.5, 3.5, 3.5) cells. The visitor starts 52 cells out along the host normal and moves straight to the authored pose. Each visitor box sweeps through the scene against the other roots. This tests the same space on departure. A nonzero gap also needs a clear host face. Check both steering locks, suspension travel, thruster plumes and deployable parts separately. No angular motion or native collision meshes are modeled.

Brindle carries freight directly from its rear connector to storage at row 1. A separate service branch climbs four cells to the cockpit through two adaptors, two elbows and a straight. The small branch cannot carry full-size items. Inspect the human hatch and leave standing room beside the receiving bin. The stand is an alignment fixture with no independent power budget.

As a negative test, shift every visitor block one cell sideways in a copy. Expect `alignment`. Try a bollard inside the swept lane and expect `approach`. Turn the receiver to a face with a smaller port and expect `bore`. Run `inspect` separately on every state. At the stand the empty coupling volume becomes occupied, so the example checks the path to the receiving hatch there. A successful screen establishes neither locking nor inventory flow.

## Try a powered doorway

This example uses [Threshold](../examples/threshold.py) with the 4.1.1.97 catalogue. Save the following JSON as `local/checks.json`. Its opening dimensions and equal load units are deliberate model inputs. They do not measure actual game geometry or consumption.

```json
{
  "doors": [{"root":"Threshold","index":6,"lower":[-2,0,0],"size":[4,8,2],"open":true}],
  "routes": [{"name":"Panel to battery","points":[[-7,0,-5],[-2,0,-5],[-2,0,3],[-7,0,3]],"support":["DeckPanel250"]}],
  "clearance": [{"name":"Panel","lower":[-7,0,-5],"size":[3,8,3],"eye":[-6,6,-4],"target":[-6,5,-2],"reach":4}],
  "power": [{"root":"Threshold","index":10,"supply":3},{"root":"Threshold","index":6,"load":1},
            {"root":"Threshold","index":13,"load":1},{"root":"Threshold","index":14,"load":1}],
  "damage": [{"root":"Threshold","remove":[10]}]
}
```

With a local catalogue configured, run this Python from the checkout root.

```python
import json
from pathlib import Path
from examples.threshold import threshold
from gridforge.engineering import analyze

plans = [threshold()]
checks = json.loads(Path("local/checks.json").read_text(encoding="utf-8"))
report = analyze(plans, checks)
assert report["routes"][0]["ok"]
assert report["issues"][0]["code"] == "power"  # Battery removed
assert report["issues"][0]["deficit"] == 3

del checks["damage"]
assert analyze(plans, checks)["ok"]
checks["doors"][0]["open"] = False
print(analyze(plans, checks)["issues"])  # Door 6 blocks the second leg
```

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
