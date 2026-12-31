# Render local Mod SDK models offline

`gridforge render` reads a finished GridForge JSON plan, a matching local catalogue with relative server sources and the licensed Space Engineers 2 Mod SDK. It opens an offscreen OpenGL 3.3 context and writes PNGs. No game, editor, desktop control, world, export, model cache or network service is involved. Keep images private. Never ship SDK content with the tool, plan or mod.

## Set up once

Substitute the paths to your plans in the commands below. From the GridForge checkout on Windows, use an environment with the optional dependencies. The regular install and all occupancy previews still work without them.

```powershell
python -m venv .venv-render
.\.venv-render\Scripts\Activate.ps1
python -m pip install -e ".[render]"
$env:GRIDFORGE_SDK = Read-Host "Full path to the Space Engineers 2 - Mod SDK folder"
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
gridforge render local/ship.json --output local/ship-01
```

The SDK root contains both `GameData/Vanilla/Assets` and `GameData/Vanilla/Content`. An ordinary game folder with compiled content alone is insufficient. Supply `--sdk` on the render command to override the environment. The CLI accepts `--catalog` **before** the command. Use the same build family. Matching prefab identifiers alone cannot prove identical visuals across builds.

For a managed mod installation, use the Python environment above to run `python tools/setup_agent.py <mod-folder> --catalog <absolute-catalog> --sdk <absolute-sdk>` from the checkout. Keep that environment in place. The project wrapper remembers the SDK location and adds the installer's dependency directory for render calls. Other commands use the project's private copy. Repeat the setup flags when refreshing. No dependencies are fetched during setup. In the mod root replace `gridforge` below with `.\.gridforge\gridforge.cmd`.

## Explore in 3D

Use `view` for interactive inspection on a desktop with OpenGL 3.3. The render extra includes GLFW. Refresh older environments with the install command above. With a matching catalogue and SDK configured, choose one of these commands.

```powershell
gridforge view local/designs --detach
gridforge view local/designs --link
gridforge view local/ship.json
gridforge view local/before.json local/after.json --finish clay
gridforge view local/review/blueprint.json --align 0 7 --texture 1024
gridforge view $folder --game $game
```

Use `--detach` to open the native window immediately. It returns a short JSON result with the window process ID once the first model is drawn. With neither launch flag, the console stays attached until you close the viewer. Both modes work without a server.

**Open from chat.** Use `--link` when the user wants a clickable launch button. Link directly to the returned `url`. A visible browser tab opens the native viewer on the same PC and confirms the first frame. The link starts a local helper on 127.0.0.1 for eight hours. Each visit opens a new window for the fixed inputs. The helper accepts no file paths from the browser and serves no models. Keep the link private. It stops working when the helper exits or the PC restarts. Generate a fresh link then. File links to scripts can open a source editor.

| Control | Action |
| --- | --- |
| Left drag | Orbit the focus point |
| Right, middle or Shift drag | Pan |
| Wheel | Zoom towards the pointer on the focus plane |
| Double-click | Centre on the nearest opaque surface, including glass in Clay |
| 1 / 2 / 3 | Studio / Clay / Silhouette, keeping the camera fixed |
| P | Toggle orthographic and perspective projection |
| F / Home | Fit at this angle / return to the initial three-quarter view |
| Iso / Front / Side / Top | Fit at a preset angle |
| R | Reload the current file at the same viewpoint. Use Fit if the model moved |
| ☰ Models / M | Toggle the right sidebar with the top-right button or M |
| Left / right arrow | Previous / next file |
| Esc | Hide the browser, then close the window on the next press |

**Browse designs.** Pass a trusted collection folder or drop it onto the window. GridForge searches subfolders for schema 1 and 2 plans, imported blueprints and native blueprint folders. A native folder passed directly still opens that blueprint. Use `--game` for native designs. The standalone wrapper remembers the matching game path. GridForge lists JSON designs first and skips unrelated reports, dot folders, linked subdirectories and the private native copies inside imports. If the first discovered design fails, it tries the next. The failed entry remains available for diagnosis.

Press **R** to rescan for additions and reload the current model. Reopen the folder to remove deleted entries from the list. You can also pass several paths together or drop files onto the window. Click a thumbnail to open that design. The check mark identifies the current model. Scroll over the sidebar or drag its scrollbar to browse longer lists. Scroll over the 3D view to zoom.

Opening the sidebar generates previews for visible cards in memory. The current model uses its loaded meshes. Other cards use a background Studio render or the saved icon of a native folder. Browsing a native folder without an icon leaves its preview blank until you select it. An icon can predate an edit. A missing preview still allows selection. Reload refreshes the current design and its preview.

A plan shows its roots together. Imported blueprints preserve native colours and subgrid transforms. To view a **trusted** native blueprint folder directly, supply `--game` or `GRIDFORGE_GAME`. This runs the [offline importer](blueprints.md#import-and-inspect) in temporary storage and requires the matching game and .NET SDK. Use an existing `blueprint.json` for faster reopening. Keep inputs private.

The window loads one design at a time and retains the previous model in GPU memory for quick comparisons. Switching files fits the new model at the current angle. Use Reload to reread a cached file. If loading fails, check the message along the bottom. The last good model stays visible. The viewer waits for events while idle.

Options apply to every file, including `--root`, `--network`, `--sun`, lamp and pose controls. All finishes share a single upload, so even a Clay start loads materials. The viewer defaults to 512-pixel textures. Choose `--texture 1024` to match the PNG default or 256 to reduce memory use. For repeatable camera evidence and diagnostic reports use `render`. For occupied boxes, section cuts and collision inspection use [preview](preview.md).

## Cameras for the revision loop

```powershell
gridforge render local/alternative.json --view 35 22 --view 145 22 --view 90 0 --output local/alternative
gridforge render local/ship.json --view 35 22 --view 145 22 --view 90 0 --output local/ship-02
gridforge render local/ship.json --look 0 4 36 0 3 23 --output local/hatch
gridforge render local/plant.json --root PlantRover --width 1440 --output local/rover
```

- Open `sheet.png` first. The default eight views cover opposing three-quarter angles, front, rear, both sides, top and belly. Open individual `view-01.png` etc. at full size for seams, wheel clearance and blocked controls. Read `render.json` for camera settings, part count and all reported approximations. Use a fresh output directory each time. Discard incomplete runs without a report.
- Repeat `--view YAW ELEVATION` up to 32 times. Yaw 0 looks from −Z, 90 from +X, 180 from +Z. Positive elevation looks down. Orthographic cameras fit the visible assembly individually. Use [compare](preview.md) to compare physical scale.
- `--look X Y Z TX TY TZ` places a perspective eye and target at cell centres in the shared frame. One metre spans four cells. Vertical field of view is 64 degrees. Try six cells above a standing point. Check door, service position, exit, cockpit and underside. Keep these coordinates fixed across revisions. The camera can pass through geometry. Check occupancy and routes separately.
- `--root` selects one exact root after geometry validation. Omit it for interactions. Width defaults to 960 pixels, range 240–3840. `--texture 512` selects smaller mip levels for faster feedback. Default 1024, choices 256, 512, 1024, 2048. Reduce width and texture size for limited GPU memory.

## Check sloped glazing against the frame

A window can face away from a ridge even when its occupied box and mount directions still match. Run this before repeating a bay or exporting the design.

```powershell
gridforge inspect plan.json --glazing --mounts --output local/frame-check
gridforge render plan.json --finish clay --view 0 0 --view 90 0 --output local/frame-views
```

With a matching SDK and render dependencies, inspection automatically compares each `WindowSlope*` placement with same-grid neighbours that share a box face. Use `--glazing` to fail if a needed mesh check would otherwise be skipped. Read `glazing` in `report.json`. Full-model renders also write it to `render.json` and still produce images for diagnosis. Network-only renders omit the geometry check.

A `glazing_gap` identifies the root, pane index, neighbouring index and a lower bound on separation in metres. Inspection fails for gaps over 5 cm when the neighbour spans at least one full edge of the shared pane face. Smaller overlaps, such as a nearby sign, go into `partial_contacts` for visual review. Inspect both ends of each slope, rotate the offending pane or move the frame, then repeat the same cameras.

This screen compares projected vertex ranges along the grid axes and both directions of 1:1 and 2:1 slopes. Overlapping ranges cannot prove contact. Additional side geometry can mask gaps. It does not check missing neighbours, airtightness, native attachment or interactions across grids. Verify the entrance and work area at eye height from the road as well as in profile.

## Walk through the interior

Use `--network` to hide the structure and show the actual conveyors and supported equipment in place. It works with `--root`, `--view` or `--look`. The output keeps the original plan hash and lists the source rows and diagnostic issues under `network`. Inspect the underside of a manifold as well as a top view. Use [the socket report](engineering.md#trace-supplies-before-adding-the-shell) to confirm every link. Draw the complete hull again to check clearances and access.

Repeat `--look` up to 32 times in route order to render several perspectives with one mesh load. The Python `render` function accepts either a six-number `look` or a list of such rows. The sheet numbers the stops. Each `views` entry in `render.json` records the eye and target. Use a separate command for each door, light or wheel state.

```powershell
gridforge render local/yard.json --output local/yard-tour --look 12 6 -19 0 6 -12 --look 14 6 4 0 4 4 --look 7 6 11 2 4 10 --look 7 6 10 5 5 -12
```

Keep the eye inside a checked standing volume when testing a route. Include an approach, a glance through the doorway, the control at arm's length and the view back. Inspect a frame on each side of a bend. A camera can see around a corner where the player cannot fit.

## Separate shape from paint

Use the same plan, root, pose and cameras for each pass. Use your own ship plan below.

```powershell
foreach ($finish in 'silhouette','clay','studio') {
    gridforge render local/ship.json --finish $finish --view 0 90 --view 90 0 --view 35 14 --view 145 -14 --output "local/ship-$finish"
}
```

| Finish | What it shows | What to check |
| --- | --- | --- |
| `silhouette` | Flat unlit mesh coverage, including shaped armor and through openings | Follow the outside edge in plan and elevation. Look for long parallel edges, steps and lost gaps. |
| `clay` | Neutral shading, sun shadows and contact shading | Follow the light across an edge and around its end. Turn the sun to distinguish a shadow from a hole. |
| `studio` (default) | Paint, materials, glass, lamps and decals | Check that the first two passes still read at a distance. Inspect glazing, lamps and the route in this mode. |

Both shape passes use the SDK meshes and posed parts. They treat glass as solid, omit decal meshes and skip material textures and lamps. The report records the finish, a null texture limit and zero active lamps. An opaque windscreen in these passes tells you nothing about visibility from the seat. The silhouette camera fits each assembly individually. Use `compare` for constant-scale occupied boxes and `inspect` for engineering checks.

### Six-sided vehicle study

At blockout and final review, render every vehicle in its normal travel pose, then repeat all six directions for the [isolated main body](design.md#vehicle-design). For aircraft and spacecraft exclude wings from the second pass. Prepare a private display-only copy from the same revision. Hide whole placements by assembly or by a documented selection of block indices. Record the selection and preserve the original poses, contours and scale relationships. If the hull is already bare, document the identical selection and still record each of the twelve judgments. Never export the diagnostic copy or use its engineering results.

For a craft facing local forward with local up vertical, the six images below show front, rear, the two sides, top and bottom in that order. Align other models to their working axes first. Substitute the actual plan paths and a fresh output directory for each revision.

```powershell
foreach ($model in 'whole','body') {
    foreach ($finish in 'silhouette','clay') {
        gridforge render "local/study/$model.json" --finish $finish --view 0 0 --view 180 0 --view -90 0 --view 90 0 --view 0 90 --view 0 -90 --output "local/study/$model-$finish"
    }
}
```

For flying vehicles record structural body length and full span in cells and metres from the same revision and coordinate frame. Measure the continuous main hull along the travel axis, excluding projecting guns, aerials, connectors, steps and decorative extensions. Measure span perpendicular to travel across the full deployed lifting surfaces, including wingtips and outboard pods. For wingless craft use the full structural flight width. Use posed bounds or a common-scale plan and check the endpoints on the mesh. Never compare pixel lengths from separately fitted sheets or fold wings to pass the proportion check.

At blockout and final review report the endpoints and unrounded lengths L and S in the same units. Test **4 × L ≥ 5 × S** before rounding the displayed ratio. At 40 cells of span, 50 cells of structural length passes exactly at 1.25. A 49-cell body fails even with a projecting gun. Recheck the widest deployed flight pose after detailing.

Open all sheets and verify the camera angles in `render.json`. Opposite orthographic silhouettes can be mirror images. Inspect the matching clay faces to distinguish the roof from the underside and reveal flat, unfinished surfaces. Use a second sun direction on a dark face. Retain the oblique views for depth and integration. They cannot stand in for an axis view. Compare the same assembly across revisions, allowing for automatic framing.

## Inspect a change of state

Use a completed rover plan. Use the same camera at each endpoint. Keep a second view of the other side. Read `pose`, `lighting`, `wheel_contacts` and `notes` in each `render.json`.

```powershell
gridforge render local/station.json --look 1 6 0 20 5 0 --sun 162 12 --output local/shut
gridforge render local/station.json --look 1 6 0 20 5 0 --sun 162 12 --door-open 1 --output local/open
gridforge render local/station.json --look 1 6 0 20 5 0 --sun 162 12 --door-open 1 --lamps-off --output local/unlit
gridforge render local/rover.json --view 37 12 --view 0 -90 --steer -20 --compression 1 --output local/left
gridforge render local/rover.json --view 37 12 --view 0 -90 --steer 20 --compression 1 --output local/right
```

- `--sun YAW ELEVATION` moves the directional light and its shadow map. Default −32°, 45°. Local illumination uses up to 32 recognised point and spot lights in placement order at SDK light anchors. `--lamps-off` suppresses that light and the corresponding lamp lens emission. The studio fill, sunlight and other emissive materials remain. There is no power simulation, local shadowing or exposure adaptation. Check light leaking through walls.
- `--door-open` interpolates supported sliding panels between named closed and open anchors. Use 0, 0.5 and 1 for closed, halfway and open. This global presentation setting and each route's declared aperture are independent. Compare the panel reveal to the actual work position.
- `--steer` sets all wheel hubs to the same angle in degrees (−60 to 60, positive right). `--compression` adds travel along local up in cells (−10 to 10). These ranges are preview controls. They do not specify physical limits, steering geometry or spring behavior. The suspension body stays fixed.
- `wheel_contacts` reports a sampled tyre vertex inside another placement's occupied box. Each pair gets one example cell and two root-local placement indices. Grazing cell boundaries, the wheel's own suspension and roots excluded by `--root` are ignored. A slope's empty half can trigger a warning. A triangle can cross a block without a sampled vertex entering it. Render intermediate poses and reserve an explicit sweep around the vehicle.

## Fidelity and failure modes

The renderer checks the exact server source and prefab ID, resolves source model references, loads the first geometry level with Assimp and applies SDK transforms, grid pivots and signed poses. It instances repeated meshes. Material slots reference the SDK's own color/metal, normal/roughness and extension DDS maps. Glass uses the material's Fresnel setting, surface texture and viewing angle. Overlapping panes accumulate optical thickness against opaque depth, without refraction or a native reflection environment.

Composite armor uses the referenced side meshes centred in their declared bounds. A temporary atlas combines the SDK tile sequence, material variants, mirrored and rotated tiles and corrected normal channels. Standard panels share a projected grid. Rounded variants use mesh UVs when supported. Row order, half-turns, mirroring, tile dimensions in metres and the projection origin are assumptions. No atlas is saved.

These are **studio renders**. SE2 controls final color grading, exposure, procedural tiles, displacement, hidden faces, material overrides, decals, reflections, emissive states, wear and lighting. Some maps fall back to constants. Unsupported model references fail the render. Other subparts can remain at rest or be omitted. Effects, damage, partial construction, NPCs and environmental lighting require separate evidence. Never infer mount validity or physical clearance from a mesh view.

Use `inspect` for conservative occupied volumes, placement indices, cutaways and engineering checks. Use `render` for appearance. If optional packages, the SDK, a supported display driver or matching source records are missing, report that gap and keep the proxy review explicitly labelled. Finish offline iteration before an authorized native session.
