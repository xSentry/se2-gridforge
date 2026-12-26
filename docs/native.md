# Native checks and local catalogue

The current test budget is 12 seconds per test including setup and cleanup. Retail startup exceeds it. **Do not launch the game for these checks.** The former real-time launcher has been retired. The PowerShell entry point now compiles one case or reads recorded evidence and never writes to the save list.

## Catalogue

Use an existing local catalogue or a completed matching probe log. No vanilla assets, game assemblies or extracted identifiers are shipped. Without a local catalogue or prior log only synthetic tests and the catalogue compiler case are available. This is a first-use limitation.

The [probe](../tools/probes/Catalog.cs) joins runtime prefab bounds and local group directions with server filenames through the Python extractor. Current source also enumerates group cells. A recorded older log has directions only. Input runs begin with `[GridForge] start` and end with `[GridForge] done`. Each mount row refers to its preceding prefab. Reject incomplete runs. Unknown names, missing files and changed counts need investigation.

```powershell
New-Item -ItemType Directory -Force local
gridforge extract $log "$game/GameData/Vanilla/Content" local/next.json --build 4.1.1.97 --expect 361
gridforge diff local/catalog.json local/next.json
$env:GRIDFORGE_CATALOG = (Resolve-Path local/next.json).Path
gridforge query DeckPanel250
```

`$game` is the installed SE2 root and `$log` an authorized local recording from that build. Use a fresh output filename. The build is caller-declared. The SHA-256 digest covers canonical block data and detects drift, without authenticating the source. Extraction processes Armors and Blocks only. Inspect missing and added entries even when the count agrees. Runtime cell enumeration has compiled but its native coordinate convention remains unconfirmed. Direction-only entries map to possible contact. A confirmed contact means opposing declared cells coincide geometrically. Damage, build-dependent mounting and engine retention still require native evidence.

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

Review both doorway views before reading telemetry. Require one 33-block root, a powered opening, blackout with both lights and the door unsupplied, a rejected opening while unpowered, recovery and a same-build reload preserving pose, paint and the open door without a duplicate. Missing observations keep acceptance open. Future automated collection requires a proven accelerated path, isolated owned worlds and verified cleanup within the same time budget.
