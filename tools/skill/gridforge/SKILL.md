---
name: gridforge
description: Update GridForge or create, revise, render and inspect Space Engineers 2 (SE2) ships, rovers, bases, stations and blueprints using vanilla or subscribed Steam Workshop blocks. Includes crew interiors, conveyors, production, storage and power for standalone designs and mod layouts. Design and test moving subgrids with hinges, pistons and rotors.
---

## Update GridForge

For an update request without design work, run `python -I -B "$env:LOCALAPPDATA\GridForge\source\tools\standalone.py" --update-only` in PowerShell. Report the returned update status and revision. A failed fetch leaves the latest version unknown. Stop here for update-only requests.

## Use the shared skill

Read the active project instructions. Use `$env:LOCALAPPDATA\GridForge\source` as `$source`. Every agent must follow “Mandatory full reading” in `$source\skills\gridforge\SKILL.md` before working on the request. Read the entire shared skill, README, architecture and every Markdown file under `$source\docs`. Recover truncated ranges. This applies to concepts, builds, edits and inspections. For concepts read directly without setup, registration or file creation. For session work read from the updated source immediately after startup.

Follow “Require two independent reviews” in the shared skill. Before building, iterate the plan with both directors until they agree. Planning and plan reviews never count toward the vehicle or space station limit. Start the checklist with a fresh pair at blockout. Each director reads all guidance and uses only their own checklist. Bring in a fresh Art Director at final review and retain Engineering. Use `docs/landing-gear.md` to decide from the mission whether each ship needs gear before blockout. Ships that never touch down may omit it. Treat extensions between hull and stock gear and all magnetic landing feet as custom assemblies. Reject plain support towers. For space stations apply the shared base and habitation rules and `docs/stations.md`. Vehicles and space stations require all applicable subscores at 10/10 with eight paired rounds total across blockout and final review. Report any shortfall. Reviewers never delegate.

For a build, edit or inspection use the user installation even in a project with legacy tools.

For a local installation with committed changes ahead of the published main branch, use `--offline` for design sessions while the local revision is unpublished. Leave the updater’s protection of local commits intact. Once the installed revision is on the published main branch, resume normal startup.

Run this once per request in PowerShell, including after installation. The startup checks main for updates and refreshes the local block catalogue when needed. A missing cache can launch SE2 once in a disposable world. Respect any launch restrictions by passing `--offline`. Stop on failure, report what blocked setup and never retry a native run automatically.

```powershell
$source = "$env:LOCALAPPDATA\GridForge\source"
$session = python -I -B "$source\tools\standalone.py" | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$session) { throw 'GridForge setup failed' }
if ($session.update -eq 'unavailable') { Write-Warning 'Using installed GridForge. GitHub check failed.' }
Set-Location -LiteralPath $session.workspace
```

For installation into a project or changes to an SE2 mod repository, **add** `--project "absolute path to the mod repository root"` to the Python command before the pipe. This registers the skill once in AGENTS.md. Omit it for standalone requests, unrelated folders, read-only reviews or when project edits are prohibited. Never register the toolkit itself. For a read-only project review copy the inputs into a private work folder first.

After the full reading, use “Show a design to the user” in `$source\docs\workflows.md` for viewing alone. For design follow “First build inspection” in `$source\docs\design.md` for Workshop builds, real-world examples, relevant comparisons with other games and the full catalogue. Use `& $session.command` for `gridforge` and keep the absolute command for fresh shells. Each invocation starts in the session workspace.

Use the returned Python, game, SDK and selected catalogue for custom generators. Set `GRIDFORGE_GAME`, `GRIDFORGE_SDK` and `GRIDFORGE_CATALOG` accordingly. Use a unique subfolder for each revision. Report missing mesh and engineering evidence if the SDK is unavailable.

## Preserve the workspace

For modded designs follow “Use subscribed blocks in blueprints” in `$source\docs\workflows.md` and `$source\docs\mods.md`. Use `$session.game` and `$session.sdk` for the roots and `& $session.command --catalog $modSet.catalog` for the selected profile. Keep vanilla work on the original catalogue.

Keep plans, scripts, dependencies, captures, diagnostics and staging private. Link editable designs and previews. Only copy requested, reviewed outputs into a mod. Preserve the host namespace, runtime, generators and save lifecycle. Explain any unrequested hooks needed for activation. Never migrate implicitly.
