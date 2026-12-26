# Render local Mod SDK models offline

`gridforge render` reads a finished GridForge JSON plan, a matching local catalogue with relative server sources and the licensed Space Engineers 2 Mod SDK. It opens an offscreen OpenGL 3.3 context and writes PNGs. No game, editor, desktop control, world, export, model cache or network service is involved. Keep images private. Never ship SDK content with the tool, plan or mod.

## Set up once

From the GridForge checkout on Windows, use an environment with the optional dependencies. The regular install and all occupancy previews still work without them.

```powershell
python -m venv .venv-render
.\.venv-render\Scripts\Activate.ps1
python -m pip install -e ".[render]"
$env:GRIDFORGE_SDK = Read-Host "Full path to the Space Engineers 2 - Mod SDK folder"
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
python examples/courier.py local/studies
gridforge render local/studies/Swift.json --output local/swift-01
```

The SDK root contains both `GameData/Vanilla/Assets` and `GameData/Vanilla/Content`. An ordinary game folder with compiled content alone is insufficient. Supply `--sdk` on the render command to override the environment. The CLI accepts `--catalog` **before** the command. Use the same build family. Matching prefab identifiers alone cannot prove identical visuals across builds.

For a managed mod installation, use the Python environment above to run `python tools/setup_agent.py <mod-folder> --catalog <absolute-catalog> --sdk <absolute-sdk>` from the checkout. Keep that environment in place. The project wrapper remembers the SDK location and adds the installer's dependency directory for render calls. Other commands use the project's private copy. Repeat the setup flags when refreshing. No dependencies are fetched during setup. In the mod root replace `gridforge` below with `.\.gridforge\gridforge.cmd`.

## Cameras for the revision loop

```powershell
gridforge render local/studies/Yoke.json --view 35 22 --view 145 22 --view 90 0 --output local/yoke
gridforge render local/studies/Swift.json --view 35 22 --view 145 22 --view 90 0 --output local/swift-02
gridforge render local/studies/Swift.json --look 0 4 36 0 3 23 --output local/hatch
gridforge render local/plant.json --root PlantRover --width 1440 --output local/rover
```

- Open `sheet.png` first. The default eight views cover opposing three-quarter angles, front, rear, both sides, top and belly. Open individual `view-01.png` etc. at full size for seams, wheel clearance and blocked controls. Read `render.json` for camera settings, part count and all reported approximations. Use a fresh output directory each time. Discard incomplete runs without a report.
- Repeat `--view YAW ELEVATION` up to 32 times. Yaw 0 looks from −Z, 90 from +X, 180 from +Z. Positive elevation looks down. Orthographic cameras fit the visible assembly individually. Use [compare](preview.md) to compare physical scale.
- `--look X Y Z TX TY TZ` places a perspective eye and target at cell centres in the shared frame. One metre spans four cells. Vertical field of view is 64 degrees. Try six cells above a standing point. Check door, service position, exit, cockpit and underside. Keep these coordinates fixed across revisions. The camera can pass through geometry. Check occupancy and routes separately.
- `--root` selects one exact root after geometry validation. Omit it for interactions. Width defaults to 960 pixels, range 240–3840. `--texture 512` selects smaller mip levels for faster feedback. Default 1024, choices 256, 512, 1024, 2048. Reduce width and texture size for limited GPU memory.

## Fidelity and failure modes

The renderer checks the exact server source and prefab ID, resolves source model references, loads the first geometry level with Assimp and applies SDK transforms, grid pivots and signed poses. It assembles composite armor from the referenced side meshes, centres the combined surface in the declared bounds and uses the standard V1 skin with approximate planar tiling. It instances repeated meshes. Material slots reference the SDK's own color/metal, normal/roughness and extension DDS maps. Offscreen shaders approximate paint masking, rough metal, ambient occlusion, shadows, glass and emission.

These are **studio renders**. SE2 controls final color grading, exposure, procedural tiles, hidden faces, material overrides, decals, reflections, emissive states, wear and lighting. Some maps fall back to constants. Unsupported model references fail the render. Static subparts, unloaded wheels and closed doors are approximations. Articulation, effects, damage, partial construction, NPCs and environmental lighting require separate evidence. A door aperture declared open in a route does not operate a rendered door. Never infer mount validity or physical clearance from a mesh view.

Use `inspect` for conservative occupied volumes, placement indices, cutaways and engineering checks. Use `render` for appearance. If optional packages, the SDK, a supported display driver or matching source records are missing, report that gap and keep the proxy review explicitly labelled. Finish offline iteration before an authorized native session.
