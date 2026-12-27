# Native checks and local catalogue

Finish the full feature and pass all applicable offline tests before launching SE2. Keep the 12-second limit per offline test including setup and cleanup. Batch native-only checks for the finished revision into one planned session outside that limit. Start again only for a necessary dependency such as a same-version reload or after fixing a failure and passing offline checks again. Never auto-retry or interrupt an occupied session. The Verify-Native.ps1 entry point stays offline.

## Catalogue

The [user skill](integration.md#agent-setup) requests just the catalogue phase with `-CatalogOutput <fresh absolute file>`. This runs the offline suite and compiler checks, launches one guarded disposable world, verifies cleanup and extracts 361 entries on supported retail 4.1.1.97. A different game version requires compatibility review before automated extraction. The full batch below additionally tests the doorway and reload.

Use an existing local catalogue or a completed matching probe log. No vanilla assets, game assemblies or extracted identifiers are shipped. For a first extraction, run the [native batch](#run-a-native-batch-from-a-clean-checkout) from a Git checkout. Reuse its catalog.json for subsequent projects on the same game build.

The [probe](../tools/probes/Catalog.cs) joins runtime prefab bounds and local group directions with server filenames through the Python extractor. Current source also enumerates group cells. A recorded older log has directions only. Input runs begin with `[GridForge] start` and end with `[GridForge] done`. Each mount row refers to its preceding prefab. Reject incomplete runs. Unknown names, missing files and changed counts need investigation.

```powershell
New-Item -ItemType Directory -Force local
gridforge extract $log "$game/GameData/Vanilla/Content" local/next.json --build 4.1.1.97 --expect 361
gridforge diff local/catalog.json local/next.json
$env:GRIDFORGE_CATALOG = (Resolve-Path local/next.json).Path
gridforge query DeckPanel250
```

`$game` is the installed SE2 root and `$log` an authorized local recording from that build. Use a fresh output filename. The build is caller-declared. The SHA-256 digest covers canonical block data and detects drift, without authenticating the source. Extraction processes Armors and Blocks only. Inspect missing and added entries even when the count agrees. The [mod probe comparison](evidence.md#installed-mod-profiles) matched generated surfel coordinates on seven variants. Other blocks need their own checks. Direction-only entries map to possible contact. A confirmed contact means opposing declared cells coincide geometrically. Damage, build-dependent mounting and engine retention still require native evidence.

## Compile offline

Use PowerShell 7.3+, a local installation and a Windows SDK capable of building net9.0-windows with the .NET 9 Desktop runtime. Install the wheel first. Run each line separately. The build case prepares the compiler. Other cases stage only the selected C# inputs in a temporary directory, print source hashes and remove the directory.

```powershell
./tools/Verify-Native.ps1 -GameDir $game -Case build
./tools/Verify-Native.ps1 -GameDir $game -Case catalog
./tools/Verify-Native.ps1 -GameDir $game -Case threshold
./tools/Verify-Native.ps1 -GameDir $game -Case spawn
./tools/Verify-Native.ps1 -GameDir $game -Case reload
```

The compiler uses the installed parser via reflection, generators and analyzers. Rebuild and recheck after an engine update. The two probe cases compile callback code. They cannot establish that the callback ran. For a custom consumer, set `$scripts` to the complete simulation source directory and `$bin` to the installation's Game2 directory.

```powershell
dotnet tools/Compiler/bin/Release/net9.0-windows/Compiler.dll $bin $scripts
```

## Native integration and archived observations

Copy the generated runtime and layout into the same simulation assembly. Resolve the session on the server. Pass perpendicular unit forward and up vectors. Queue mutation outside entity iteration. See [ThresholdProbe.cs](../tools/probes/ThresholdProbe.cs) for a disposable callback example. The host must own identity, activation, clearance, ownership and load reconciliation. Keep probes, teleports, scripted power changes and forced saves outside production.

`./tools/Verify-Native.ps1 -Replay $folder` expects a matching local archive. Its `manifest.json` contains build 4.1.1.97, a 32-character lowercase hexadecimal run token, a 40-character source revision and a files map of relative filenames to SHA-256. Include catalog.json, generated/Forge.cs, generated/Layout_Threshold.cs, Catalog.log, Threshold.log, Reload.log and five `GF-Threshold-<token>-<frame>.png` files for frames 440, 570, 900, 1180 and 1420. Each phase needs a matching .id file and launch record. Preserve original evidence. Never label a reconstructed event stream as native.

Review both doorway views before reading telemetry. Require one 33-block root, a powered opening, blackout with both lights and the door unsupplied, a rejected opening while unpowered, recovery and a same-build reload preserving pose, paint and the open door without a duplicate. Missing observations keep acceptance open. Use isolated owned worlds and verify cleanup after each phase.

## Run a native batch from a clean checkout

Use a Git checkout, Python 3.10+, PowerShell 7.3+, .NET 9 SDK and a licensed Windows Steam installation of SE2 4.1.1.97. Start Steam, leave SE2 closed and finish the feature first. Pass any affected consumer suites first. Run from the repository root in an activated environment.

```powershell
$game = Read-Host 'SE2 installation folder containing Game2'
./tools/Invoke-NativeBatch.ps1 -GameDir $game
```

This opt-in command checks a clean revision, runs the Python suite and compiles available cases before touching a world. Set GRIDFORGE_CATALOG to an absolute existing catalogue to preflight the example too. On first use its compilation requires the fresh catalogue. One batch uses three dependent starts. The first records definitions in an empty world. Python joins them with the local installation and compiles Threshold. The second loads that new assembly and records both views, light supply, door movement, blackout, recovery and an autosave. The third loads only that checkpoint to check persistence. There is no automatic retry. Each phase has a five-minute deadline and a unique world ID.

The printed local run directory contains catalog.json once extraction succeeds. Keep it private. After interruption check the exact phase marker, executable, project and command-line world ID before any cleanup. Preserve failed evidence. Never remove an unrelated world. Recheck a completed archive with Verify-Native.ps1 -Replay.

## Host-supplied builders

The default spawn export targets Windows retail 4.1.1.97. The installed 4.2.0.1565 Playtest analyzer rejects direct world spawn, setting motion and placement, partial progress and the original catalogue collector. No live Playtest launch was attempted. Keep each build’s definitions separate.

Use `gridforge export plan.json --target builder --output staged --namespace Example.Construction` for a host that already owns one configured GridBuilder per root. Include the two emitted files and call `Example.Construction.Forge.Fill_Plant(roots)` for a project named Plant. Supply distinct empty builders in project order. The method adds complete blocks and paint. The host chooses each root's transform and motion and is responsible for any subsequent engine operation. Once the new grids exist, call `Forge.Group_Plant(entities)` once in the same root order for terminal grouping. Generated spawn entry points call this automatically after building the grids. The helper resolves occupied cells, skipping unavailable or already grouped blocks. Pass `--no-auto-groups` to export without these calls. Standalone layout fragments and partial extensions do not manage groups. Partial construction is rejected. This interface cannot create a native blueprint file.

With the matching installation selected, use `./tools/Verify-Native.ps1 -GameDir $game -Case build` then `-Case builder`. The offline checker uses .NET 9 for retail and .NET 10 for the Playtest compiler. Threshold was compiled from the retail catalogue as an API compatibility fixture on both builds. A successful compile cannot establish definition identity or world loading in the Playtest.

## Mod catalogue capture

The offline profile builder can use a separate opt-in catalogue run for trusted projects. The runner stages only compiled Content under local project IDs. It leaves out Workshop service references and third-party scripts. Finish the offline checks first. Follow all session, ownership and cleanup rules above. Supply each exact local project file, dependencies first. The following example assumes the two project paths and installation have been resolved locally.

```powershell
$stage = $null
./tools/Invoke-NativeBatch.ps1 -GameDir $game -ModProject @($airlockProject, $hoseProject) -Evidence ([ref]$stage)
gridforge mods build --game $game --mod airlocks=3860400405 --mod hoses=3860932818 --log "$stage/Catalog.log"
```

This mode stops after the catalogue phase and keeps the log private. Use only a completed same-build, same-project capture. The parser checks for every indexed candidate and all vanilla blocks. Compare the resulting catalogue with the offline one. No installation, spawning test, independent review or player-save modification is implied.

## Blueprint paste

Use this opt-in check for a trusted, fully built, single-grid binary. It runs one standalone paste in a disposable empty world. Follow the [native batch prerequisites](#run-a-native-batch-from-a-clean-checkout). Close SE2 and keep Steam running. Use the same projects and load order as the blueprint's mod manifest. The runner resolves the cached profile or accepts an explicit `-PasteCatalog`. Omit `-ModProject` for a vanilla blueprint.

```powershell
$stage = $null
./tools/Invoke-NativeBatch.ps1 -GameDir $game -PasteBlueprint $folder -ModProject @($airlockProject, $hoseProject) -Evidence ([ref]$stage)
```

The runner imports the binary into private evidence, checks the selected projects, stages compiled Content without third-party scripts and temporarily copies the native files to a fresh `GF-Paste-<token>` directory in SE2's local blueprint library. It removes the owned world, temporary blueprint and staged mod content on exit. On interruption, reconcile both directories against `Paste.id` and verify process ownership before any cleanup. Keep captures, native files and logs private.

Inspect both player-height PNGs at frames 570 and 900 before checking telemetry. Look for missing geometry, unexpected orientation, floating parts and error overlays. Then run the verifier.

```powershell
python tools/check_paste.py verify $stage
```

The [probe](../tools/probes/PasteProbe.cs) uses SE2's client blueprint loader, bundle validation and the block placer's standalone placement request. The [verifier](../tools/check_paste.py) requires a new grid and matches each server block against the binary import by composite identity, minimum cell and forward/up axes, independent of enumeration order. This checks structural compatibility on the tested build and content. Menu interaction, placement on existing grids, subgrids, save/reload and mod-specific behavior are separate concerns.
