# Local catalogue and native verification

Target Windows, retail 4.1.1.97, a local SE2 Mod SDK project and a .NET SDK able to build net9.0-windows with the .NET 9 Desktop runtime. Use a licensed installation. The compiler reads retail DLLs directly and relies on a non-public parser signature. Check [distribution and tooling restrictions](distribution.md) before using or sharing tooling. Recheck on every game change.

## Run the standalone acceptance test (experimental)

Use a clean checkout, Python 3.10+, PowerShell 7.3+, Steam running and SE2 closed. Reserve the game for this run. Keep other test runners idle through all three launches. Set `$game` to the absolute installation root. The following example uses uv to build the wheel and install it without network access after the build.

```powershell
git status --short
uv venv --python 3.10 .venv
.\.venv\Scripts\Activate.ps1
uv build --wheel
uv pip install --offline (Get-ChildItem dist/*.whl).FullName
python -I -m unittest discover -s tests -v
./tools/Verify-Native.ps1 -GameDir $game
```

The runner reads the local vanilla project identity and creates two temporary mod projects in a unique folder under `local/`. Neither project is installed. It creates fresh, uniquely named copies of EmptyWorld for the catalogue and Threshold. After the save it loads a clone of the new checkpoint with the same project. An already running game blocks each launch. The runner matches the executable, project and run ID before stopping its own lab processes. It removes its disposable saves and keeps the local evidence directory private.

Read the player-height PNGs first, then compare them with the main logs. The filenames use client callback counts. Server tick counts can differ. The automated checker verifies PNG signatures only. Rerun it with `python tools/check_trial.py <evidence-folder>`. A complete run also leaves `catalog.json`, the generated source and a private checkpoint there. Set `GRIDFORGE_CATALOG` to that exact catalogue for subsequent offline work.

If interrupted, use the phase .id files, matching launch arguments and main log to identify only this run. Confirm the associated session has closed before removing any remaining matching clone under the SE2 SaveGames directory. Never use wildcard deletion. Leave unrelated worlds and active sessions untouched.

## Manual bootstrap

1. Install the Python package from the repository root. Set `$game` to the installation directory containing Game2 and GameData. Run `python tools/check_native.py $game --probe-only`. This builds the local compiler and checks the catalogue script. It does not start SE2.
2. Use a fresh mod project created with the [official SDK](https://2.spaceengineersgame.com/modding-guides/) and its vanilla dependency. Put **only** `tools/probes/Catalog.cs` in its `Scripts/Simulation` directory. Keep this scratch project separate from production. Use a uniquely named disposable EmptyWorld clone with a player and simulation scripts enabled. Never point a probe at a player save. If another game is open, defer the launch.
3. For an existing isolated lab, mount the scratch project via `-loadScripts` and `-projectPaths:"<absolute .vrgproj>"`, set `-globalProjectDirs:"<game>\GameData";"<game>\VRage\GameData"` and `-start:<owned-world-id>`. These are historical retail launch options. The automated runner uses these options internally. Record the owned ID and process before testing.
4. The callback runs on its 100th character movement update. Look for `[GridForge] start` through `[GridForge] done` in the matching main log under `%APPDATA%\SpaceEngineers2\Temp\Logs`. A loading screen or compiler success alone gives no catalogue. Set `$log` to that exact log path and close only the owned session.

```powershell
New-Item -ItemType Directory -Force local
gridforge extract $log "$game/GameData/Vanilla/Content" local/catalog.json
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
gridforge query DeckPanel250
python tools/check_native.py $game
```

Extraction refuses an existing output. Write a new path for an update. The join ignores runtime IDs without a matching server file and vice versa. A partial join can succeed. Check the count, required names and dimensions against the previous build. Keep the log, build number and catalogue hash local. The historical count was 361. The full check compiles the catalogue driver, Threshold alone and Threshold with the spawn driver in temporary staging folders.

## Integrate a layout

Run `python examples/threshold.py`. Copy the two exported files to a clean mod's `Scripts/Simulation`. Use one copy of Forge per namespace. In a server simulation callback, obtain the session from the player entity, derive perpendicular unit forward and up vectors, and queue mutations outside iteration. The [spawn probe](../tools/probes/ThresholdProbe.cs) is a complete example. Its core call is

```csharp
var roots = GridForge.Generated.Forge.Spawn_Threshold(host, position, forward, up);
```

The host owns terrain and clearance tests, identity, ownership, activation and save/load reconciliation. Check persisted identifiers before spawning, including after destruction. A static tick counter resets with process lifetime. It is suitable only for the disposable probe.

To check other layouts after building the compiler, point `$scripts` at the simulation directory containing your runtime, layout and calling code.

```powershell
$bin = Join-Path $game Game2
dotnet run --no-build --project tools/Compiler -c Release -- $bin $scripts
```

## Live acceptance criteria

In a second fresh scratch project stage the default export plus `ThresholdProbe.cs` only. Start a new empty clone. Expect a single attempt after 180 callbacks, ten metres ahead of the player. A populated world should log a skip. Require `spawn returned roots=1 blocks=33` and no simulation errors. Verify later that all blocks remain on one root. Capture the doorway from both sides at player height, operate it, interrupt battery supply, check lights and door, restore supply and retest. Save, reload the same version and confirm one unchanged root without duplicate creation. Track exact IDs, close only owned sessions, remove only verified disposable copies and confirm cleanup. Record build, revision, scenario, result and limitations without publishing raw logs or game files.
