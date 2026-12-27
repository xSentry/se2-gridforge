---
name: gridforge
description: Update GridForge or create, revise, render and inspect Space Engineers 2 (SE2) grid assets such as ships, rovers, moon bases, stations and encounter structures. Use for standalone designs and for delivering finished layouts into mods.
---

## Installed mod blocks

After startup, use `$source/docs/mods.md` for Workshop and local block requests. Discover the requested projects, build a matching profile and use schema 2. Preserve dependency manifests and report unverified scripted behaviour. Do not mount every installed mod.

## Update GridForge

For an update request without design work, run `python -I -B "$env:LOCALAPPDATA\GridForge\source\tools\standalone.py" --update-only` in PowerShell. Report the returned update status and revision. A failed fetch leaves the latest version unknown. Stop here for update-only requests.

## Start every design request

Read the active project's instructions. Use the user installation even when a mod also has legacy tooling. Run this once per request in PowerShell, including after installation. The startup checks main for updates and refreshes the local block catalogue when needed. A missing cache can launch SE2 once in a disposable world. Respect any launch restrictions by passing `--offline`. Stop on failure, report what blocked setup and never retry a native run automatically.

```powershell
$source = "$env:LOCALAPPDATA\GridForge\source"
$session = python -I -B "$source\tools\standalone.py" | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$session) { throw 'GridForge setup failed' }
if ($session.update -eq 'unavailable') { Write-Warning 'Using installed GridForge. GitHub check failed.' }
Set-Location -LiteralPath $session.workspace
& $session.command query SlidingDoor
```

For installation into a project or work on an SE2 mod, **add** `--project "absolute path to the mod repository root"` to the Python command before the pipe. This registers the skill once in AGENTS.md. Omit it for standalone requests, unrelated folders, read-only reviews or when project edits are prohibited. Never register the toolkit itself. For a read-only project review copy the inputs into a private work folder first.

## Design and deliver

Read the updated `$source\skills\gridforge\SKILL.md` starting at “Start with the player's route”. Resolve its docs under `$source\docs`. Substitute `& $session.command` for every gridforge command. Retain the absolute command path for fresh shells. It always starts in the returned workspace. Use a unique subfolder for each design and revision. For custom generators use the returned Python and set GRIDFORGE_CATALOG and GRIDFORGE_SDK from the session when available. Without an SDK, report missing mesh and engineering evidence.

Keep plans, Python, dependencies, captures, diagnostics and staging in the private workspace. Give the user links to the editable plan and renders. For a mod, inspect its existing namespace, builders and save lifecycle. Copy only requested, reviewed outputs into the intended asset or simulation folder. Reuse a compatible runtime, avoid duplicate classes and preserve host-owned behavior. Never replace custom generators or migrate a consumer implicitly. If activation requires gameplay changes beyond the request, explain the required hook. Standalone work ends with external files. For native blueprints read `$source\docs\blueprints.md` and the blueprint instructions in the updated project skill. Create only in a fresh private staging directory. Review terminal groups with `blueprint import --equipment` and retain any gridforge-items.json companion.
