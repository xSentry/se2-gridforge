---
name: gridforge
description: Use GridForge for Space Engineers 2 (SE2) ships, rovers, bases, stations, buildings and blueprints with vanilla or subscribed Workshop blocks. Design crew spaces, conveyors, production and power, plan NPC schedules, patrols and encounters, place blocks, compare shapes, inspect offline SDK renders and cutaways, revise plans and export simulation C#.
---

## Find the project tools

For a concept-only request, skip setup and file creation. Start at “Start with the player's route”. Describe how the layout fits the brief and what the player will notice. Label estimates and proposed checks.

Work from the consuming mod root. Read its project instructions and identify existing layout scripts, catalogue choices and host integration. On Windows prefer `.\.gridforge\gridforge.cmd` for every `gridforge` command below. It selects this project’s environment and local catalogue in each new shell. For example, check `.\.gridforge\gridforge.cmd inspect --help` and `.\.gridforge\gridforge.cmd query SlidingDoor`.

If the wrapper is absent, use the project's installed `gridforge` command with `GRIDFORGE_CATALOG` or `--catalog <file>` before the command. In a checkout next to the mod, setup is `python ..\se2-gridforge\tools\setup_agent.py . --live --catalog <absolute-path> --sdk <sdk-root>` from the mod root. Use a matching, authorized local catalogue. If none exists, explain the missing input and use only synthetic tests. Never manufacture GUIDs or infer dimensions from names.

For a new native ship or station, validate each completed grid and run `gridforge blueprint create <plan> --game <root> --sdk <sdk> --output <new>`. Omit `--template` for functional equipment. Keep the staged files private and reimport to review. Equipment uses installed defaults unless you pass `--config <file>` for device settings, toolbar slots, inventories and links. Equipment groups default to automatic per root. Set explicit groups and group toolbar paths in the config, or use `--no-auto-groups` to skip generated ones. Import with `--equipment` to review groups and item state. Preserve any gridforge-items.json companion for GridForge-only annotations. Specify joint angles in degrees and use `blueprint items` to check per-item metadata. Read the configuration section in `docs/blueprints.md`. Use a distinct base and head for each link. For loops or shared supports, check that every joint gives the same initial grid pose. Specify supported rotor `vertical_offset` values in metres and update linked offsets together. Check the starting pose and allow room for motion. Mission assumptions do not configure devices.

For mechanical travel, run `gridforge blueprint motion <blueprint.json> --game <root> --sdk <sdk> --scenario <file> --output <new>` on a binary import. Follow docs/blueprints.md. Check coverage, synchronization, speed, collisions and unresolved intervals. Prefer `collision: "sdk"` and `profile: "smooth"` for loaded studies. Inspect collision sources, load estimates, free modes, power and deflected contacts. Try a corrective scenario when a conflict appears and retain both results. Report support, friction and mass assumptions separately from live verification.

For a refit, import with `--equipment`. Keep the original binary import intact. Use `gridforge blueprint edit <blueprint.json> --patch <file> --game <root> --sdk <sdk> --output <new>` with original zero-based grid and block addresses. Read the editing section of docs/blueprints.md. Check the original links and group memberships before transferring blocks. Reimport with equipment and review the new links and renders. An empty patch (`{}`) repairs missing native `DebugName` fields on known grids and blocks and restores missing blueprint titles from legacy metadata. Check `repaired_debug_names`. Name-only repairs retain the icon. Other grid edits regenerate it unless you specify `--no-thumbnail`.

For existing SE2 blueprints use `gridforge blueprint list`, `blueprint catalog --game <root>` and `blueprint import <folder> --game <root> --output <new>`. Render the resulting blueprint.json directly for native colours and transforms. Compare the saved icon, read the report and inspect unknown pivots. Keep the native directory private and intact. For offline-only requests use the installed CLI directly and avoid setup that may start SE2. See docs/blueprints.md for preview restrictions, approximate plan conversion and experimental export. Never install a staged output automatically or claim in-game verification from a file round trip.

## Show a design to the user

When asked to show or open designs, run `gridforge view <design-folder> --detach` with the matching catalogue and SDK. Pass one trusted folder to discover plans, imports and native blueprints recursively. For just one design, pass the file or native folder. Use `--game <root>` for native data if the session has no game path. Confirm the returned model count and mention Models and R to rescan.

For a clickable chat button run `gridforge view <design-folder> --link` and use the exact returned `url` as the Markdown target. Mention the eight-hour lifetime on this PC. Never label a script, shortcut or source file as a viewer launch link. If link creation fails, use direct launch and report the result. Skip custom galleries and design passes for viewing-only requests. Keep `inspect` and matched `render` views for validation or visual critique.

## Start with the player's route

For design work, define the player's route, then complete the Workshop search and full catalogue survey in “Build the detail into the first model” before sketching alternatives. Do this once per brief and active profile.

Identify approach direction, gate, work position, maintenance side and exit. Reserve turning and wheel sweep where needed. Separate moving roots from foundations. Describe what should fail after losing the battery, closing a door or removing a support. Work in a new local project file and preserve the original.

For new builds and layout changes, read **Plan a working shift** and **Choose a footprint that fits the brief** in `docs/design.md` (under `.gridforge/` in managed projects) before choosing the shell. Infer crew, shifts, nights aboard, visitors, environment, payload and time between resupply from the brief. Choose and record plausible defaults without waiting for a room list. Respect limited refits, props and deliberately damaged designs.

Use the identity the user gives you. Otherwise infer it from the site, occupants, mission, history and references. State any assumptions. Decide how a player will recognise this particular build from its outline, its construction and a decorative detail up close. Invent motifs from the brief and carry them through the exterior and interior. Never use a guide example as a default design.

Sketch how each deck works. For a single seat or unattended site, sketch the operator or service position. Count people at work, meals, rest and handover. Reserve space in each candidate for the required furnishings, clearances, cargo containers, production line, tanks, power equipment and conveyor turns. Combine compatible tasks in tight spaces. On large builds separate crew, freight and service routes and connect every deck. Reject a shape that only fits by dropping a required function.

Build and furnish the chosen layout. Keep the sketch beside the editable source. Give each space a visible purpose, a place for its supplies, a lit task and a clear way in and out. Match exterior openings and supports to the rooms and machinery behind them. Trace a busy shift and a failure through the finished design. Revise any space that only works empty.

Run `gridforge poses` and `gridforge schema`. Use `gridforge query <substring> --face Up` for exact keys, including trailing spaces. Compare versions with `gridforge diff old.json new.json`. Check the active environment and tool version if commands are missing.

## Build the detail into the first model

For **every design at every scale**, including concepts, redesigns, layout changes and detailing passes, follow “First build inspection” in `docs/design.md` (under `.gridforge/` in managed projects) before choosing geometry. Keep a limited refit within scope. Skip design research for viewing, diagnosis or mechanical edits alone. For concepts use an existing matching catalogue without setup and give the decisions in chat. Report any missing evidence.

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

Use reference art for character, stance and job. Correct distorted proportions using a suited operator, real machinery, payload and travel. Never turn image ratios into acceptance targets. Compare raw front, rear, both sides, top and underside, then clay, silhouette, driver and worker views. If the role is unclear at distance or the model looks like a toy, fix the shape and hardware before enhancing the render. Apply [the first build inspection](../../docs/design.md#first-build-inspection) and the host’s review rules.

## Use subscribed blocks in blueprints

When a user names a Workshop mod, asks for subscribed blocks, supplies a modded plan or targets a modded world, resolve the block set **before** choosing geometry. Read `docs/mods.md` for the worked example. Keep vanilla-only designs on schema 1. Adding Workshop blocks to a standalone blueprint does not require registering a project.

1. Run `gridforge mods list`, `gridforge mods search <term>` and `gridforge mods inspect <workshop-id>` as needed. Search by mod or block name. Match the user's names or links to exact item IDs, check candidate counts, errors and unresolved references. Local files can be stale or missing. They do not prove an active subscription or world activation. Use an existing manifest or the requested world's mod list when available. Resolve ambiguity with the user if the available evidence cannot distinguish projects. Never silently substitute vanilla blocks or enable every installed mod.
2. Build from the matching vanilla catalogue. Use the actual game and SDK roots. In PowerShell, the following example selects Airlock Connectors and Hose Conveyer. Replace the aliases and IDs for the request.

```powershell
$env:GRIDFORGE_GAME = $game
$modSet = gridforge mods build --game $game --mod airlocks=3860400405 --mod hoses=3860932818 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$modSet.catalog) { throw 'Mod profile failed' }
gridforge --catalog $modSet.catalog query airlocks:
gridforge --catalog $modSet.catalog query hoses:
```

For a named save use `--world <folder-containing-modlist.vrb>` in place of the `--mod` arguments. For unpublished dependencies include `--local <project>`. Resolve missing dependencies, conflicting overrides and stale profiles before authoring. Inspect `$modSet.geometry` and use matching native measurements when required by `docs/mods.md`.

3. Set `"schema": 2` and copy `$modSet.mods` into the plan's top-level `mods` map, preserving aliases, string IDs and hashes. Use exact qualified keys from `$modSet.blocks` such as `airlocks:Standard` and `hoses:Hose150`. Vanilla keys stay unqualified. In Python pass the same profile catalogue to every `Plan(..., catalog=...)` and use `gridforge.project.document` to emit the requirements. Keep the matching profile selected for checks, renders, creation, import and edits. The global `--catalog` option precedes each command.
4. Use fresh paths under the private design folder. Substitute the current plan and output names below. Stop on command failure and resolve the reported issue before continuing.

```powershell
gridforge --catalog $modSet.catalog mods check dock.json
gridforge --catalog $modSet.catalog validate dock.json --mounts --sdk $sdk
gridforge --catalog $modSet.catalog blueprint create dock.json --game $game --sdk $sdk --output dock
gridforge --catalog $modSet.catalog blueprint import dock --game $game --equipment --output review
gridforge mods check dock/gridforge-mods.json
```

5. Compare the reimport with the plan by grid, block key, minimum cell and pose. Investigate unknowns, count differences and conversion issues. Inspect renders and terminal groups. Deliver `gridforge-mods.json` beside the native files and tell the player which mods and dependencies to activate in SE2. Keep extracted content, local bindings and caches private. After a mod update check the old manifest against the installation, rebuild and revalidate. Distinguish offline readback from a live paste. For requested live structural verification follow the guarded procedure in `docs/native.md` from the checkout. Custom behavior such as hose transfer or docking logic is outside that test.

## Route the equipment before closing the hull

Read the supply and berth sections in `docs/engineering.md` and budget the mission below while laying out the equipment. For each root trace an actual load from intake through storage and any processing to collection. Size the stores, gas supply and generating plant for that cycle. Connect every required conveyor endpoint to common cargo, including secondary consumers and return paths. Use direct matching ports on small builds or a serviceable trunk with branches and deck risers. Keep machinery and tanks on branches. Check each grid independently even when docked.

Run `gridforge logistics local/layout.json` and reconcile **every** expected device by original row with `cargo_path`, `large_path` for bulky goods and `generator_path` for gas consumers. Review `production_links` against the intended recipes and inventories. Missing coverage is unresolved. Use `gridforge render local/layout.json --network --output local/lines` and open the result. Mesh contact, paint and decorative pipes cannot establish flow. Break the sole feed to a consumer in a copy and require a failure. Resolve unintended breaks and recheck after fitting the shell. Record the SDK, inputs to supply, assumptions about electricity and outstanding live transfer or production tests.

For docking, design a real visitor and a host. Check the empty lane, contact and holding poses, and the occupied pedestrian route. Run `gridforge dock local/transfer.json --host Store 0 --visitor Hauler 0 --gap 0 --travel 52` with the actual names, row indices and cell distances. Shift the visitor sideways one cell in a copy and expect failure. Review the coupling from the seat and the loading side. If the sill hides the mating face on final approach, place a visible alignment mark outside the blind spot and check it at both the hold and contact positions.

## Design and critique in passes

Read `.gridforge/docs/design.md` and `.gridforge/docs/render.md` in a managed project or `docs/design.md` and `docs/render.md` in the checkout. For a new design, translate the brief and references into an identifiable unpainted silhouette, a structural rule, the largest deliberate gap and the first place the player should look. Name the worst viewing angle. Keep the payload, clearances and player task fixed.

**Choose the footprint deliberately.** Start from the current site, task and identity. Similar or identical footprints are fine when they serve the brief. If you keep reaching for the same arrangement out of habit, try a different relationship between the main spaces and routes before settling on it. Keep whichever works best.

For an open brief, explore three arrangements. Run `gridforge compare local/a.json local/b.json local/c.json --output local/choices.png` and **open the PNG**. Read the unpainted top and side views. Nearby project examples can help reveal habitual choices. For a standard design or focused edit, preserve fixed features and compare only the choices open to change.

Explain the trade-offs and improve the weakest view within scope. Follow **Finish the details** in the design guide before delivery. Build the decoration into the plan and inspect it from the approach, at player height and on the least visible side. Rework generic or unfinished areas and repeat the affected access and equipment checks.

For each reference, describe one visible relationship you can test in two views. For example, the roof of a truck projects beyond its glass, but stops before the wheel arch. Adapt that relationship to the new payload. Reserve the actual cockpit, machinery, power, exhaust or suspension space **before** choosing the silhouette. Make a short test assembly for an unfamiliar slope family or a glazed corner. Check both hands on the mesh before repeating it.

For sloped glazing, run `gridforge inspect plan.json --glazing --mounts --output local/frame-check` on the sample and the finished design. Resolve every `glazing_gap` and review `partial_contacts` in the report. Compare the sill and ridge in side-on clay and textured views. Check that the entrance and work area read clearly from the road at player height. Repeat the same cameras after changes. If SDK data is unavailable, mark the seams unverified.

With the optional renderer configured, use three passes on the same plan. Open the PNGs at each pass. See “Remove unintended steps” in the design guide.

1. Run `gridforge render local/winner.json --finish silhouette --view 0 90 --view 90 0 --view 0 0 --view 145 -14 --output local/outline-01`. Trace the outer edge, including the space between masses. If a rounded ship still looks like three rails, stagger their ends and sweep the connections. If a car reads as a rectangle, pull the sill inside the wheel arches. Preserve straight runs that explain the task.
2. Run `gridforge render local/winner.json --finish clay --view 35 14 --view 145 -14 --output local/clay-01`. Trace a continuous plane across a change of width **and** height. Correct teeth, slits and reversed slopes in one short sample before mirroring. Repeat the weakest view after the edit. Glass is opaque in both shape passes.
3. Run `gridforge render local/winner.json --output local/mesh-01`. Open the eight studio views and `render.json`. Use `--root` for a small vehicle, then include its surroundings. Repeat `--view 35 22 --view 145 22` for matched comparisons and `--look 0 4 36 0 3 23` with actual eye and target cells for the player approach, work and exit.

For large and small builds, follow “Design the skin around the machinery” in the design guide. Choose changes in width, height, surface and joint treatment that suit this build. Keep the hatch accent distinct.

**Review the fitted interior before delivery.** Compare a cutaway of each occupied deck with the deck plan. Repeat `--look` at player height for arrival, each distinct room type, the tightest workstation, maintenance and exit. Identify the job from the furnishings alone. Fix empty rooms, inaccessible storage and routes through private spaces. Declare `checks.doors`, `routes`, `clearance` and `sweeps` as applicable. Check the return journey, a closed door, lights off and loading with the berth occupied. Repeat on the finished plan. Report capacity, supply paths, worst power interval and outstanding gaps alongside the views.

### Review the result

1. **Read the shape before the explanation.** At thumbnail size identify the working end, what carries the load and the main gap. Compare the weakest elevation to the reference relationship. If an independent reviewer is available, show the unlabeled views first. Record the visible miss, the change to test and the feature to protect.
2. **Check the finish at full size.** Trace each distinct kind of junction through its corners and ends. Follow a highlight across each bevel into its end cap. Inspect the opposite side and underside for steps, slits and sawteeth. Check where repeated sections start, change purpose and stop. Show how the layout supports the task and point out the details that reveal who uses the build. State which views were unavailable.
3. **Test it in use.** Match the cameras, lighting and payload across edits. Check a second sun angle and `--lamps-off`. Compare a door at `--door-open 0` and `1` from the same standing point. Check through glass from inside and out. Review wheels at both steering extremes under compression and read `wheel_contacts`. Undo a change that only looks better from one flattering camera or costs access. Keep the last passing version. Repeat until observed defects are fixed or a concrete limitation is documented.

### Budget the complete mission

Read `docs/operations.md` (under `.gridforge/` in managed projects). For every functional design, embed a `checks.operations` profile per root. Run `gridforge operate plan.json` and `gridforge validate plan.json --mounts --require-operations`. Report unassessed roots and unmet assumptions. Use `--require-operations` for final CLI export. A host emitter needs the same evidence from the reviewed plan. Make the host responsible for loading the declared fuel, charge, cargo and ammunition. Never assume a generated grid arrives stocked.

- **Power the job.** Account for simultaneous production, lighting, gas conversion, pilot or crew demand and propulsion. Inspect actual SDK ratings and add missing loads to `auxiliary`. Place panels with open sky and leave space around turbines. Use derated availability, then run a calm night or eclipse through to recovery. Match reactor fuel to the actual inventory and repeat with a lost source. Reserve energy for restarting and departing.
- **Size the return trip.** Use maximum loaded mass. Connect surface, thin air and vacuum with `end_density` and test the reverse sequence. Give each phase conservative gravity, time and vertical travel. Compare each axis at the weakest point. Atmospheric and ion motors depend on air in different ways. Hydrogen needs a cargo-fed ice converter, tank capacity, discharge flow and explicit fill. Set minimum final battery and tank fractions. Record the speed, worst brake distance, lowest lift ratio and remaining supplies. Move blocked nozzles before adding power.
- **Arm for a specific assignment.** Decide whether any weapon belongs on this build. A patrol ship may need forward fixed weapons and lateral turret cover. A rover needs clear sights above the cab through suspension travel. Keep base approaches visible without crossing doors, traffic or friendly berths. Choose required `sectors`, clearance and `ammo_per_mount`, trace compatible stock to each mount and inspect the first obstruction. Check local up, traverse space, access and overlapping views. Recheck with the visitor present and a mount disabled. A clear cardinal ray alone cannot prove safe tracking or sustained fire.

### Require operating evidence for mobile designs

Read `docs/mobility.md` (under `.gridforge/` in a managed project). Declare loaded mass, environment, test speed, stopping room and power assumptions. Run `gridforge mobility` on the actual finished plan and again after any equipment or shell change. Inspect equipment indices, missing loads and the weakest braking axis. Test a failed battery, blocked exhaust or low traction. If the SDK or ratings are unavailable, list the unanswered checks. Never infer flight from the number of nozzles, driveability from an empty sweep or native function from a render.

- **Flight designs** need a dynamic root, forward control, gyro torque, power and six clear thrust directions. Check the pilot sightline and loaded stopping distance toward the berth. After shaping the wings or engine banks, recheck exhaust lanes and the space to withdraw cargo or service equipment. In a copy, obstruct the withdrawal path and verify the clearance check catches it.
- **Rovers** need powered mirrored axles, driver visibility, ground allowance and a route for departure and return. Check the nearest visible ground from the seated camera. Where steps or fenders wrap a wheel, sample intermediate angles under compression as well as both locks. For a ±20° steering range, try 5° increments with `--compression 1`. Inspect flagged contacts in the mesh before reshaping the arch.
- **Stations** need an identifiable arrival, a task visible on opening the door, an exit and independent service space. View the entrance from the actual arrival lane, including below the pier for a low docking approach. Close the public door in a copy. Verify that the public route fails at that door while the independent maintenance route still passes. Distinguish reachable rooms from exterior shells.

Explain unresolved fallbacks and distinguish proxy, SDK and in-game views. Keep independent review separate from self-review. Never present an offline estimate as measured movement.

## Choose a starting point

- For a custom ship, station, encounter or vehicle start from the required machinery and routes.
- For a seeded control room, storage, landing pad and parked vehicle, use `gridforge generate Plant local/plant.json --seed 23` as a functional baseline. Its seed varies service side, doors and accent. Compose the final architecture separately. See `docs/components.md`.
- For custom structures use `from gridforge import Plan`. N faces −Z with +Y up. One metre spans four cells. `p.deck(x,-1,z,width,depth)` counts 10-cell tiles. Place equipment at Y = 0. `p.put(kind,x,y,z,"Steel","N")` takes the minimum occupied corner and computes the native pivot.
- Schema 1 projects have a name, ordered roots and optional checks. Each root has a unique name, optional dynamic flag and ordered blocks. Use `gridforge.project.document(name, plans, checks)` and `parse(data, catalog)` for JSON round trips. Power, access, sweeps, damage and openings require explicit assumptions. See `docs/engineering.md`.

## Run a bounded correction loop

1. Run `gridforge inspect local/plant.json --mounts --isolated --cut 8 --output local/review-01`. Use a fresh review directory each time. Omit `--isolated` when roots may touch. Inspect `report.json` and the exit code. On failure check stderr, the issue code and the zero-based root-local placement index. Syntax errors or unknown blocks can prevent rendering. Never interpret an empty list of declared tests as verified usability.
2. Open `sheet.png` with an image reader for four views. Inspect the full layout and an appropriate cutaway. Compare approach, interior access, silhouettes, sightlines and exit. Use `gridforge locate local/review-01/preview.json 0 0 0` with the actual diagnostic cell to find source placements and projected pixels. Use `--highlight` with a global part index. If image inspection is unavailable, state that explicitly and rely on the report and preview index.
3. For an overlap, compare the affected rows. `gridforge repair local/plant.json local/proposal.json --limit 4 --mounts` tries upward shifts on a copy. Accept an edit only when it preserves the route, support, appearance and function. If the same issue recurs, change the layout. Never drop blocks or assertions to force success.
4. For an isolated block, bridge a real opposing mount or split an independent root. Test both sides of each claim, such as a powered door and a disabled producer. Remap every dependent check when adding or removing placement rows.
5. Repeat inspection after each change. Save the last passing plan and review together. Export only after success with `gridforge export local/plant.json --namespace Example.Construction --mounts --isolated --output local/scripts` using the host namespace and the same isolation rule. Compile both files with the host's queued simulation call. In an existing consumer preserve its lifecycle and generated method names.

## Report evidence

Return the editable source, report, sheet, interactive preview and any staged builders. Summarize the changes and distinguish declared scenarios from observed behavior. Keep design iteration offline. Finish the full feature and pass all applicable offline tests before launching SE2. Keep the 12-second limit per offline test including setup and cleanup. Batch native-only checks for the finished revision into one planned session outside that limit. Start again only for a necessary dependency such as a same-version reload or after fixing a failure and passing offline checks again. Never auto-retry or interrupt an occupied session. No desktop control. Report generated paths, catalogue identity, assumptions, failures, compiler results and outstanding native gates separately. Never claim a proxy box proves a working mount, path, vehicle, power supply or save round trip.

## Rehearse NPCs

For an encounter, define a scenario alongside the plan and run `gridforge npc plan.json shift.json --replay shift.html`. Use a positive integer ticks and an actors list. Each actor has a distinct id, a home cell, optional response cell and stops with at, task and wait. Positions are minimum foot cells. Include events with actor, tick and event (alarm, clear, casualty) and expect rows with actor, tick, state and optional task or at. Check both sides of interruptions and verify the return route. See `docs/npc.md` for scenario fields. Retain the report for the agent's next pass. State explicitly which movements and task labels were modeled. Never claim these execute a game behavior tree.
