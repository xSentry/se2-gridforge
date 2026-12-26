# Add GridForge to an SE2 mod

[GridForge](../README.md) · [Native setup](native.md) · [Agent workflow](../skills/gridforge/SKILL.md) · [Authoring contract](contract.md)

GridForge runs on the developer’s machine. The mod loads ordinary C# simulation scripts. Players install the mod as usual.

## 1. Set up a separate project

Open PowerShell in your mod repository. Use Python 3.10 or later. These examples assume a sibling checkout named `se2-gridforge`. An absolute wheel path works anywhere.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --no-index ..\se2-gridforge\dist\se2_gridforge-0.1.0.dev1-py3-none-any.whl
gridforge poses
```

If you only have the source, replace the install line with `python -m pip install ..\se2-gridforge`. Reinstall after an upgrade. No public package index is assumed.

**First use** requires a catalogue from your licensed installation. Use the [native batch](native.md#run-a-native-batch-from-a-clean-checkout) in the toolkit checkout or [extract from your completed probe log](native.md#catalogue). Back in the mod shell, point to the resulting private file. The wheel alone cannot collect definitions from SE2.

```powershell
$env:GRIDFORGE_CATALOG = (Resolve-Path (Read-Host 'Path to catalog.json')).Path
gridforge query SlidingDoor
```

## 2. Author a site and inspect it

Use a fresh filename for generation. Keep the resulting plan as your editable source. After editing, repeat validation through export.

```powershell
New-Item -ItemType Directory -Force Plans,local | Out-Null
gridforge generate Plant Plans/plant.json --seed 23
gridforge validate Plans/plant.json
gridforge analyze Plans/plant.json --isolated
gridforge preview Plans/plant.json --output local/views --cut 14
gridforge export Plans/plant.json --mounts --isolated --namespace Example.Construction --output local/generated
```

Open [the preview guide](preview.md) alongside `local/views/preview.html`. Check the entrance, controls, maintenance side and vehicle exit. Review diagnostics before copying any output. An agent can read the [skill](../skills/gridforge/SKILL.md), use `gridforge schema` and return a candidate plan and preview for review. Keep the original plan until the candidate passes.

## 3. Connect the server

Copy the reviewed `local/generated/Forge.cs` and `local/generated/Layout_Plant.cs` into the mod’s `Scripts/Simulation` directory. Include one runtime per namespace. Keep other layouts in separate files. Generate into staging to avoid overwriting hand-written code. Change the namespace consistently in the export and call site.

Inside an existing server-side placement callback, use a session, a world position in metres and perpendicular unit vectors for the forward and up axes.

```csharp
var roots = Example.Construction.Forge.Spawn_Plant(host, position, forward, up);
```

Call once on the simulation queue after checking clearance and reserving the site. Plant returns two roots, the structure and the vehicle. Record both identities against a persistent site key. Reconcile them on reload before queuing any more work. Handle a missing or destroyed vehicle according to your gameplay rules. Blindly rerunning the builder can duplicate a site.

The [disposable Threshold example](../tools/probes/ThresholdProbe.cs) demonstrates the queue and transform. Its teleports, empty-world assumptions, capture code and forced saves belong only in the lab.

## 4. Verify and maintain

Compile the complete mod against the installed game. Pass all offline checks before grouping outstanding native checks in a fresh disposable world. Keep the toolkit version, seed, Python version and catalogue digest with the build record. Recheck catalogue changes with `gridforge diff`. Exclude virtual environments, private catalogues, screenshots, logs and lab scripts from the mod.

**Hostile Frontiers** imports the shared Python package through `Tools/GridForge/forge.py`. A sibling checkout takes precedence over an installed wheel. The adapter supplies the campaign catalogue, patrol exclusions, identifiers and deferred spawning. The campaign owns encounter life cycles. Its contributors can run `python Tools/GridForge/inspect_site.py 8` and `./Test.ps1 -Quick` from the campaign root. New projects can use the two-file export above without copying this adapter.
