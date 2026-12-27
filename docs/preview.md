# Inspect an occupied volume

For textured, clay and silhouette inspection, [open the SDK viewer](render.md#explore-in-3d) with `gridforge view plan.json`. Use the box preview below for occupancy and section cuts.

Generate a self-contained HTML scene, four SVG drawings and a JSON index. Use the same local catalogue as validation. The drawing shows conservative placement boxes, including hollow areas. Doors appear filled, ramps look rectangular and material colours approximate the runtime palette. Only game evidence can establish physical access or working equipment.

```powershell
gridforge preview plan.json --output local/views --highlight 6
gridforge preview plan.json --output local/section --cut 5 --highlight 6 --highlight 10
```

Open `preview.html` directly. It embeds all scene data and runs offline. Drag to orbit, Shift-drag to pan and use the wheel to zoom. Select a face or search the list by block name or exact global index such as `#6`. The inspector shows the original input root, row, transformed size and pivot. Selecting a buried block draws its outline through obstructions. Use **Cut to top of block** or drag the Y slider to inspect access from above. **Fit** recentres the current view.

The cut includes cells through Y = `cut` and clips through tall blocks. The slider can restore the full model. Static SVGs keep the full-model framing to make section comparisons easier. Cyan outlines mark requested highlights. Red marks overlapping placements, and the red overlay shows the intersecting region even when occluded. Selecting an overlap repeatedly alternates its two placements and restores every root and Y layer.

## Compare shapes at a common scale

```powershell
gridforge compare local/a.json local/b.json local/c.json --output local/choices.png
gridforge compare local/a.json local/b.json --root Truck --output local/trucks.png
```

Supply one to four projects in row order and a new filename. Each column holds its scale across rows. The front, right side and top strip away seams and paint. Two opposite three-quarter views restore proxy paint. The JSON result includes dimensions in cells and the nearest visible cell count per paint for each orthographic view. `same_silhouette_as` is the first earlier **one-based** row with an identical occupied projection after translation, or null. Changing paint, burying a detail or splitting a slab cannot change that outline. Differences can be tiny. Inspect the board and explain whether they matter. No aesthetic score is implied.

The command validates geometry for every root before filtering. It skips engineering scenarios and mount checks. See [design exercises](design.md) and [SDK mesh renders](render.md) for the next steps.

## Inspect a revision before export

Inspection checks [sloped glazing against its frame](render.md#check-sloped-glazing-against-the-frame) automatically when the SDK and render dependencies are available. Add `--glazing` to require that check for plans with sloped window contacts.

```powershell
gridforge inspect plan.json --output local/review --mounts --isolated
gridforge locate local/review/preview.json 0 0 0
```

Use `inspect` to check one revision and draw it in a single pass. The default destination is `generated/review`. Use a dedicated output folder because subsequent calls replace the named artifacts. The command keeps the source layout intact. It adds two files to the six preview outputs.

- `report.json` records the source SHA-256, catalogue digest, game build when known, check options, diagnostic issues and drawing paths. Each issue with an integer cell includes a `location` mapping to global placements and the four projection centres. Placements implicated in failures are highlighted automatically. Repeat `--highlight INDEX` for additional outlines.
- `sheet.png` is a dependency-free 1200 × 800 contact sheet. It shows front and side on the first row and top and isometric below. Each tile uses half the matching SVG coordinates plus the tile's top-left offset. The Y readout is the highest included cell. An optional `--cut Y` changes only the images and initial browser section. The checks always cover the entire project.

The exit status is 0 for a passing review and 1 for a failed review. A compact result appears on stdout on success and under `error` on stderr on failure. Start with `first_issue`, check the projections, then edit the source. Rerun inspection after every change. Only use files listed by the current report. When parsing fails without usable geometry, `preview` is null and any prior images belong to an older run.

Root validation runs first. Add `--isolated` when roots require a gap. An invalid layout can still produce pictures, including the full list of intersecting pairs under `preview.collisions`. The engineering pass needs valid geometry. It checks declared scenarios and cannot infer missing gameplay requirements. Add `--mounts` to include opposing contact diagnostics. A possible connection still requires in-game confirmation. No export or game launch occurs.

For automation call `gridforge.review.inspect_project(path, output, catalog=path_to_catalog)`. A Python caller receives the same compact result and can branch on `result["ok"]`. The CLI has no browser dependency. When Node is installed, the optional viewer test exercises picking, section clipping, filtering and overlap selection against a simulated canvas interface.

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
