# Inspect an occupied volume

Generate a self-contained HTML scene, four SVG drawings and a JSON index. Use the same local catalogue as validation. The drawing shows conservative placement boxes, including hollow areas. Doors appear filled, ramps look rectangular and material colours approximate the runtime palette. Only game evidence can establish physical access or working equipment.

```powershell
gridforge preview plan.json --output local/views --highlight 6
gridforge preview plan.json --output local/section --cut 5 --highlight 6 --highlight 10
```

Open `preview.html` directly. It embeds all scene data and runs offline. Drag to orbit, Shift-drag to pan and use the wheel to zoom. Select a face or search the list by block name or exact global index such as `#6`. The inspector shows the original input root, row, transformed size and pivot. Selecting a buried block draws its outline through obstructions. Use **Cut to top of block** or drag the Y slider to inspect access from above. **Fit** recentres the current view.

The cut includes cells through Y = `cut` and clips through tall blocks. The slider can restore the full model. Static SVGs keep the full-model framing to make section comparisons easier. Cyan outlines mark requested highlights. Red marks overlapping placements, and the red overlay shows the intersecting region even when occluded. Selecting an overlap repeatedly alternates its two placements and restores every root and Y layer.

## Correct a collision

The CLI preview can display a rejected placement by putting it and subsequent rows in a separate preview root. Global IDs stay in input order. For an edit, resolve the source row with `source_root` and `source_index`. Validation and export still reject overlaps. In Python, `put` rejects a collision before the bad part enters a plan. Pass the original document to `parse(..., allow_overlap=True)` for diagnosis.

```python
import json
from pathlib import Path
from gridforge.preview import locate, preview
from gridforge.project import parse, read

_, plans, _ = parse(read("plan.json"), allow_overlap=True)
folder = Path("local/views")
report = preview(plans, folder)
scene = json.loads((folder / "preview.json").read_text(encoding="utf-8"))
for collision in report["collisions"]:
    location = locate(scene, collision["lower"])
    for index in location["parts"]:
        part = scene["parts"][index]
        root = scene["roots"][part["root"]]
        print(root["source_root"], part["source_index"], part["kind"])
    print(location["centre_px"]["top"])
```

Check the proposed change against working space, neighbouring blocks and mount directions. Regenerate the scene and run validation after editing the input. Preview deliberately accepts disconnected geometry.

## Preview schema 1

- `parts` uses global zero-based IDs across all roots. `root` and `index` refer to the displayed plan list and placement within that plan. Coordinates use 25 cm cells. `lower` is inclusive and `end` is exclusive. `pivot` is the native placement cell.
- `collisions` covers the full input regardless of cut. Each entry gives the pair of IDs, intersection bounds and intersecting cell count. For a three-way overlap, counts are pairwise. Identical intersecting boxes can conceal one another, so inspect each root separately.
- `views` maps `front` (camera at −Z), `side` (+X), `top` (+Y) and `isometric` (+X, +Y, +Z) to matching 1200 × 800 SVGs. `boxes_px` keys are decimal placement IDs. `collisions_px` keys index the collision array. Each rectangle is [left, top, right, bottom] after section clipping, including occluded areas. SVG face groups carry `data-part` and overlap polygons carry `data-collision`.
- `locate(scene, (x, y, z))` maps an integer cell to **all** occupying IDs and projected cell centres. Its `centre_px` map is empty above the cut. In projection space integer positions indicate cell edges. Add half a cell to each cell index, subtract `centre`, take dot products with `right` and `down`, multiply by `px_per_cell` and add `origin_px`.

The preview writes six fixed names into the specified output folder and replaces prior drawings there. Keep exports in a dedicated local directory.
