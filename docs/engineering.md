# Engineering checks

For a mobile design, also run the [flight or drive check](mobility.md) against local SDK ratings. A route or sweep alone cannot establish propulsion.

Attach a `checks` object to a GridForge JSON project, or call `gridforge.engineering.analyze(plans, checks)` with all the roots in a common coordinate frame. The analysis validates root occupancy, leaves the plans unchanged and returns a JSON-ready report. Unknown fields, invalid dimensions, repeated equipment ratings and bad root or placement references raise `ValueError`.

Each check uses the same quarter-metre grid as `put`. Coordinates are absolute in the shared grid. Positions for bodies and swept volumes refer to the **lower corner**. Sizes count cells in X, Y, Z order. A reference such as `{"root":"Threshold","index":6}` selects the seventh placement **within that root**. Update indices after changing insertion order.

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
