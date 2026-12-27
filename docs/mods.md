# Building with installed mods

GridForge can combine the vanilla catalogue with selected Workshop and local projects. Start with a matching [vanilla snapshot](native.md), the SE2 installation in `$game` and the matching Mod SDK in `$sdk`. Use trusted content. These commands read local files and run the installed serialization libraries offline. They never subscribe, download, activate mods, run mod scripts or write to a world.

## Find the blocks

```powershell
gridforge mods list
gridforge mods inspect 3860400405
gridforge mods search hose
gridforge search connector --include-mods
```

Discovery reads Steam's library folders for app 1133870. Set `GRIDFORGE_STEAM` to choose another Steam root. Local copies may outlive subscriptions or be mid-update. Inventory describes what is on disk. A world can have a different active set.

Use `--local <project-directory-or-vrgproj>` to add a compiled development project. Inspect reports candidates using the server prefab GUID, server composite, binding and referenced cube block. Handheld items, dropped objects and downloaded blueprints do not qualify. Review errors and unresolved references. A candidate still needs verified definitions and geometry before placement.

## Select a profile

For example, with Airlock Connectors and Hose Conveyer installed, run the following in PowerShell.

```powershell
$modSet = gridforge mods build --game $game --mod airlocks=3860400405 --mod hoses=3860932818 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$modSet.catalog) { throw 'Mod profile failed' }
gridforge --catalog $modSet.catalog query airlocks:
```

The two aliases belong to this design. A bare item number uses `mod_<id>`. A local project can use `--mod "lab=$project"`. Dependencies resolve by project GUID before the requesting mod. Supply unpublished dependencies with `--local`. Duplicate identities, names within a mod, conflicting overrides and cycles are errors. To use a saved mod list, supply `--world <folder-containing-modlist.vrb>` instead of individual selections. This reads the list only. The world profile uses project GUID aliases and locally installed versions.

The cache lives under `%LOCALAPPDATA%/GridForge/profiles`. A profile records the installation, base catalogue, ordered projects and hashes of project metadata, assets, content and scripts. Use `--output <fresh-directory>` to stage a separate profile. Always select those with the global `--catalog` option. Keep `bindings.json`, the catalogue and all extracted data private.

## Author and deliver

Save this example as `dock.json`. Both connectors face away from the cargo container.

```json
{
  "schema": 2,
  "name": "ModDock",
  "mods": {
    "airlocks": {"workshop": "3860400405"},
    "hoses": {"workshop": "3860932818"}
  },
  "blocks": [
    {"kind":"airlocks:Standard","x":0,"y":0,"z":0},
    {"kind":"CargoContainer250","x":0,"y":0,"z":6},
    {"kind":"hoses:Hose150","x":2,"y":2,"z":16,"pose":"S"}
  ]
}
```

Schema 2 requires a nonempty `mods` map. Each entry specifies a string Workshop ID or project GUID and can pin a `sha256`. Use the exact block keys from the catalogue. Python's `document` emits the resolved dependency set with hashes. Schema 1 stays vanilla. The CLI resolves matching default profiles automatically. Select one explicitly if there are multiple matches. An exact native probe profile takes priority over an offline profile for the same requested mods.

```powershell
$env:GRIDFORGE_GAME = $game
gridforge mods check dock.json
gridforge mods lock dock.json --output dock.lock.json
gridforge validate dock.json --mounts --sdk $sdk
gridforge render dock.json --sdk $sdk --output views
gridforge export dock.json --sdk $sdk --output scripts
gridforge blueprint create dock.json --game $game --sdk $sdk --output dock
gridforge blueprint import dock --game $game --equipment --output review
gridforge mods check dock/gridforge-mods.json
```

Keep `gridforge-mods.json` with a blueprint and `Layout_<name>.mods.json` with its corresponding C# delivery. Each records the whole selected profile, including dependencies and overrides, plus the distinct mod block keys used. These are GridForge companions. Recipients need the participating mods activated in SE2. No third-party assets or scripts are packaged. For third-party blueprints without a manifest, pass `--catalog` explicitly. Unknown composites remain unknown. Use a matching profile for [editing](blueprints.md) and review any reported omissions.

After an update, check the old lock against installed projects with `gridforge mods check dock.lock.json`. Supply `--local` for unpublished projects. Missing, ambiguous and changed projects require review. Rebuild, compare snapshots with `gridforge diff`, revalidate and reimport the original blueprint. A new lock does not change an existing save.

## Evidence and limits

- The offline reader uses compiled definition sets for inheritance and generated occupancy and mount surfels for the referenced model. For a copied vanilla composite it can reuse an unchanged model slot. Occupancy is an axis-aligned envelope. Generated surfels can differ from runtime mount groups.
- A complete matching [native capture](native.md#mod-catalogue-capture) replaces the geometry using `mods build --log <private-log>`. Geometry overrides require this route. Scalar overrides such as PCU and supported device ratings follow the selected parent definitions. Unsupported deltas, new component schemas, unknown resource types and competing overrides may require further adapters.
- Textured rendering reads packaged static LOD 0 meshes and materials or an inherited vanilla mesh. Set `GRIDFORGE_GAME` for nonstandard installations. Script animation, custom shaders, separate moving subparts and packaged collision hulls are outside this renderer's coverage.
- Conveyor and docking checks use declared components and socket transforms. Ratings and manufacturing checks support recognised definition formats. Review missing equipment, power, weapon and recipe data. The [native paste check](native.md#blueprint-paste) covers structural compatibility with the selected mod definitions. Mod authors and players can test device behavior separately. Hose operation, docking logic and other custom scripts are outside GridForge’s acceptance criteria.
- See [verification](evidence.md) and [distribution boundaries](distribution.md).
