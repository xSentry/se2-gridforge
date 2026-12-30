---
name: gridforge
description: Update GridForge or create, revise, render and inspect Space Engineers 2 (SE2) ships, rovers, bases, stations and blueprints using vanilla or subscribed Steam Workshop blocks. Includes crew interiors, conveyors, production, storage and power for standalone designs and mod layouts.
---

## Update GridForge

For an update request without design work, run `python -I -B "$env:LOCALAPPDATA\GridForge\source\tools\standalone.py" --update-only` in PowerShell. Report the returned update status and revision. A failed fetch leaves the latest version unknown. Stop here for update-only requests.

## Start a design

For design work at any scale, including concepts, start with the player's approach, task and exit. Follow “Build the detail into the first model” before sketching alternatives. Use the same Workshop research and catalogue survey when following the project skill.

For a local installation with committed changes ahead of the published main branch, use `--offline` for design sessions while the local revision is unpublished. Leave the updater’s protection of local commits intact. Once the installed revision is on the published main branch, resume normal startup.

For a concept-only brief, read “Plan a working shift”, “Choose a footprint that fits the brief” and “Finish the details” in `$env:LOCALAPPDATA\GridForge\source\docs\design.md`. Describe how the layout serves the task and which details express the chosen identity. Describe checks as proposed and mark assumed dimensions and capacities. Skip setup, project registration and file generation. For a build, edit or inspection, start the session as follows.

Read the active project's instructions. Use the user installation even when a mod also has legacy tooling. Run this once per request in PowerShell, including after installation. The startup checks main for updates and refreshes the local block catalogue when needed. A missing cache can launch SE2 once in a disposable world. Respect any launch restrictions by passing `--offline`. Stop on failure, report what blocked setup and never retry a native run automatically.

```powershell
$source = "$env:LOCALAPPDATA\GridForge\source"
$session = python -I -B "$source\tools\standalone.py" | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$session) { throw 'GridForge setup failed' }
if ($session.update -eq 'unavailable') { Write-Warning 'Using installed GridForge. GitHub check failed.' }
Set-Location -LiteralPath $session.workspace
& $session.command query SlidingDoor
```

For installation into a project or changes to an SE2 mod repository, **add** `--project "absolute path to the mod repository root"` to the Python command before the pipe. This registers the skill once in AGENTS.md. Omit it for standalone requests, unrelated folders, read-only reviews or when project edits are prohibited. Never register the toolkit itself. For a read-only project review copy the inputs into a private work folder first.

## Open an existing design

When asked to show or open designs, run `& $session.command view <design-folder> --detach` with the matching catalogue and SDK. Pass one trusted folder to discover plans, imports and native blueprints recursively. For just one design, pass the file or native folder. Use `--game <root>` for native data if the session has no game path. Confirm the returned model count and mention Models and R to rescan.

For a clickable chat button run `& $session.command view <design-folder> --link` and use the exact returned `url` as the Markdown target. Mention the eight-hour lifetime on this PC. Never label a script, shortcut or source file as a viewer launch link. If link creation fails, use direct launch and report the result. Skip custom galleries and design passes for viewing-only requests.

## Discover subscribed mods for blueprints

Use `$game = $session.game` and `$sdk = $session.sdk`. For requested Workshop blocks, existing modded blueprints or a named world's mods, read “Use subscribed blocks in blueprints” in `$source\skills\gridforge\SKILL.md` and `$source\docs\mods.md` before planning. Start with `& $session.command mods list` and `& $session.command mods search <term>`. Inspect matching IDs, select only the intended mods and dependencies, then follow the profile, schema 2 and reimport steps there. Use `& $session.command --catalog $modSet.catalog` as the command prefix for the selected profile. Keep the session's vanilla catalogue for unmodded designs. Preserve `gridforge-mods.json` with the blueprint and report the required mods. A standalone blueprint using subscribed blocks needs no `--project`.

## Build the detail into the first model

For **every design at every scale**, including concepts, redesigns, layout changes and detailing passes, follow “First build inspection” in `$env:LOCALAPPDATA\GridForge\source\docs\design.md` before choosing geometry. Keep a limited refit within scope. Skip design research for viewing, diagnosis or mechanical edits alone. For concepts use an existing matching catalogue without setup and give the decisions in chat. Report any missing evidence.

1. Automatically search the public [SE2 Steam Workshop](https://steamcommunity.com/app/1133870/workshop/) by role and scale. Check **Total Unique Subscribers** and **Top Rated All Time**. Inspect relevant blueprint images, link the sources and extract general principles. Design independently from the player's task. Never copy a design, trace a silhouette or import a reference. Respect offline and no-web requests. Disclose unavailable searches or images.
2. Run unfiltered `gridforge query` (`& $session.command query` in a user session) for the active vanilla or selected mod profile. Review **every key and size** in batches through the final entry. Record profile and count. Recheck after profile changes. Shortlist equipment, supports, fittings and trim for each distinct area. Check exact keys, poses, mounts, clearance and SDK meshes before repeating a section.
3. Compare slope lengths, half blocks, corners and inverses at real joins. Choose light or heavy armour by exposure, protection needs and mass budget. Test a competing section with the fittings installed. Check the smallest interface as carefully as a whole deck. Inspect repeat boundaries, ends and undersides.
4. Before delivery compare the actual placements with the shortlist. Fix generic or unfinished areas and repeat affected checks. Show which reference principle you adapted, how the design differs, and one concrete block choice that beat an alternative. Keep the area decisions with the sketch.

Inspect the nose, both flanks, cab, work end and underside at suit height. Look for an armour placeholder where a protected lamp, truss, vent insert, handrail, tread, terminal, breaker, extinguisher, case, cable bend or pipe assembly could explain how this machine works. Fit the appropriate parts, trace each to its mount or destination, and finish the surrounding edges. Use varied hardware, structural shapes and small trim together. Keep quiet panels beside controls. A number of distinct block types alone cannot establish quality.

**Diagnose the first pass**

- When a build feels toy-like, check the scale of the glazing, supports, edge thickness and repeated shapes against a suited person. Reduce oversized trim. Preserve useful gaps and vary the depth of neighbouring surfaces. Check stance, wheel travel and how the load reaches the ground.
- When a face looks unfinished, decide what needs to admit air, light or material, what must resist impact and what a worker needs to reach. Use the appropriate stock fittings. Recess exposed hardware, support it and end its trim at a joint. Check the same standard on the hidden side and underside.
- When the role is ambiguous, make the working equipment visible on the normal approach. Change a misleading outline before adding stripes or labels. Express ownership through construction, protection and maintenance choices as well as paint.
- When a detail masks a control, move the obstruction or change the approach. Check that both boots have support and the torso and helmet fit. Aim and test reach from that same stance. Try an adjacent miss with the neighbouring fitting present. Recheck the driver’s view, clearance and the supply path after each change.

Use reference art for character, stance and job. Correct distorted proportions using a suited operator, real machinery, payload and travel. Never turn image ratios into acceptance targets. Compare raw front, rear, both sides, top and underside, then clay, silhouette, driver and worker views. If the role is unclear at distance or the model looks like a toy, fix the shape and hardware before enhancing the render. Apply “First build inspection” in `$source\docs\design.md` and the host’s review rules.

## Design and deliver

For new builds and layout changes, apply “Plan a working shift” and “Choose a footprint that fits the brief” in `$source\docs\design.md` before settling on a hull or footprint. Derive furnished spaces, supply routes and power needs from the mission and crew even when the prompt only names the build. Question habitual design choices. Reuse a footprint when it suits the brief. Use the stated or inferred identity to shape the structure and decoration. Follow “Finish the details” and check the finished interior and systems together.

Read the updated `$source\skills\gridforge\SKILL.md` starting at “Start with the player's route”. Resolve its docs under `$source\docs`. Substitute `& $session.command` for every gridforge command. Retain the absolute command path for fresh shells. It always starts in the returned workspace. Use a unique subfolder for each design and revision. For custom generators use the returned Python and set GRIDFORGE_GAME and GRIDFORGE_SDK from the session and GRIDFORGE_CATALOG from the selected profile or vanilla session. Without an SDK, report missing mesh and engineering evidence.

Keep plans, Python, dependencies, captures, diagnostics and staging in the private workspace. Give the user links to the editable plan and renders. For a mod, inspect its existing namespace, builders and save lifecycle. Copy only requested, reviewed outputs into the intended asset or simulation folder. Reuse a compatible runtime, avoid duplicate classes and preserve host-owned behavior. Never replace custom generators or migrate a consumer implicitly. If activation requires gameplay changes beyond the request, explain the required hook. Standalone work ends with external files. For native blueprints read `$source\docs\blueprints.md` and the blueprint instructions in the updated project skill. Create only in a fresh private staging directory. Review terminal groups with `blueprint import --equipment` and retain any gridforge-items.json companion.
