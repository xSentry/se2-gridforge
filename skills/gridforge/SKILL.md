---
name: gridforge
description: Use GridForge for Space Engineers 2 and SE2 requests involving ship design, rovers, stations, buildings, blueprints, NPC schedules, patrols, encounter layouts, block placement, cutaways or offline renders. Compare shapes, render local SDK meshes, inspect images and diagnostics, revise plans and export simulation C#.
---

## Find the project tools

Work from the consuming mod root. Read its project instructions and identify existing layout scripts, catalogue choices and host integration. On Windows prefer `.\.gridforge\gridforge.cmd` for every `gridforge` command below. It selects this project’s environment and local catalogue in each new shell. For example, check `.\.gridforge\gridforge.cmd inspect --help` and `.\.gridforge\gridforge.cmd query SlidingDoor`.

If the wrapper is absent, use the project's installed `gridforge` command with `GRIDFORGE_CATALOG` or `--catalog <file>` before the command. In a checkout next to the mod, setup is `python ..\se2-gridforge\tools\setup_agent.py . --catalog <absolute-path>` from the mod root. Use a matching, authorized local catalogue. If none exists, explain the missing input and use only synthetic tests. Never manufacture GUIDs or infer dimensions from names.

Treat an offline blueprint request as an editable GridForge plan unless the user specifically requires a native file. No SE2 blueprint importer or writer is available. The tool produces occupied-volume drawings, optional local SDK renders, diagnostics and C# builders. The host owns NPCs, objectives, identity, placement and reload behavior.

## Start with the player's route

Identify approach direction, gate, work position, maintenance side and exit. Reserve a turning area and wheel sweep. Separate moving roots from foundations. Describe what should fail after losing the battery, closing a door or removing a support. Work in a new local project file and preserve the original.

Run `gridforge poses` and `gridforge schema`. Use `gridforge query <substring> --face Up` for exact keys, including trailing spaces. Compare versions with `gridforge diff old.json new.json`. Check the active environment and tool version if commands are missing.

## Design before detailing

Read `.gridforge/docs/design.md` and `.gridforge/docs/render.md` in a managed project or `docs/design.md` and `docs/render.md` in the checkout. For a new design, translate the brief and references into an identifiable unpainted silhouette, a structural rule, the largest deliberate gap and the first place the player should look. Name the worst viewing angle. Keep the payload, clearances and player task fixed.

Build three different arrangements of the main volumes before finishing one. Compare existing and revised plans for a focused edit. Run `gridforge compare local/a.json local/b.json local/c.json --output local/choices.png` and **open the PNG**. Read the silhouettes before colour. A new seed, stripe or tiny antenna rarely changes the design. Say what wins and what each alternative sacrifices. Revise the weakest view with a structural change, then use slopes, corners, recesses, service detail and restrained colour to reinforce it. Keep working faces legible and large surfaces quiet. Respect a user-specified shape or scope.

With the optional renderer configured, run `gridforge render local/winner.json --output local/mesh-01`. Inspect the eight views and `render.json`. Use `--root` for small vehicles. Repeat `--view 35 22 --view 145 22` for matched comparisons and `--look 0 4 36 0 3 23` with actual eye and target cells for the player approach, work and exit. Look for wrong slope direction, floating details, blocked windows, wheel clipping and unfinished backs. Repair visible misses, repeat the cameras, and keep before/after evidence. Explain any unresolved fallback. Never call a box preview a mesh render or an SDK render an in-game screenshot.

## Choose a starting point

- For a custom ship, station, encounter or vehicle start from the required machinery and routes. The courier studies in `examples/courier.py` illustrate the process. Do not treat them as flight-ready or reuse the same silhouette for unrelated briefs.
- For a seeded control room, storage, landing pad and parked vehicle, use `gridforge generate Plant local/plant.json --seed 23` as a functional baseline. Its seed varies service side, doors and accent. Compose the final architecture separately. See `docs/components.md`.
- For custom structures use `from gridforge import Plan`. N faces −Z with +Y up. One metre spans four cells. `p.deck(x,-1,z,width,depth)` counts 10-cell tiles. Place equipment at Y = 0. `p.put(kind,x,y,z,"Steel","N")` takes the minimum occupied corner and computes the native pivot.
- Schema 1 projects have a name, ordered roots and optional checks. Each root has a unique name, optional dynamic flag and ordered blocks. Use `gridforge.project.document(name, plans, checks)` and `parse(data, catalog)` for JSON round trips. Power, access, sweeps, damage and openings require explicit assumptions. See `docs/engineering.md`.

## Run a bounded correction loop

1. Run `gridforge inspect local/plant.json --mounts --isolated --cut 8 --output local/review-01`. Use a fresh review directory each time. Omit `--isolated` when roots may touch. Inspect `report.json` and the exit code. On failure check stderr, the issue code and the zero-based root-local placement index. Syntax errors or unknown blocks can prevent rendering. Never interpret an empty list of declared tests as verified usability.
2. Open `sheet.png` with an image reader for four views. Inspect the full layout and an appropriate cutaway. Compare approach, interior access, silhouettes, sightlines and exit. Use `gridforge locate local/review-01/preview.json 0 0 0` with the actual diagnostic cell to find source placements and projected pixels. Use `--highlight` with a global part index. If image inspection is unavailable, state that explicitly and rely on the report and preview index.
3. For an overlap, compare the affected rows. `gridforge repair local/plant.json local/proposal.json --limit 4 --mounts` tries upward shifts on a copy. Accept an edit only when it preserves the route, support, appearance and function. If the same issue recurs, change the layout. Never drop blocks or assertions to force success.
4. For an isolated block, bridge a real opposing mount or split an independent root. Test both sides of each claim, such as a powered door and a disabled producer. Remap every dependent check when adding or removing placement rows.
5. Repeat inspection after each change. Save the last passing plan and review together. Export only after success with `gridforge export local/plant.json --namespace Example.Construction --mounts --isolated --output local/scripts` using the host namespace and the same isolation rule. Compile both files with the host's queued simulation call. In an existing consumer preserve its lifecycle and generated method names. For Hostile Frontiers use its own Tools/GridForge authoring scripts and inspect_site.py.

## Report evidence

Return the editable source, report, sheet, interactive preview and any staged builders. Summarize the changes and distinguish declared scenarios from observed behavior. Keep design iteration offline. Finish the full feature and pass all applicable offline tests before launching SE2. Keep the 12-second limit per offline test including setup and cleanup. Batch native-only checks for the finished revision into one planned session outside that limit. Start again only for a necessary dependency such as a same-version reload or after fixing a failure and passing offline checks again. Never auto-retry or interrupt an occupied session. No desktop control. Report generated paths, catalogue identity, assumptions, failures, compiler results and outstanding native gates separately. Never claim a proxy box proves a working mount, path, vehicle, power supply or save round trip.

## Rehearse NPCs

For an encounter, define a scenario alongside the plan and run `gridforge npc plan.json shift.json --replay shift.html`. Use a positive integer ticks and an actors list. Each actor has a distinct id, a home cell, optional response cell and stops with at, task and wait. Positions are minimum foot cells. Include events with actor, tick and event (alarm, clear, casualty) and expect rows with actor, tick, state and optional task or at. Check both sides of interruptions and verify the return route. Use .gridforge/docs/npc.md and .gridforge/examples/shift.json in an installed project or the toolkit's docs/npc.md and examples/shift.json for the full example. Retain the report for the agent's next pass. State explicitly which movements and task labels were modeled. Never claim these execute a game behavior tree.
