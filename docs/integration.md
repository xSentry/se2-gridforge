# Add GridForge to an SE2 mod

[GridForge](../README.md) · [Native setup](native.md) · [Agent workflow](../skills/gridforge/SKILL.md) · [Authoring contract](contract.md)

GridForge runs on the developer’s machine. The mod loads ordinary C# simulation scripts. Players install the mod as usual.

Section 4 of the [GridForge Community License v1.0](../LICENSE) lets you ship generated layouts and the exported `Forge.cs` runtime inside your mod. Keep the tool, agent skill, private installation and catalogue out of the mod. Check [third-party permissions](distribution.md) before sharing.

## Agent setup

Install once per Windows user. Check for Git, Python 3.10+ with pip, PowerShell 7.3+ and Steam retail SE2. Install missing developer prerequisites through the user's normal package manager when authorized. Native extraction requires the .NET 9 SDK and Desktop runtime. The optional matching Mod SDK supplies textures, meshes and equipment data. Leave licensed installations to Steam.

For “install and use in my project”, run the following in PowerShell from the intended repository root. For standalone work remove `--project $PWD.Path`. Use the same startup command on subsequent requests. A missing catalogue may launch the game once. When launches are restricted use `--offline`.

```powershell
$source = "$env:LOCALAPPDATA\GridForge\source"
if (!(Test-Path -LiteralPath $source)) {
    git clone --branch main https://github.com/xSentry/se2-gridforge $source
    if ($LASTEXITCODE) { throw 'GridForge clone failed' }
}
$session = python -I -B "$source\tools\standalone.py" --project $PWD.Path | ConvertFrom-Json
if ($LASTEXITCODE -or !$session) { throw 'GridForge startup failed' }
& $session.command query SlidingDoor
```

Read `~/.agents/skills/gridforge/SKILL.md` directly if discovery hasn't refreshed. Continue the current request with the returned session. Keep the absolute command path for new shells. Use `& $session.command` in place of `gridforge` below. Relative inputs and outputs resolve inside `$session.workspace`. Keep each design in its own folder there. Copy only finished deliverables into a mod. Reuse an existing compatible runtime and preserve gameplay unless changes are requested.

**Update only** with `python -I -B "$env:LOCALAPPDATA\GridForge\source\tools\standalone.py" --update-only`. The command refreshes dependencies and the user skill without opening SE2, reading its catalogue or registering a project. It reports `updated` or `current` with the installed revision. A failed GitHub check returns a nonzero exit code. Normal design startup can continue with `unavailable` and a warning. A managed checkout with unpublished commits stops for review.

**Local installation** is also possible using a trusted local GridForge checkout and its committed main branch. Run this once from that checkout instead of the GitHub clone above. Return to the mod root for project registration, or omit `--project` for standalone work.

```powershell
$source = "$env:LOCALAPPDATA\GridForge\source"
if (Test-Path -LiteralPath $source) { throw 'Use the existing installation' }
git clone --no-hardlinks --branch main . $source
if ($LASTEXITCODE) { throw 'GridForge clone failed' }
git -C $source remote set-url origin https://github.com/xSentry/se2-gridforge
if ($LASTEXITCODE) { throw 'Could not configure GridForge updates' }
```

- **Updates** fetch the official main branch once per skill invocation and fast-forward the dedicated checkout. This runs upstream code. Local edits or divergent history stop setup. Network failure warns and uses the installed revision. Dependencies install into a private environment on first use and after packaging changes.
- **Discovery** searches Steam libraries for retail SE2 and the Mod SDK independently. Override with `GRIDFORGE_GAME` or `GRIDFORGE_SDK`. Check SDK compatibility before relying on renders. The last successful paths are in `%LOCALAPPDATA%\GridForge\current.json` for offline consumers.
- **Catalogue** keys include the Steam build ID when available, simulation DLL version and bytes, and server definitions. A cache miss runs the [guarded probe](native.md#catalogue) once. A trusted snapshot from this exact installation can seed an empty cache with `--catalog <file>`. The build and digest must validate. Keep previous versions private. Never retry a failed native run automatically.
- **Offline** use `--offline` to skip Git fetch and game launches. Install dependencies beforehand since a missing environment can still require pip. Tests and packaging should use existing files directly.
- **Projects** get a marked paragraph in the root AGENTS.md. Existing text is preserved. Remove that paragraph to unlink and omit `--project` on future calls. Each collaborator installs the user skill once. Retire a previous project-local skill after checking for local edits so it doesn't shadow the global skill.

## Legacy per-project setup

Use this only to maintain an existing local installation. For new work follow [agent setup](#agent-setup).

Open PowerShell in your **mod repository**, with a sibling checkout named `se2-gridforge`. Use Python 3.10+ and [a catalogue from your game build](native.md#catalogue). Substitute an absolute path to the setup script if your repositories live in different directories.

```powershell
$catalog = Read-Host 'Full path to catalog.json'
python ..\se2-gridforge\tools\setup_agent.py . --live --catalog $catalog
.\.gridforge\gridforge.cmd inspect --help
.\.gridforge\gridforge.cmd query SlidingDoor
```

With `--live` the local Python environment reads the sibling source and runtime on every new command. Windows directory junctions expose the shared skill and docs. Changes there affect every linked project. Treat these directories as read-only in a consumer. Keep each project's own catalogue, plans, review output and integration separate. Reopen long-lived Python processes and reread the skill after updates. No reinstall is needed for routine source edits. A checkout must remain available at its original path. Omit `--live` for a private snapshot. Setup verifies managed files before replacing one mode with the other.

Supply `--sdk <absolute-sdk-folder>` for [conveyor validation](engineering.md#trace-supplies-before-adding-the-shell) even if no images are needed. This uses the standard library. For [mesh and material previews](render.md), install the optional render extra first. Run setup with that Python and add `--sdk <absolute-sdk-folder>`. Repeat the flag on refresh. The wrapper also supplies this location to [mobility checks](mobility.md). The [design guide](design.md) and silhouette comparison work in both configurations.

| Project file | Purpose |
| --- | --- |
| `.agents/skills/gridforge/SKILL.md` | Instructions a project-aware agent can discover when asked to design an SE2 grid |
| `.gridforge/gridforge.cmd` | Local command with the catalogue path configured. Works in a new shell without activating a virtual environment |
| `.gridforge/venv/` | Isolated tools for this checkout. Keep the environment and local paths out of commits |

Open the mod root in a fresh agent session. Try the [salvage encounter brief](../README.md#make-something). For agents that read project instructions, you can add this paragraph to the mod’s existing `AGENTS.md`.

```text
For Space Engineers 2 layouts, read .agents/skills/gridforge/SKILL.md.
Run .\.gridforge\gridforge.cmd from the mod root. Keep source plans in Plans/
and stage each review in its own local directory. Inspect the images and
report, preserve existing gameplay hooks and run the mod's offline tests.
```

**Example follow-up for an existing encounter**

```text
Use GridForge to review Plans/plant.json. Keep the geometry of the parked
vehicle. Trace the route from the door to the service panel. If a block
prevents access, identify its root and row, then fix it in a copy. Compare
the two reports and cutaways. Stage a replacement layout using the existing
namespace. Leave the live mod and saves untouched.
```

The agent can inspect PNGs and JSON directly without controlling a browser. Use separate review folders for each revision. Run this from the mod root with an existing plan.

```powershell
.\.gridforge\gridforge.cmd inspect Plans/plant.json --mounts --isolated --cut 14 --output local/review-01
```

Start with `report.json`. Check the declared scenarios and issues, then compare `sheet.png` with the approach and maintenance requirements. Use `preview.html` for interactive inspection. Invalid inputs may produce only diagnostics. An empty set of scenarios leaves walkability, power and other engineering questions open.

**If discovery fails**, explicitly ask the agent to read the skill file and run the local command. If the command is missing, verify the project root and rerun setup. Rerun with the original flags after changing the catalogue location, SDK or Python environment, and to refresh a private snapshot. Preserve unrelated files on a setup conflict. Each collaborator configures their own local environment.

**What you can build** includes editable JSON plans, Python generators and C# for your simulation assembly. The agent can write encounter behavior in your mod separately. GridForge does not export a file for SE2’s native blueprint menu. See [blueprint feasibility](blueprints.md).

## 1. Set up a separate project manually

Skip this section if you used agent setup. Substitute `.\.gridforge\gridforge.cmd` for `gridforge` in the later commands.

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
gridforge inspect Plans/plant.json --mounts --isolated --output local/views --cut 14
if ($LASTEXITCODE) { throw 'Review inspection diagnostics before export' }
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
