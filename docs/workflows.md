# GridForge command recipes

After the full skill reading, execute only commands that fit the current operation. Resolve `docs/` under the project toolkit or the standalone source. Use the active wrapper and catalogue throughout. Keep experiments in separate private revisions.

## Project setup

For an authorized live project setup with a neighboring checkout, run `python ..\se2-gridforge\tools\setup_agent.py . --live --catalog <absolute-path> --sdk <sdk-root>` from the mod root. Use the resulting wrapper for project commands.

Inspect the consuming project's namespace, generators, builders, catalogue, save lifecycle and host integration. Keep experiments private. Preserve custom generators and host behaviour, reuse a compatible runtime and avoid duplicate classes. Copy only requested, reviewed outputs into the intended folders. Explain any additional activation hook. Standalone work ends with external files. Never migrate a consumer implicitly.

## Plan geometry

Run `gridforge poses` and `gridforge schema`. Use `gridforge query <substring> --face Up` for exact keys, including trailing spaces. Compare versions with `gridforge diff old.json new.json`. Check the active environment and tool version if commands are missing.

- Develop the working section and exterior together. Preserve required paths and interfaces.
- For a seeded control room, storage, landing pad and parked vehicle, use `gridforge generate Plant local/plant.json --seed 23` as a functional baseline. Its seed varies service side, doors and accent. Compose the final architecture separately. See `docs/components.md`.
- For custom structures use `from gridforge import Plan`. N faces −Z with +Y up. One metre spans four cells. `p.deck(x,-1,z,width,depth)` counts 10-cell tiles. Place equipment at Y = 0. `p.put(kind,x,y,z,"Steel","N")` takes the minimum occupied corner and computes the native pivot.
- Schema 1 projects have a name, ordered roots and optional checks. Each root has a unique name, optional dynamic flag and ordered blocks. Use `gridforge.project.document(name, plans, checks)` and `parse(data, catalog)` for JSON round trips. Power, access, sweeps, damage and openings require explicit assumptions. See `docs/engineering.md`.

## Native blueprints

For a new native ship or station, validate each completed grid and run `gridforge blueprint create <plan> --game <root> --sdk <sdk> --output <new>`. Omit `--template` for functional equipment. Keep the staged files private and reimport to review. Equipment uses installed defaults unless you pass `--config <file>` for device settings, toolbar slots, inventories and links. Equipment groups default to automatic per root. Set explicit groups and group toolbar paths in the config, or use `--no-auto-groups` to skip generated ones. Import with `--equipment` to review groups and item state. Preserve any gridforge-items.json companion for GridForge-only annotations. Specify joint angles in degrees and use `blueprint items` to check per-item metadata. Read the configuration section in `docs/blueprints.md`. Use a distinct base and head for each link. For loops or shared supports, check that every joint gives the same initial grid pose. Specify supported rotor `vertical_offset` values in metres and update linked offsets together. Check the starting pose and allow room for motion. Mission assumptions do not configure devices.

For mechanical travel, run `gridforge blueprint motion <blueprint.json> --game <root> --sdk <sdk> --scenario <file> --output <new>` on a binary import. Follow docs/blueprints.md. Check coverage, synchronization, speed, collisions and unresolved intervals. Prefer `collision: "sdk"` and `profile: "smooth"` for loaded studies. Inspect collision sources, load estimates, free modes, power and deflected contacts. Try a corrective scenario when a conflict appears and retain both results. Report support, friction and mass assumptions separately from live verification.

For a refit, import with `--equipment`. Keep the original binary import intact. Use `gridforge blueprint edit <blueprint.json> --patch <file> --game <root> --sdk <sdk> --output <new>` with original zero-based grid and block addresses. Read the editing section of docs/blueprints.md. Check the original links and group memberships before transferring blocks. Reimport with equipment and review the new links and renders. An empty patch (`{}`) repairs missing native `DebugName` fields on known grids and blocks and restores missing blueprint titles from legacy metadata. Check `repaired_debug_names`. Name-only repairs retain the icon. Other grid edits regenerate it unless you specify `--no-thumbnail`.

For existing SE2 blueprints use `gridforge blueprint list`, `blueprint catalog --game <root>` and `blueprint import <folder> --game <root> --output <new>`. Render the resulting blueprint.json directly for native colours and transforms. Compare the saved icon, read the report and inspect unknown pivots. Keep the native directory private and intact. For offline-only requests use the installed CLI directly and avoid setup that may start SE2. See docs/blueprints.md for preview restrictions, approximate plan conversion and experimental export. Never install a staged output automatically or claim in-game verification from a file round trip.

For jointed blueprints, apply the plan-based checks below to individual local roots. Ordinary validation, comparison, rendering and mobility commands do not apply the separate joint configuration to a plan. Include child masses and demand in the parent budget, state what the estimates omit and check the actual assembled poses on native reimport. Do not treat independent C# roots as linked subgrids.

Follow “Design a moving assembly” in `docs/blueprints.md`. Prototype the hardest joint with its real payload and surrounding structure. Plan each root, axis, control position, swept volume and power-loss response. Keep a linked native configuration with the plan. Reimport with equipment, check the installed assembly through a full cycle and test a credible failure. Inspect both end states and the tightest intermediate view. Report what actually moved in simulation, what the saved controls do and what remains untested. A motion scenario does not program the game.

## Show a design to the user

When asked to show or open designs, run `gridforge view <design-folder> --detach` with the matching catalogue and SDK. Pass one trusted folder to discover plans, imports and native blueprints recursively. For just one design, pass the file or native folder. Use `--game <root>` for native data if the session has no game path. Confirm the returned model count and mention Models and R to rescan.

For a clickable chat button run `gridforge view <design-folder> --link` and use the exact returned `url` as the Markdown target. Mention the eight-hour lifetime on this PC. Never label a script, shortcut or source file as a viewer launch link. If link creation fails, use direct launch and report the result. Skip custom galleries and design passes for viewing-only requests. Keep `inspect` and matched `render` views for validation or visual critique.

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

## Equipment routes and docking

Read the supply and berth sections in `docs/engineering.md` and budget the mission below while laying out the equipment. For each root trace an actual load from intake through storage and any processing to collection. Size the stores, gas supply and generating plant for that cycle. Connect every required conveyor endpoint to common cargo, including secondary consumers and return paths. Use direct matching ports on small builds or a serviceable trunk with branches and deck risers. Keep machinery and tanks on branches. Check each grid independently even when docked.

Run `gridforge logistics local/layout.json` and reconcile **every** expected device by original row with `cargo_path`, `large_path` for bulky goods and `generator_path` for gas consumers. Review `production_links` against the intended recipes and inventories. Missing coverage is unresolved. Use `gridforge render local/layout.json --network --output local/lines` and open the result. Mesh contact, paint and decorative pipes cannot establish flow. Break the sole feed to a consumer in a copy and require a failure. Resolve unintended breaks and recheck after fitting the shell. Record the SDK, inputs to supply, assumptions about electricity and outstanding live transfer or production tests.

For docking, design a real visitor and a host. Check the empty lane, contact and holding poses, and the occupied pedestrian route. Run `gridforge dock local/transfer.json --host Store 0 --visitor Hauler 0 --gap 0 --travel 52` with the actual names, row indices and cell distances. Shift the visitor sideways one cell in a copy and expect failure.

## Inspect a design

Use the [design guide](design.md) to choose what to compare. Match camera and scale for a diagnosis. Choose views that expose the decision at stake.

For an open brief, compare distinct arrangements. Run `gridforge compare local/a.json local/b.json local/c.json --output local/choices.png` and **open the PNG**. Read the unpainted top and side views. Nearby project examples can help reveal habitual choices. For a standard design or focused edit, preserve fixed features and compare only the choices open to change.

For sloped glazing, run `gridforge inspect plan.json --glazing --mounts --output local/frame-check` on the sample and the finished design. Resolve every `glazing_gap` and review `partial_contacts` in the report. Compare the sill and ridge in side-on clay and textured views. Check that the entrance and work area read clearly from the road at player height. Repeat the same cameras after changes. If SDK data is unavailable, mark the seams unverified.

With the optional renderer configured, these commands isolate different properties on the same plan. Open the PNGs at each pass. See “Remove unintended steps” in the design guide.

1. Run `gridforge render local/winner.json --finish silhouette --view 0 90 --view 90 0 --view 0 0 --view 145 -14 --output local/outline-01`. Trace the outer edge, including the space between masses. If a rounded ship still looks like three rails, stagger their ends and sweep the connections. If a car reads as a rectangle, pull the sill inside the wheel arches. Preserve straight runs that explain the task.
2. Run `gridforge render local/winner.json --finish clay --view 35 14 --view 145 -14 --output local/clay-01`. Trace a continuous plane across a change of width **and** height. Correct teeth, slits and reversed slopes in one short sample before mirroring. Repeat the weakest view after the edit. Glass is opaque in both shape passes.
3. Run `gridforge render local/winner.json --output local/mesh-01`. Open the eight studio views and `render.json`. Use `--root` for a small vehicle, then include its surroundings. Repeat `--view 35 22 --view 145 22` for matched comparisons and `--look 0 4 36 0 3 23` with actual eye and target cells for the player approach, work and exit.

**Review the fitted interior before delivery.** Compare a cutaway of each occupied deck with the deck plan. Repeat `--look` at player height for arrival, each distinct room type, the tightest workstation, maintenance and exit. Identify the job from the furnishings alone. Fix empty rooms, inaccessible storage and routes through private spaces. Declare `checks.doors`, `routes`, `clearance` and `sweeps` as applicable. Check the return journey, a closed door, lights off and loading with the berth occupied. Repeat on the finished plan. Report capacity, supply paths, worst power interval and outstanding gaps alongside the views.

### Review the result

1. **Read the shape before the explanation.** At thumbnail size identify the working end, what carries the load and the main gap. Compare the weakest elevation to the reference relationship. Reserve the unlabeled views for both independent reviewers. Record the visible miss, the change to test and the feature to protect.
2. **Check the finish at full size.** Trace each distinct kind of junction through its corners and ends. Follow a highlight across each bevel into its end cap. Inspect the opposite side and underside for steps, slits and sawteeth. Check where repeated sections start, change purpose and stop. Show how the layout supports the task and point out the details that reveal who uses the build. State which views were unavailable.
3. **Test it in use.** Match the cameras, lighting and payload across edits. Check a second sun angle and `--lamps-off`. Compare a door at `--door-open 0` and `1` from the same standing point. Assume third-person vehicle operation unless the brief specifies otherwise. Review wheels at both steering extremes under compression and read `wheel_contacts`. Undo a change that only looks better from one flattering camera or costs access. Keep the last passing version. Repeat within the review budget below and document unresolved defects.

## Independent design review

The builder owns revisions. The builder or its parent launches a fresh pair of read-only subagents for planning and another for blockout. Use separate `spawn_agent` calls with `fork_turns="none"`. If slots are scarce, run the pair sequentially against the same frozen revision. If nesting is unavailable, the parent can launch them as siblings. Neither the builder nor the coordinating parent counts as a reviewer. Review-only tasks end with findings and never recurse.

### Iterate the plan before building

After research, sketch the idea in words or a diagram before placing blocks or generating prototypes. Give both planning agents the same brief, constraints, references and proposed layout. Trace the player's approach, task and exit. Show the major volumes, approximate dimensions, service access and uncertain assumptions. Compare three arrangements for an open brief. For a refit, identify what must stay fixed.

For each ship have both directors challenge the [touchdown decision](landing-gear.md#decide-whether-the-ship-lands) during planning and confirm it at blockout and final. For a justified gearless ship mark A4.4–A4.8 and E6.6–E6.10 “not applicable” with the mission rationale. Check the actual operating interfaces under E1.1–E1.2 and retain all other applicable vehicle checks. Missing required gear blocks approval.

For required or fitted gear review the [landing gear study](landing-gear.md#plan-before-placement) before building. Compare at least two custom architectures when using custom gear. After agreement the builder [prototypes and inspects](landing-gear.md#inspect-the-assembly) each distinct custom type before repeating it. Include the views in the existing blockout and final reviews. Score each applicable gear row by the weakest installation. Record a finding for each distinct type.

For [large ships](design.md#large-ships), give both directors the same deck section, crew and cargo manifest, voyage and failure assumptions. Art should challenge how the hull expresses its role and how a player finds another exit. Engineering should challenge the furnished fit, fully loaded flight, repeat supply cycle and survival of a blocked route or lost power source. Resolve conflicts before fixing the hull.

For [space stations](stations.md), give both directors the proposed layout, peak traffic schedule, visiting ship envelopes, service demands and expansion sketch. Art challenges the silhouette, berth landmarks and route from cockpit to destination. Engineering challenges simultaneous traffic, utility capacity and rescue after losing a docking hub. Agree on the [seven scenarios](stations.md#seven-station-scenarios) and their limits before building.

- Ask the **Art Director** which feature communicates the purpose, where the silhouette or proportions might fail and how to improve the composition.
- Ask the **Engineering and Gameplay Director** to trace the task, challenge the tightest space or operating assumption and suggest a feasible change.

Collect both critiques independently. Reconcile conflicts against the brief, record the trade-off and name a view or test for each remaining assumption. Send the revised plan back to both agents. Repeat until both agree the same plan is ready to build. If a blocker prevents agreement, report it and keep the plan provisional. For a concept-only request, return the reviewed proposal and proposed checks here.

Planning and plan review are unscored and consume **zero** of the eight paired rounds for vehicles or space stations, however many iterations they take. Plan agreement authorizes blockout only. It cannot satisfy a build checklist.

### Review the build

**Build the agreed blockout and launch a fresh pair.** Keep planning critiques private until both record their first impressions. Show the rough volumes and working section before committing to the layout or detailing the shell. Include any alternatives at comparable scale. For a refit, show the existing constraints and proposed change. Ask whether the silhouette, proportions and arrangement support the intended use, and which structural decision deserves another attempt. Resolve those questions before detailing. Blockout approval covers the direction only.

**First impressions.** Give each reviewer the shared skill location, applicable scope restrictions and the same unlabeled views, including a weak angle and a player view where applicable. Withhold the builder's rationale, previous conclusions and the other review. Each reviewer reads the entire knowledge set independently, reports coverage and records what the design communicates before receiving the brief. Keep the original impressions.

**Assign two directors.** Both read all guidance. The **Art Director** assesses only A1–A7. The **Engineering and Gameplay Director** assesses only E1–E8. Give each their own checklist and collect independent decisions. Neither may edit the build, consult the other reviewer or launch the game.

Each criterion has one owner. For a hinged hatch, Art judges how the closed panel merges with the hull and whether the opening reads as an entrance. Engineering checks the hinge mounts, sweep, ground contact and usable passage. Flag concerns outside your remit without scoring them. After collecting both reports, the builder routes any overlooked concern to its owner for assessment before accepting the revision.

**Get a fresh final visual review.** When the detailed design is ready, replace the blockout Art Director once with a new Art Director using `fork_turns="none"`. Keep the Engineering and Gameplay Director for continuity. There are two voting directors at a time. The incoming director must complete the full reading and record a blind first impression of the finished design. Show the brief, constraints, references and current evidence next. Have them judge the design on its own merits before revealing previous versions, scores or critiques. Then disclose open findings for verification. Keep this final pair through revisions. Never rotate reviewers to escape an objection.

**Give both the same evidence.** After blind impressions, send the original brief, user constraints, revision ID, reference images, plan, configuration and available tests. Include actual silhouette renders, matched exterior views, the weakest angle, player routes and relevant operating states. Check that the images arrived and recover dropped views. Improvement over a predecessor cannot establish quality. Compare directly with strong external work again at final review.

**Challenge approval independently.** Before reading the builder’s defence, each director picks the strongest reason within their remit to send the work back. Test it against the current revision and cite the deciding evidence in the affected row. Art chooses the least convincing relationship and a view that exposes it. Engineering tests the most fragile assumption at the relevant operating limit. If a material weakness remains, require revision even when the builder explains its cause. Accept a necessary compromise when a comparison shows what it preserves and why a plausible improvement would harm the brief. Do not invent defects or require a quota of revisions.

### Art Director checklist

Evaluate what a player sees before reading the explanation. Capture the first impression, then use the [matched camera procedure](render.md#cameras-for-the-revision-loop). Inspect the whole object at thumbnail size, the construction at normal distance and the weakest junctions at full size. Name the view and feature for every judgment. Each numbered line below is a separate subscore.

#### A1 Identity and orientation

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| A1.1 [Blind reading](design.md#critique-without-the-explanation) | Record what the unlabeled approach and reverse view suggest about role, scale, working end and first action. Compare with the brief. | The title or an explanation has to rescue a misleading first impression. |
| A1.2 [Design language](form.md#develop-a-family-resemblance) | Show how one construction decision recurs at two scales or connects exterior and interior. Explain the functional exception. | Colour, logos or repeated props alone establish identity, or local detailing contradicts the intended character. |
| A1.3 [Traces of use](space.md#show-traces-of-use) | Point to related clues about who uses the space, what they handle and where they go next. Consider deliberately sparse designs on their own terms. For staffed sites show the approach, office, living spaces, stores and service areas at player height. | Generic clutter substitutes for a believable routine or obscures the main action. The crew routine needs rooms or fittings visible only on a plan. |

#### A2 Silhouette and proportions

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| A2.1 [Architecture](form.md#explore-different-arrangements) | For open briefs compare three unpainted arrangements with the same workload at [common scale](preview.md#compare-shapes-at-a-common-scale). Hide the signature accessory. Locate the changed relationship between major volumes, approach and supports. | Supposed alternatives differ only in trim, paint or equipment. A familiar solution was reused without testing its fit. Changing the mission makes an option appear to work. |
| A2.2 [Six-sided outline](render.md#six-sided-vehicle-study) | For vehicles record each required direction separately at blockout and final. Apply the [vehicle rules](design.md#vehicle-design) to every vehicle in both sets, complete and body-only. Exclude wings from the body-only set on flying vehicles. | Any missing face, an unjustified box, disc or ball-like outline, or appendages disguising a simple shape. |
| A2.3 [Volume and proportion](form.md#give-the-parts-a-hierarchy) | Name what dominates at thumbnail size from two angles. Compare the least convincing pair against a human or working dimension, each other and the whole. Check for a single ball-like mass. | A secondary part overwhelms the main action, a key element looks implausibly small, or the form collapses from another angle despite passing dimensional limits. |
| A2.4 [Flying proportions](render.md#six-sided-vehicle-study) | For flying vehicles at blockout and final, verify the structural endpoints and full deployed span. Compute length / span before rounding. | Ratio below 1.25, missing measurements, folded wings or artificial length from projections. |
| A2.5 [Station architecture](stations.md#choose-a-layout-by-use) | Compare approach silhouettes from multiple bearings and the weakest view with berths occupied. Identify the role, major gaps, district hierarchy and visible supports. | A visitor hides the destination, different functions look interchangeable or suspended masses lack credible support. |

Keep the oblique cutouts for depth. For vehicles expand **A2.2** into six named results per required assembly. Use front, rear, left, right, top and bottom. For each give the silhouette and clay image IDs, describe the dominant contour and surface treatment, and score it independently. Every vehicle requires twelve independent results, six for the complete vehicle and six for the isolated body. Neither set can be waived or scored as a group. For an otherwise prohibited shape, cite the explicit request or the constraint and failed alternative. The lowest result sets A2.2. Missing views block approval. Recheck the weakest direction beside the revised version, then inspect the remaining directions for regressions. For non-vehicle projects use the relevant approach, plan, elevations and oblique views.

#### A3 Reference quality and originality

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| A3.1 [Reference selection](design.md#first-build-inspection) | Check role and scale, both Workshop sorts, real-world examples and relevant comparisons with other games. Verify links, authors and what was visible. Honour offline constraints and use permitted alternatives. | Accessible references were skipped, popularity substitutes for design judgment or hidden features are presented as observed. |
| A3.2 [Translation](form.md#learn-a-relationship-from-the-reference) | Map an observed proportion, gap, overlap or join to a specific edit and matched view. Explain how the brief changed the solution. | Name-dropping, superficial resemblance or wholesale copying. |
| A3.3 [Final benchmark](design.md#turn-a-reference-into-an-edit) | Compare the current weakest view directly with a strong comparable reference at similar scale and angle. Identify where the build leads or trails in composition, integration and finish. | The only benchmark is an earlier revision, a visible quality gap remains unexplained or the comparison is claimed without evidence. |

#### A4 Visual integration

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| A4.1 [Secondary forms](construction.md#the-missing-middle) | Trace weight into the frame or foundations. Inspect the weakest junction with and without the attached assembly. Show how the receiving structure carries, locates or separates it. | A part looks perched, buried or unsupported. Trim hides an unrelated join, or a valid mount is the sole argument for visual integration. |
| A4.2 [Moving assemblies](construction.md#let-movement-justify-the-construction) | Compare stowed, intermediate and deployed views. Follow the pivot, housing, reveal, inside face and end stop. | A hinge looks tacked on, an exposed face looks unfinished or motion destroys the intended composition. |
| A4.3 [Visual promises](construction.md#match-appearance-to-capability) | Compare what reads as usable, movable or hazardous with the documented actions. Include controls, openings and apparent aiming freedom. | A false control, seam or firing arc invites an action the equipment cannot perform. |
| A4.4 [Landing stance](design.md#landing-gear-and-boarding-height) | For required or fitted gear inspect a pad-level profile, underside and oblique view. Show how each leg, foot or skid connects to the frame, how the hull clears the ground and how the entrance meets the landing surface. | The ship appears to rest on its hull, the legs look unsupported or the gear is an unrelated attachment. |
| A4.5 [Mechanical architecture](landing-gear.md#shape-the-custom-support) | For custom gear inspect silhouette, clay and the support with contact and decoration hidden. Can you identify the leg or skid and its stabilization? | A plain post or stacked extension carrying either device always fails, even when functional. Surface details disguise a primitive support. |
| A4.6 [Hull integration](landing-gear.md#choose-the-mounting) | Follow the visible attachment into a rib, nacelle, bay or other hardpoint. Compare the joint with the ship's armour and edge treatment. | The mount looks pasted on or the hull form ends abruptly above it. |
| A4.7 [Foot and ankle](landing-gear.md#shape-the-custom-support) | Compare the transition into the contact with the support thickness, whole ship and player. Inspect the inner junction at foot level. | A tiny foot, abrupt termination or oversized surround makes the stance unconvincing. |
| A4.8 [Gear finish](landing-gear.md#inspect-the-assembly) | Match outer and inner surfaces, fairings, joints and mechanical detail to the ship's role and construction. | Only the outward face is finished or decorative seams contradict the mechanism. |

#### A5 Catalogue and craftsmanship

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| A5.1 [Block choice](design.md#survey-the-palette) | Check unfiltered catalogue coverage and inspect representative alternatives for the most difficult junction, including unusual functional families. | A count replaces a choice, or default cubes leave a visible problem that an available shape solves. |
| A5.2 [Surface continuity](design.md#remove-unintended-steps) | Follow grazing highlights across slope runs, mirrored corners, returns and end caps. On every vehicle compare [armour sections](design.md#vehicle-design) at the widest bay and a transition. Trace the weakest join around to the underside in clay. | A constant slab with bevelled edges substitutes for shaping, or teeth, gaps, reversed faces, exposed mounts or abrupt steps interrupt a run. |
| A5.3 [Fit and depth](render.md#check-sloped-glazing-against-the-frame) | Inspect reveals, glazing, insets and joins from both sides and obliquely. Trace frame depth around openings. | Paint or one viewing angle conceals intersections, a paper-thin edge or a missing transition. |

#### A6 Hierarchy and finish

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| A6.1 [Detail hierarchy](construction.md#make-the-surface-explain-the-object) | Independently choose the weakest expanse. Compare earlier and current clay and finish at far, working and close range. Contrast its treatment with a different activity nearby. Identify what the quiet area preserves. | A focal point hides unfinished surfaces. Interchangeable recesses, paint or clutter substitute for construction. Repetition ignores a change of use or variation obscures equivalent functions. |
| A6.2 [Rhythm](space.md#build-rhythm-into-the-grid) | Relate spacing to activity and module size. Follow a run through its first, middle, last and junction bays. Show why the interval breaks. | Arbitrary variation, an endless indistinguishable run or a broken reference edge impairs scale or orientation. |
| A6.3 [Value](construction.md#group-by-value-before-refining-hue) | Inspect a small painted or grayscale view beside clay. Show which groups remain distinct without hue. | Equal brightness erases a key division or clay alone is used to judge paint. |
| A6.4 [Colour](construction.md#choose-a-color-relationship) | Identify dominant and subordinate hues, relative area, saturation and accent placement at the decision point. Compare treatments when emphasis is disputed. | Accents compete with the intended focus or different actions use misleading colour cues. |
| A6.5 [Material](construction.md#separate-material-from-pigment) | Turn adjacent painted, exposed and transparent surfaces under matched light. Compare highlights, depth and contrast. | A single reflection is the only cue separating parts that need to read distinctly. |
| A6.6 [Lighting](space.md#light-the-activity) | Show source, direction, receiving surface and task. Compare a second sun angle and lamps off at matching exposure and pose. | Glare, flat relief, unexplained light or darkness hides a task. A lighting change masks defective geometry. |

#### A7 Human scale and wayfinding

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| A7.1 [Spatial composition](space.md#design-the-empty-volume) | Trace the negative volume from approach through thresholds to destination. Check compression, release, shelter and scale at player height. | Occupied space feels like leftover clearance or fails to frame the destination. |
| A7.2 [Navigation](space.md#help-people-build-a-mental-map) | Follow outbound and return routes. Identify the landmark, boundary or sightline visible before each meaningful choice. | A cue arrives after the turn, disappears on return or repeated bays conceal the exit. |
| A7.3 [Interaction cues](render.md#walk-through-the-interior) | Show the actual decision point, control, hazard and state change at player height. Assume third-person vehicle operation. | The correct control competes with decoration or different states are visually indistinguishable. |
| A7.4 [Large ship and station wayfinding](design.md#lose-a-compartment) | From player height identify the deck, alternate exit and assembly area at each diversion with normal lighting off. | The emergency route depends on colour alone, a hidden sign or a cue beyond the obstruction. |
| A7.5 [Station arrival](stations.md#design-the-port-around-visiting-craft) | Follow berth ID and alignment from the cockpit, then landmarks from airlock through gravity changes to the destination and back. | Pilots cannot distinguish occupied bays or visitors lose orientation at a transition. |

### Engineering and Gameplay Director checklist

Evaluate what the player can actually do. Trace the most consequential failure through the plan and the saved configuration. For every applicable subscore identify the test, revision, assumptions, acceptance limit, measured or estimated result and first failure. Challenge the builder's conclusion with an independent calculation, adverse case or inspection where it could change the decision. When a result depends on alignment, timing, load or another narrow margin, vary the assumption within expected use. Show how the player can achieve or recover the required state. A perfect setup alone cannot establish reliable use.

#### E1 Complete task

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E1.1 [Gameplay promise](design.md#keep-the-gameplay-promise) | Fix user, workload, payload, environment, starting resources, time and acceptance limits. Trace preparation, loaded use, handoff, return, reset and recovery. | An essential transition, counterpart, supply or exit exists only in prose or the target was quietly reduced. |
| E1.2 [Boundaries](engineering.md#check-the-boundary-as-well-as-the-destination) | Test both directions across real seams with the actual counterpart. For [docking](engineering.md#check-a-working-berth) check hold, contact, withdrawal, lateral miss, traffic and exhaust. Test the occupied berth and final alignment from the seat. At stations close the public door and verify independent service access. | Separate successful endpoints conceal an impossible handoff or a negative control unexpectedly succeeds. The visitor hides the interface or blocks the only maintenance route. |
| E1.3 [Site and workload](design.md#plan-a-working-shift) | Trace a real shift, sortie or service cycle. Check capacity, staffing, queues, approach grade, foundations, adjacent traffic, expansion and repair space where relevant. Check [NPC traces](npc.md#read-the-trace) when scheduled actors matter. For [staffed sites](design.md#staffed-bases-and-outposts) and [large ships](design.md#plan-the-voyage-and-decks-together) verify room functions and capacities against continuing use, including handover, living, office and maintenance. | One isolated demonstration hides contention, site conflicts or dependence on an unavailable operator. An invented short deployment or unsupported host removes required facilities. |
| E1.4 [Conflicting evidence](design.md#when-the-evidence-disagrees) | Keep original failures. Locate the first failed leg, inspect actual mesh and support, repeat the same test and explain any model limit. | A narrower body, assumed step, shortened route, alternate goal or clean aggregate report is used to waive a required failure. |

#### E2 Access and enclosure

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E2.1 [Movement](components.md#work-from-the-route) | Test continuous footing, rise, headroom, turns and the full suited envelope from outside to the actual seat or workplace and back. Check waypoints for detours. Apply the [walk-in assumption](design.md#landing-gear-and-boarding-height) of up to 50 cm inclusive per rise. | A body sweep without support is claimed as walking, or fixed stairs were added solely to reach ground on a small vehicle. A 25 cm cutoff drives rejection or an assumed step is reported as verified walking. |
| E2.2 [Interaction](engineering.md#model-the-task) | Check supported stance, hand reach, unobstructed target, control response, seat release and space for tools or carried items. Distinguish an on-foot reach test from third-person driving. | An empty approach or visible panel substitutes for a usable control or release. |
| E2.3 [Occupancy](engineering.md#check-simultaneous-occupancy) | Test occupied seats, crossing traffic, simultaneous users and staggered sequences. Include the last person out and recovery if a route is blocked. | Actors share an occupied volume, a queue blocks operation or a claimed alternate exit shares the obstruction. |
| E2.4 [Enclosure and maintenance](design.md#shape-the-build-around-changing-tasks) | Demonstrate travel closure, open access, isolation, removal and replacement with adjacent hardware present. Justify intentionally open spaces. | A compartment stays open for convenience, a service face is trapped or closure alone is claimed to prove airtightness. |
| E2.5 [Large ship and station escape](design.md#lose-a-compartment) | Block the main crossing and primary exit in separate trials. Trace independent routes from each occupied zone through deck changes to refuge or rescue. Check assisted passage and capacity for the last person. | Both paths share a failure, queues trap occupants or the route ends at an unusable hatch or undersized refuge. |
| E2.6 [Orbital access](design.md#space-habitation-and-recovery) | For large ships and space stations check gravity transitions, suit preparation, external replacement and alternate EVA return within reserves. | A worker lacks reachable controls, clearance for the load or recovery when the entry fails. |

#### E3 Mechanical choices

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E3.1 [Opportunity and comparison](design.md#compare-fixed-and-moving-prototypes) | Overlay working, travel and service states. Consider hinges, pistons, rotors or combinations, including landing hatches. For requested motion or a material conflict motion could solve, compare full-scale fixed and linked sections under identical constraints. | A sketch replaces a required prototype, motion adds a worse conflict or the simpler version is accepted despite failing the task. |
| E3.2 [Joint integrity](blueprints.md#design-a-moving-assembly) | Check parent and child grids, mount faces, axes, pivots, limits, initial pose, links, controls and dependent services in the complete assembly. | A detached prop, unsupported joint or unverified control or service path is treated as functional. |
| E3.3 [Timing and clearance](blueprints.md#timing-and-clearance) | Inspect synchronized tracks, closest intermediate poses, swept volumes, dwell, occupied passage, stowage and return. Refine sampling near contact. | Only endpoints were checked, sequencing collides or the user cannot finish before closure. |
| E3.4 [Loads and recovery](blueprints.md#load-assumptions) | Check payload, inertia, gravity, support reactions, actuator capacity and unrestrained motion. Test a partial jam, power loss and safe restart. | Geometry alone is offered as load evidence, a free mode is ignored or claimed recovery depends on the failed mechanism. |

#### E4 Construction and protection

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E4.1 [Geometry](contract.md#json-and-python) | Verify active catalogue, dimensions, units, minimum corners, rotations, clearances, grid ownership and conflicts in the actual plan. Recheck mirrored and rotated asymmetric parts. | Names substitute for measured bounds or geometry intersects, floats or changes pose on export. |
| E4.2 [Structural continuity](engineering.md#read-the-report) | Trace load paths into supports. Compare confirmed and possible mounts, detached partitions and uncertain damage results. | A critical connection depends on an unexamined possible contact or optimistic partition. |
| E4.3 [Protection by zone](design.md#vehicle-design) | Inspect grades and sections from likely hit directions. Trace coverage through tapered plates and joints to crew, vital systems and escape paths. Verify mounts and clearance after shaping. Explain lighter zones against role and withdrawal needs. For combat vehicles inspect all sides of every power bank and critical internal component in the combat configuration. | Gaps bypass intended protection, reshaping obstructs travel, or block counts substitute for checking actual coverage. An exposed battery or other critical internal component blocks approval regardless of weight savings. |
| E4.4 [Armour cost](design.md#test-the-shape-and-armour-together) | For combat designs compare credible coverage alternatives at equal payload. Show mass delta, the limiting mobility or support margin, energy and mission endurance. | Protection sacrifices required agility or capacity, or weight savings expose critical systems without a defensible trade. |
| E4.5 [Damage and redundancy](design.md#try-the-plan-against-a-real-day) | Disable a credible critical component or branch. Trace surviving power, routes and recovery. Test claimed backups for shared dependencies. For combat vehicles test the largest power loss and a separate shared failure. Prove remaining output and energy for controlled recovery. | A supposed backup shares the failed junction, support, doorway or supply. Loss of a required capability is ignored. Dispatch restrictions or an untested emergency landing substitute for recovery. |
| E4.6 [Large ship and station recovery](design.md#lose-a-compartment) | Isolate one hazardous section. On stations include hub and hangar failures. Separately lose the largest power source or bank. Trace surviving control, essential loads, consumables, medical access and repair or rescue through recovery. | The fallback is inside the lost zone, essential controls lose supply or reserves run out before help or restart. |

#### E5 Power and logistics

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E5.1 [Simultaneous demand](#operating-evidence) | Account for every powered root and dependent device. Compare peak demand, auxiliary loads, usable generation and discharge limits in each phase. For staffed bases, space stations and large ships check the automatic [generation choice](design.md#choose-generation-by-demand-and-environment) and installed capacity against site and scale. | A powered root is unassessed, draws are omitted or peak output is confused with stored energy. A standalone staffed base, space station or large ship relies solely on stored charge. |
| E5.2 [Endurance](operations.md#interpret-the-evidence) | Trace charge, fuel and gas through the full cycle, including reserves, derating, darkness or calm, restart and replenishment. Check consecutive shifts and recovery without resetting resources. | A phase exhausts stock, recharge exceeds available surplus or the return trip relies on an assumed refill. A short watch passes while the base drains its starting charge without replacement. |
| E5.3 [Supply paths](engineering.md#trace-supplies-before-adding-the-shell) | Trace compatible ports and networks from real stock to each consumer, including cross-grid handoffs, settings and a broken branch. Trace receiving through general stores, conveyors, processing where needed, each branch and dispatch. | Adjacency, a visible pipe or an isolated inventory substitutes for demonstrated connectivity. A single working feed is credited as the entire site network. |
| E5.4 [Throughput](operations.md#declare-a-scenario) | Check recipes, compatible items, capacity, conversion rates, tank flow, production time and simultaneous demand against the workload. | A connected network cannot supply the actual rate, quantity or duration. |
| E5.5 [Large ship voyage](design.md#plan-the-voyage-and-decks-together) | Reconcile the manifest with usable storage, transfer paths, embarked craft, service loads and replenishment time through a delayed return and next departure. | A missing supply, assumed shore service or reset of reserves makes the voyage appear repeatable. |
| E5.6 [Station services](stations.md#keep-the-station-operating) | Match visitor and fleet loads to peak transfer rates and stocks. Repeat with shadow from berthed ships, loss of a solar wing where fitted and a delayed delivery. | Busy berths, isolation or a late shipment exhaust reserves or prevent the next cycle. |

#### E6 Mobility and clearance

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E6.1 [Operating envelope](mobility.md#check-your-ship-or-rover) | Run the final loaded plan after shell or equipment changes. For large ships compare departure, peak cargo and return loads including carried craft. Record mass basis, payload extremes, gravity, atmosphere, terrain, speed and available room. | An empty or earlier revision, an unbounded mass guess or an ideal environment stands in for required service. |
| E6.2 [Flight authority](mobility.md#thrust-and-stopping-room) | Check control direction, gyro authority, unobstructed six-axis thrust, density endpoints and breakpoints, gravity and power on outbound and return legs. Test exhaust against the actual landing area. | Hover is treated as braking reserve, a weak axis is skipped or a plume intersects the approach or berth. |
| E6.3 [Stopping room](mobility.md#check-what-the-solver-leaves-out) | Independently calculate reaction distance plus braking distance from the leading extent using net opposing acceleration. Check lateral, descent and reverse cases where applicable. Keep the original result beside any revised speed. | Delay, gravity, grade, traction or a limiting direction is omitted, or the stop exceeds usable space. |
| E6.4 [Wheel loads](mobility.md#axle-loading-under-braking) | Check driven pairs, centre of mass range, static and braking load transfer, axle groups, reverse travel and grip. | An axle unloads, the support assumptions contradict the contacts or ideal traction hides a failure. |
| E6.5 [Travel and failures](mobility.md#travel-clearance) | Sweep terrain, grade changes, breakover, overhangs, steering through both locks and intermediate angles under compression. Test relevant low traction, lost propulsion, thin air or failed supply. | A flat sweep, endpoints alone or nominal conditions conceal a strike or loss of required control. |
| E6.6 [Landing gear](design.md#landing-gear-and-boarding-height) | For required or fitted gear identify stock gear or trace each custom leg, foot or skid from its contact pad to the frame in the plan and saved build. Show contact points, loaded and empty balance over the support footprint, hull clearance, touchdown, lock, release and departure. Retest boarding and exhaust clearance on the actual gear. Exercise travel and jam recovery if retractable. For field landings test uneven support, a local obstruction and slopes during loading and unloading. | Missing required gear, magnetic plates on the hull instead of custom supports, hull contact before feet, unstable loading, blocked departure or a boarding test using the old floor height. An ideal pad or attitude sweep substitutes for the intended terrain. |
| E6.7 [Load path](landing-gear.md#choose-the-mounting) | Classify each mount. Trace actual contacts through supported interfaces to the frame, including any extension above stock gear. | A spacer escapes custom review, a plate mounts to the hull or an apparent connection lacks a mating surface. |
| E6.8 [Lateral support](landing-gear.md#shape-the-custom-support) | For custom gear follow lateral and fore-and-aft load paths through both ends of braces or the reinforced section into the frame. | A long unbraced post, detached brace or decorative member is credited as stabilization. |
| E6.9 [Contact configuration](landing-gear.md#plan-before-placement) | Compare contact dimensions, orientation, spacing and first contact with the intended terrain and loading extremes. Check the shorter alternative. | Trim strikes first, extension height has no purpose or locking is used as evidence of load capacity. |
| E6.10 [Service and recovery](landing-gear.md#inspect-the-assembly) | Demonstrate access for replacement and release. Check deployment and recovery from a jam where applicable. For distributed heavy gear assess loss of one assembly. | The device is trapped, the recovery control is inaccessible or a failure leaves no credible recovery plan. |

#### E7 Mission equipment

Unless the brief explicitly specifies an initial power state, skip the enabled flags for weapons and propulsion throughout review and handoff. Do not prescribe a parked configuration, deduct points or raise a warning for those defaults. Check actual controls, firing, thrust, power budgets and interference during the requested task. Enabling a gun does not fire it. An enabled thruster alone establishes no thrust demand.

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E7.1 [Working cycle](design.md#follow-the-task-across-boundaries) | Trace each essential tool or device through activation, useful reach, work, reset, resupply and shutdown. Test with actual neighbours and payload. | Enabling a device is mistaken for performing its function, or capacity and reach fall short under load. |
| E7.2 [Weapon coverage](operations.md#interpret-the-evidence) | Check fixed aim, turret axes, limits, range, first obstruction, traverse, stock per mount, reload path and loss of a mount. | A cardinal ray is treated as full coverage, ammunition boxes as shots or power switching as firing. |
| E7.3 [Shared space](#operating-evidence) | Overlay crew movement, visitors, docking lanes, exhaust, firing sectors and moving hazards across operating states. Check actual transitions during use. | The operator must enter a hazard to disable it, or a required task conflicts with another active system. |
| E7.4 [Station traffic](stations.md#design-the-port-around-visiting-craft) | Check berth compatibility, dwell times, queues, support fleet facilities and simultaneous moves including an aborted arrival. | A connection fits but the ship, approach, service time or safe withdrawal does not. |
| E7.5 [Station expansion](stations.md#seven-station-scenarios) | Overlay the next module, its supports, access and utility demand on the operating station. | Growth blocks a route, shadows required generation or depends on unavailable capacity. |

#### E8 Delivered state

| Item | Evidence to inspect | What prevents a 10 |
|---|---|---|
| E8.1 [Compatibility](blueprints.md#catalogue-and-version-handling) | Match versions, catalogue, [mod profile](mods.md#select-a-profile), dependencies, IDs and supported fields. Check [preservation](blueprints.md#preservation-requirements) on refits. | Unknown parts, lost source data or changed dependencies invalidate the reviewed design. |
| E8.2 [Round trip](blueprints.md#configure-devices-cargo-and-joints) | Compare reviewed plan, writer and reimport by root, kind, corner, pose, colour, links, device settings, groups, toolbar targets, stock and charge. Check the rendered revision. | Counts alone hide a mismatch or an unsupported field is claimed verified. |
| E8.3 [Evidence limits](#verification-and-delivery) | Match evidence to the requested deliverable. For scripted work inspect [integration](integration.md#4-verify-and-maintain) and relevant compilation or trace results. Separate authored, offline, compiled, spawned, observed and independently reviewed claims. | Stale reports, skipped required tests, unsupported gameplay claims or unapproved installation, publication or live work. |

### Decisions and iteration

Use the numbered rows as a review record. The fifteen headings organize the work. They never substitute for their individual checks. Apply the linked guide in full where it governs the design. The failure examples illustrate common problems and do not exhaust the criteria.

At both reviews independently challenge scope against the user's brief and the applicable design defaults. Before scoring a staffed base, [space station](stations.md) or [large ship](design.md#large-ships), check the [site requirements](design.md#staffed-bases-and-outposts) against the deck plan, supply paths and generation budget. Large ships also retain every vehicle check and the same eight-round budget. At blockout require allocated space, feasible connections and calculated capacity. For large ships and space stations include alternate routes and emergency reserves. For stations reconcile all [seven scenarios](stations.md#seven-station-scenarios) with the numbered rows at both stages. At final require fitted facilities, checked routes and a repeatable operating cycle. Missing essential functions require revision, even when the submitted scenario passes. Record any user-directed exceptions.

1. **Set scope before scoring.** Record the brief, constraints, stage, revision, director, reading coverage and blind impression. Assign extra requirements to one owner each. At blockout Art judges identity, architecture, reference direction and major spatial relationships. Engineering judges the working section, feasibility, protection and budgets.
2. **Account for every assigned ID.** Record a finding and specific evidence for each. Use a separate result per ID even when several share a view. Give the relevant feature or location and the observed outcome. Where applicable include the original limit and actual result. For any shortfall identify the change and test that could resolve it. A file list or “looks good” is insufficient.
3. **Handle exclusions explicitly.** Use “not applicable” only for a capability genuinely outside the brief, with a reason. During blockout mark future finish or saved-state checks “deferred” and name the evidence needed at delivery. Revisit every deferral at final review. Missing evidence, failed tests and difficult work are never exclusions. Keep live-only questions outside an offline claim and name the first unverified transition. An offline defect still counts.
4. **Audit before accepting.** The builder checks the two independent records against every ID and applicable guide obligation. Return missing, duplicated, stale, unsupported or wrongly excluded findings to their owner within the same round. Never fill in a director’s score. A deferred final item, an unresolved contradiction or an outstanding required check blocks approval. Recheck earlier failures against the original boundary and inspect regressions in the other discipline. Keep full scorecards private with the build and link them in the handoff.

Collect both decisions before sharing conclusions. For builds other than vehicles and space stations, mark each applicable item satisfactory or revise. Require both directors to approve all their applicable items on the same revision before detailing and again before delivery. For vehicles and space stations follow the stopping rule below. Resolve objections against the brief, revise and retest. Both must reassess the same updated evidence. Reopen blockout if the underlying layout changes. Preserve dissent and explain declined suggestions. Keep the final pair if a final review reopens the layout.

### Vehicle and space station scoring and stopping rule

Each director independently scores **every applicable numbered subcriterion they own** from 0 to 10 in each round. Split mixed requirements into separate visual and functional questions. Keep criteria stable across revisions. A category inherits its lowest applicable score. Identify the weakest decision even on an excellent build.

| Example ID | Score | Evidence and finding | Change and retest |
|---|---|---|---|
| A6.3 | 8 | Rear approach 02, painted thumbnail. Door and wall merge at a distance despite their different hues. | Darken the reveal and compare the same view at the same exposure. |
| E6.3 | 5 | Loaded lateral stop, 20 m/s. Ideal 33.43 m plus 20 m delay exceeds the 40 m lane. | Increase braking capacity or agree a lower operating speed. Repeat at full load and retain the original failure. |

- **0** means absent, contradicted or entirely unsupported. **1–4** means major defects. **5–7** means functional or recognizable with material weaknesses. **8–9** means strong with a specific remaining shortfall.
- **10** requires affirmative evidence of excellent execution for the current decision against the brief, the guides and relevant references. A rule violation, unresolved defect, failed required check or missing required evidence prevents a 10. Prototype status never lowers the standard. State what requires live verification separately. An offline score cannot certify live behaviour.

One round is one complete pair of scorecards for the same revision and decision. Blind impressions, recovering missing files and the scheduled handover are not extra rounds. For each vehicle or space station count **one shared budget of eight rounds** from the first scored blockout through delivery. Replanning costs no rounds. A new pair of scorecards on a revised blockout still counts. Never reset it for a new revision, reviewer or stage.

1. Advance from blockout only when each director awards 10/10 on every applicable item in their own checklist and both explicitly approve the same direction. If budget remains, detail it and obtain a new paired decision on the finished design.
2. Finish successfully only when both explicitly approve the same final revision with every applicable score at 10/10. No averaging, rounding up or trading appearance against function. Otherwise address the shortfalls, rerun affected tests and have each director rescore their own checklist against the revised design. Do not spend rounds resubmitting unchanged evidence.
3. Stop after round eight, even if it ends at blockout. A perfect final pair on round eight passes. Otherwise retain the best evidenced revision as **provisional**, show both scorecards for it and report remaining defects, failed checks and the round reached. Never award approval by exhaustion or submit an unreviewed edit as the result.

For any build, recover incomplete reading or missing reviews. If a director becomes unavailable, bring a fresh replacement through full reading and independent assessment. If a concrete blocker prevents further work, report it and keep the result provisional. Keep review history with the work and summarize decisions, changes, remaining limitations and the actual approval status in the handoff.

## Check an occupied berth

For a berth, use a real host and visitor. Run `gridforge dock local/transfer.json --host Store 0 --visitor Hauler 0 --gap 0 --travel 52` with the actual names, row indices and cell distances. Check the empty lane, hold, contact, occupied pedestrian route and withdrawal. Shift the visitor sideways one cell in a copy and expect failure. Review the coupling from the seat and loading side. If the sill hides the interface, verify an alignment mark outside the blind spot at hold and contact.

## Operating evidence

Read `docs/operations.md` (under `.gridforge/` in managed projects). Embed a `checks.operations` profile for every independently powered root. Run `gridforge operate plan.json` and use `--require-operations` for validation and export when all roots require profiles. Otherwise run `gridforge validate plan.json --mounts` and account for every unassessed root. For a passive object, document the absence of powered functions and test its actual task. Include dependent devices in the parent budget and keep any unverified supply path open. Never hide a missing power source by calling a powered device passive. A host emitter needs the same evidence. The host must supply the declared fuel, charge, cargo and ammunition.

- **Power the job.** Account for simultaneous production, lighting, gas conversion, pilot or crew demand and propulsion. Inspect actual SDK ratings and add missing loads to `auxiliary`. Place panels with open sky and leave space around turbines. Use derated availability, then run a calm night or eclipse through to recovery. Match reactor fuel to the actual inventory and repeat with a lost source. Reserve energy for restarting and departing.
- **Size the return trip.** Use maximum loaded mass. Connect surface, thin air and vacuum with `end_density` and test the reverse sequence. Give each phase conservative gravity, time and vertical travel. Compare each axis at the weakest point. Atmospheric and ion motors depend on air in different ways. Hydrogen needs a cargo-fed ice converter, tank capacity, discharge flow and explicit fill. Set minimum final battery and tank fractions. Record the speed, worst brake distance, lowest lift ratio and remaining supplies. Move blocked nozzles before adding power.
- **Arm for a specific assignment.** Decide whether any weapon belongs on this build. A patrol ship may need forward fixed weapons and lateral turret cover. A rover needs clear sights above the cab through suspension travel. Keep base approaches visible without crossing doors, traffic or friendly berths. Choose required `sectors`, clearance and `ammo_per_mount`, trace compatible stock to each mount and inspect the first obstruction. Check local up, traverse space, access and overlapping views. Recheck with the visitor present and a mount disabled. A clear cardinal ray alone cannot prove safe tracking or sustained fire.

Read `docs/mobility.md` (under `.gridforge/` in a managed project). Use the separate [thrust, axle load and terrain checks](mobility.md#check-what-the-solver-leaves-out) before accepting an ideal stopping distance. Declare loaded mass, environment, test speed, stopping room and power assumptions. Run `gridforge mobility` on the actual finished plan and again after any equipment or shell change. Inspect equipment indices, missing loads and the weakest braking axis. Test a failed battery, blocked exhaust or low traction. If the SDK or ratings are unavailable, list the unanswered checks. Never infer flight from the number of nozzles, driveability from an empty sweep or native function from a render.

Explain unresolved fallbacks and distinguish proxy, SDK and in-game views. Keep independent review separate from self-review. Never present an offline estimate as measured movement.

## Run a bounded correction loop

1. Run `gridforge inspect local/plant.json --mounts --isolated --cut 8 --output local/review-01`. Use a fresh review directory each time. Omit `--isolated` when roots may touch. Inspect `report.json` and the exit code. On failure check stderr, the issue code and the zero-based root-local placement index. Syntax errors or unknown blocks can prevent rendering. Never interpret an empty list of declared tests as verified usability.
2. Open `sheet.png` with an image reader for four views. Inspect the full layout and an appropriate cutaway. Compare approach, interior access, silhouettes, sightlines and exit. Use `gridforge locate local/review-01/preview.json 0 0 0` with the actual diagnostic cell to find source placements and projected pixels. Use `--highlight` with a global part index. If image inspection is unavailable, state that explicitly and rely on the report and preview index.
3. For an overlap, compare the affected rows. `gridforge repair local/plant.json local/proposal.json --limit 4 --mounts` tries upward shifts on a copy. Accept an edit only when it preserves the route, support, appearance and function. If the same issue recurs, change the layout. Never drop blocks or assertions to force success.
4. For an isolated block, bridge a real opposing mount or split an independent root. Test both sides of each claim, such as a powered door and a disabled producer. Remap every dependent check when adding or removing placement rows.
5. Repeat inspection after each change. Save the last passing plan and review together. Export only after success with `gridforge export local/plant.json --namespace Example.Construction --mounts --isolated --output local/scripts` using the host namespace and the same isolation rule. Compile both files with the host's queued simulation call. In an existing consumer preserve its lifecycle and generated method names.

## Verification and delivery

Return the relevant editable sources, checks, previews and staged builders. Summarize the changes and distinguish declared scenarios from observed behavior. Keep design iteration offline. Finish the full feature and pass all applicable offline tests before launching SE2. Keep the 12-second limit per offline test including setup and cleanup. Batch native-only checks for the finished revision into one planned session outside that limit. Start again only for a necessary dependency such as a same-version reload or after fixing a failure and passing offline checks again. Never auto-retry or interrupt an occupied session. No desktop control. Report generated paths, catalogue identity, assumptions, failures, compiler results and outstanding native gates separately. Never claim a proxy box proves a working mount, path, vehicle, power supply or save round trip.

## Rehearse NPCs

For an encounter, define a scenario alongside the plan and run `gridforge npc plan.json shift.json --replay shift.html`. Use a positive integer ticks and an actors list. Each actor has a distinct id, a home cell, optional response cell and stops with at, task and wait. Positions are minimum foot cells. Include events with actor, tick and event (alarm, clear, casualty) and expect rows with actor, tick, state and optional task or at. Check both sides of interruptions and verify the return route. See `docs/npc.md` for scenario fields. Retain the report for the agent's next pass. State explicitly which movements and task labels were modeled. Never claim these execute a game behavior tree.
