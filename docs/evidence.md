# Extraction record

## Sloped glazing in offline SDK views

On the third local Glasshouse design, ordinary inspection and a studio render agreed on six separated ridge contacts among 18 neighbouring pairs. Each measured separation was at least 1.58 m. Stillwater also had six ridge gaps. Reversing the sloped panes in memory removed all six failures in each study. Two partial contacts with a sign remained for visual review on each. Meridian returned no gaps across 14 neighbouring pairs.

The [projection check](render.md#check-sloped-glazing-against-the-frame) also passed a synthetic regression where opposing poses occupy identical cells but only one reaches the header. These results concern visible mesh separation. No consumer files were changed and no game session, structural attachment or airtightness test was involved.

## Operating studies with the 4.1.1.97 catalogue

Both [test stands](operations.md) passed offline mount, network and operating checks. GridForge rendered them via the live consumer launcher. They illustrate systems layout. No game session, inventory loading or native operation was tested.

- Crosswind used an assumed 40 t loaded mass, three propulsion classes, 10 m/s approach speed, 45 m stopping allowance and 20% lift margin. Two 200 m ascent legs and a 400 m descent ran through a synthetic atmosphere and back over 150 seconds. The weakest estimated lift ratio was 4.85. Stored hydrogen fell from 6,400 to 2,887.5 SDK units with 200 ice consumed. The original converter touching the tank lacked a cargo feed. A separate branch corrected it.
- Battery Point used a reactor, battery and three different ammunition types. The 300 s watch included 3,000 auxiliary units and 3,030 total demand. A reactor above the junction obstructed the right sector. Moving it below cleared the four requested horizontal directions. The static turret view does not prove deployment, tracking, loading or firing.
- The large GatlingTurret600 socket in this SDK fell outside the conveyor alignment tolerance. That placement remains unverified. Keep the failed network check until a usable route can be demonstrated.

## Connected designs with the 4.1.1.97 catalogue

The [supply check](engineering.md#trace-supplies-before-adding-the-shell) exposed breaks in several earlier designs. A structural attachment can leave opposing conveyor ports mismatched or a machine isolated. Earlier evidence below applies to the tested revisions only. No live trial followed these changes.

Separate designers iterated on the exterior, the player route and the service layout. The selected revisions went through another inspection with the SDK socket graph and isolated network renders. The models, images, catalogue and compiler logs stay private. The numbers below count internal joints, excluding the gap between paired grids.

| Study | Parts | Network blocks / joints | Offline observations |
| --- | ---: | ---: | --- |
| Haven freight base | 1,561 | 64 / 65 | A buried main feeds three stores, retail, fabrication and the roof gas plant. Four supported return routes and 20 clearances passed. Removing a tank collar, retail riser or intake elbow broke the corresponding paths. |
| Brindle yard tug | 439 | 8 / 7 | A small branch climbs from storage to the cab. The connector keeps its 1.5 m cargo path. At 14 t and 5 m/s the estimated stop was 2.32 m at 0.55 friction. At 0.1 it rose to 12.74 m. Four lamps and four trim blocks rely on possible contact. |
| Sounder survey ship | 1,290 | 49 / 48 | Aft storage feeds two underfloor branches. At 2,600 t in vacuum from 5 m/s, estimated worst stop was 37.95 m. Rolling the aft store broke both side ports. Two extinguishers rely on possible window mounts. |
| Puffin crew launch | 1,368 | 2 / 1 | The nose connector feeds storage directly. At 65 t and 5 m/s in vacuum, worst stop was 9.85 m. Two batteries offline caused a deficit. |
| Iris first-aid post | 328 | 9 / 8 | Both tanks and the survival kit trace to the ice converter. Rotating the cargo container kept the same occupancy and broke the port match. Service above the roof assumes EVA access. |

Brindle approached Haven over 17 m and Puffin approached Sounder over 12 m. Both straight sweeps passed at contact and at a 25 cm hold. Shifting either visitor 25 cm sideways failed alignment. The occupied yard needed a revised stop in front of the moved trade terminal. Its 80 m walk from the cab and back passed. The driver needs help reversing and the pilot loses the mating face below the sill on final approach.

An independent audit of Haven matched installed server components, inventory limits and recipe lists. The smelter can turn 140 iron ore into four steel plates for one heavy-duty plate at the assembler. The gas generator needs ice. Losing it cut all three hydrogen tank feeds and the survival kit supply. There is no oxygen buffer. Simultaneous modeled demand including one suit was 4,865 SDK rate units. Rated solar plus wind fell short by 1,465. One full battery covered the calm-night scenario. This budget assumes the stated loads and availability.

The revised Marmot connects 15 devices. With conversion active and 500 auxiliary units the 1,600 supply leaves 120 in reserve. The revised Meridian connects five devices. Ten lights depend on possible contacts, and upper gallery access is unresolved. The four courier studies and 24 seeded industrial cases passed the supply, route and mount checks. Unfinished silhouette alternatives are drafts.

GridForge compiled the two paired exports, Iris, Marmot and Meridian offline with the installed retail compiler. The catalogue, threshold, builder, spawn and reload compilation cases passed with zero launches. All renders used GridForge. Shading, glazing, procedural armor, animation poses and light limits remain approximate. No native lock, walking, transfer, manufacturing, refill, switching, flight or driving was observed. Mass, friction, resource rates and braking are scenario assumptions.

## Contour studies with the 4.1.1.97 catalogue

Three fresh agents each compared three arrangements and built a new design. The lead reviewed successive SDK renders. Agents also reviewed one another's work before the last edits. All images came from GridForge. The private gallery pairs the first full build and the selected revision at eight angles in [three finishes](render.md#separate-shape-from-paint). Each camera fits its subject independently. The final generators reproduced the plans byte for byte. The inspection reports and paired render sets matched the corresponding plan hashes.

| Study | Visible change | Offline results and limits |
| --- | --- | --- |
| Lark, 1,405 parts | The twin rails moved aft and gained swept roots, a shallow crest over each engine bank and rounded tips. Clay exposed a protruding tab at the lip. A corner over its matching inverted corner removed it. | All parts connect via confirmed patch contacts. Thirteen ion jets cover six directions with eight cells of box clearance. From 10 m/s in vacuum, longest estimated stops were 15.15 m at 50 t and 21.21 m at 70 t. Removing one battery left a 250-unit deficit. An obstruction failed both locker withdrawal checks. |
| Fennec, 736 parts | In overhead outline the rectangular body gained a waist behind the front arches. The last review removed tabs above the sill and darkened the spoiler to reduce glare. | All parts connect via confirmed patch contacts. No sampled tyre contacts at rest or at 5° intervals from −20° to +20° with one cell of compression. The dash hides near ground. At 20 t, 9.81 m/s² and 10 m/s, estimated stopping distance increased from 8.49 m to 50.97 m when assumed traction fell from 0.6 to 0.1. |
| Halcyon, 1,051 parts | The station gained a flared hub, a recessed entrance and a lit lip visible below the pier. The roof and underside use matching diagonal returns. | Two 44 m supported round trips and three clearances passed. Closing the door blocked the contract route and preserved battery access. Confirmed contacts reach 1,044 parts. Six rail lights and the extinguisher depend on possible contacts. The upper ring and cupola are exterior structures. |

These are local studies. The [contour exercises](design.md#remove-unintended-steps) describe the method. Flight and driving estimates use assumed loads and interpreted SDK units. The marker lanes and cameras test sightlines. No native attachment, collision, docking, walking, interaction, power, actual mass, flight or driving test took place. There was no in-game visual comparison.

## Offline design iterations with the 4.1.1.97 catalogue

Three agents developed original layouts, each from three arrangements. GridForge generated the comparison boards, SDK mesh sheets, player-height views and occupied-volume inspections. Cross-review by other agents identified the dim hatch, long rear mudguards and ambiguous public turn. The final edits added a hatch border and canopy corners, shortened the fenders and extended the kiosk header. The lead agent inspected the revisions. The cross-review covered the preceding versions. No independent human or in-game comparison took place.

| Study | Observed offline | Remaining uncertainties |
| --- | --- | --- |
| Dart, 792 placements | Nine ion jets, six force directions, eight cells of box clearance per nozzle, three batteries, six gyros. Assuming 36 t in zero gravity at 10 m/s, worst estimated stop 21.82 m sideways. Peak demand 3,750 against 4,800 available in SDK rate units. Disabling battery row 1 left a deficit of 550. | Actual mass, control authority, battery state, exhaust damage, access and flight |
| Marmot, 612 placements | Three wheel pairs. At 30 t, 9.81 m/s², 1.25 m assumed tyre radius and 0.6 traction coefficient, ideal stop from 10 m/s was 8.49 m. A coefficient of 0.1 failed the 30 m limit. Earlier steps intersected sampled tyres. No sampled contacts remained at rest or ±20° with one cell of compression. | Terrain contact, turning radius, tyre slip, suspension travel, cab entry, tank transfer and driving |
| Meridian, 464 placements | Two supported routes and three clearances passed. Closing the declared aperture blocked the kiosk task while preserving battery access. The same view showed the closed panels and exposed terminal, with a second open render omitting the 17 local lights. | Upper gallery access, utility connections, power, door operation and actual walking |

All three passed the opposing-direction mount and declared engineering checks. The mobile layouts also passed the [straight out-and-back estimates](mobility.md) with additional marker roots. The seat cameras showed the central target and paired guide posts. Markers were temporary visual references. These calculations use author-supplied loaded masses and interpreted SDK units. No measured acceleration, mass or power is claimed.

The renderer now reads armor tile tables and wheel attachment anchors, poses sliding panels and wheels, accumulates transparent layers and lights nearby surfaces. Local shadows, tile transform conventions and displacement remain limitations. Some indicator and plastic maps use fallback channels. Gyros remain at rest. See [renderer limits](render.md). No SE2 launch, compilation, spawning, publication or consumer migration was involved in this pass.

## Initial offline design and SDK rendering

On Windows with the local 4.1.1.97 catalogue, the installed Mod SDK and an offscreen OpenGL context, a geometry sweep resolved source models and loaded vertices for all 361 catalogue entries in four batches. This checked asset lookup and geometry loading. It did not render or visually approve every block. Visual bounds sometimes extend beyond or fall inside the solid placement boxes, particularly for moving assemblies. The renderer leaves the placement model unchanged.

The four courier studies passed the declared clearance and direction checks. Swift has 357 placements. Review of the Yoke and Swift images led to a lower nose, sloped cheeks and taller fins. The revised ship keeps its aft hatch between the drives. These are form studies with unverified flight, power, exhaust, suit movement and cargo interaction. The synthetic obstruction test blocks the declared aft approach.

The project wrapper rendered Swift and the isolated Plant rover at eight angles and Plant from a doorway approach at six cells of eye height. The images showed the cockpit, aft hatch, suspension wheels and closed door. There were fallback channels for the charge indicator and plastic. Armor uses approximate tiling, glass and lighting use studio shaders, and subparts use static poses. See [renderer limits](render.md). No SE2 session, native comparison, independent review, consumer migration or publication took place.

## Walking, driving and crew

The Windows 4.1.1.97 batch at GridForge `642eed1` and Hostile Frontiers `8eb3b9d` passed. It loaded 67 production scripts plus five generated or test scripts. The agent workflow generated Plant from seed 23. Its 145-block structure and 53-block vehicle shared a coordinate frame. The four-view drawing uses solid proxies. Native views show the glazed approach, cargo and rover from player height. The retained seven captures, logs, exact sources, hashes and failed attempts stay local.

| Test | Recorded result |
| --- | --- |
| Host integration | The B01 builder produced service, uplink and alarm roots with 298, 38 and 10 blocks. The player reached the service room on supported feet at tick 372. |
| Plant | After positioning outside the entrance the walking driver used movement inputs. It reached supported interior targets at 676, 693 and 717. A scripted inventory insertion added one plate from 1.74 m. Both doors were open and enabled, supplied lights changed from 12 to 0 and back to 12. |
| NPC | A neutral worker created through the production crew helper started at the relay gate. The production movement order led to supported arrival near the rack at tick 420 and return near the gate at 540. The offline shift is a separate model. |
| Damage | Four predicted contacts connected five rotated cubes. Destroying the centre block produced two independent pairs by tick 540. |
| Driving | The player took the cockpit. Native wheel input moved the rover more than 3 m, then reversed and braked. At tick 1983 it was parked 0.090 m from the longitudinal starting position with all 53 blocks and four powered wheels. |

The initial layout lost three lamps against glass. The revised generator attaches these to the ceiling. The next trial revealed an unsupported moving platform. The final EmptyWorld lab used SE2's static-grid override and applied only downward impulses to simulate suspension load. No driver wrote horizontal motion. This does not certify planetary handling, player-operated inventory UI, autonomous navigation under combat, campaign persistence or release-quality visual design.

The subsequent 74-test offline pass included real headless Chromium canvas checks on a synthetic collision fixture, deterministic shifts, a replay inspector, setup isolation, cancellation and ownership decisions. The [builder target](native.md#host-supplied-builders) compiled against both installed analyzers. The Playtest build has no native acceptance claim.

## Native Threshold on Windows retail 4.1.1.97

A clean clone at `5350e16` passed the Python suite and retail compilation before launching the [native batch](native.md#run-a-native-batch-from-a-clean-checkout). The earlier `be969ac` attempt failed during project loading. Its unordered project envelope lost the vanilla dependency. The owned process and world were removed before correcting the field order and repeating offline checks.

| Observation | Result |
| --- | --- |
| Catalogue | Fresh EmptyWorld callback and local join returned 361 prefabs. Canonical data digest `85ef935aefc8e94e31a5dfc7d1c73e19927734ef0b3f6943a7c53efcccf80cad`. The previous catalogue was used only for preflight. |
| Spawn | The freshly exported Threshold compiled and spawned once as one grid with 33 blocks. |
| Five captures | Front closed and lit, front open, closed and dark during blackout, reopened after restoration, then reverse view with battery and rail. |
| Power | Two supplied lights and an open door at tick 600. Both lights and door unsupplied at 840 and 960. The opening request during blackout left the door closed. Supply returned by 1080 and the door opened by 1200. |
| Persistence | The same-build autosave loaded without a second spawn. Both reload samples showed 33 blocks, two supplied lights and an open door. Pose stayed within tolerance and the sorted paint values matched. |
| Cleanup | All three owned worlds were removed. The archive, checkpoint and original logs remain local. |

The initial checker expected exactly one reload report. A second complete report arrived at tick 480 during shutdown. Checker `23389e1` verified both against the original archive, including timing and identical state. All 52 offline tests passed, including negative cases for missing, repeated and inconsistent observations.

A separate wheel-only project generated Plant with 198 blocks across two roots. The original and fresh catalogues produced identical C# and the fresh export compiled. This did not test walking, driving, Hostile Frontiers gameplay, independent asset acceptance or another engine version.

## Origin and scope

Read-only reference was Sentry’s Hostile Frontiers at 6a46b75. The internal tool began with catalogue and doorway work in 3f2ec5b. Later changes added reload and traversal checks (4bdb576), terrain approaches (9029a3e), damaged dynamic grids (19b40fc) and regional multi-root generation (6464db3). The parent initially retained its implementation. It now consumes the standalone library as recorded below.

| Source area | Extracted | Deliberately left in the host |
| --- | --- | --- |
| forge.py, catalog.py, Catalog.cs | Pose math, occupancy, log join and callback | Import-time global catalogue, fixed project paths |
| b01.py, industry.py, rover.py | Structural helpers, axle pattern, progress | Finished sites, vehicle identities, cargo, docking and terrain placement |
| Forge.cs, RegionSites.cs, regional.py, MotorPool.cs | Builder, shared transform, ordered entity array and motion choice | Layout IDs, faction ownership, stock, power scenarios, duty routes, persistence and dispatch |
| test_layouts.py, Door.cs, Tests/Compiler | Orientation and rejection tests, queued spawn pattern, retail analyzer harness | Global battery and door mutations, forced autosaves and journey injection |
| Test.ps1, run.py, Start-Lab, Invoke-Lab, Clear-Lab | Separation of offline, compile and live evidence | Campaign dependency planner, game control, world inventory, checkpoints and cleanup tied to a specific project |

Historical records for 4.1.1.97 describe two 33-block grids with different rotations, door commands, battery cut and restoration, and reload. The original Threshold570 capture shows a lit open doorway and the reverse view with battery and rail. Later walking tests in the parent mod found a 25 cm lip that blocked a character despite valid placement. This motivates physical traversal checks. None of those results certifies this package.

## Initial standalone acceptance · historical

| Tier | Result | Scope |
| --- | --- | --- |
| Packaging | Passed | CPython 3.10.6, clean offline wheel install in a temporary directory outside the checkouts, isolated interpreter, installed console entry point and packaged Forge.cs |
| Offline | Passed | 12 unittest cases with synthetic rows, eight poses, collisions, isolation, partial progress, invalid data, correction, helper geometry, namespaces and deterministic output |
| Catalogue replay | Passed | Reconstructed probe rows from saved bounds and faces. Joined installed vanilla server files. All 361 entries matched including three names with trailing spaces. No fresh native log |
| Layout comparison | Passed | Replayed original part order, lower corners, poses, paints and progress against the extracted library. Compared occupied-cell maps and ordered C# Block calls. Also compared the ported example directly |
| Retail compilation | Passed | Windows, SDK 10.0.101 targeting .NET 9, SE2 4.1.1.97. Catalogue probe, Threshold with and without spawn callback, and a custom namespace with static and dynamic roots and partial progress |
| Standalone game, visual review and persistence | Pending | Other SE2 processes were active. No game launched, no saves created, no independent asset review. The example is an unchanged historical fixture |

| Reference layout | Parts | Occupied cells |
| --- | ---: | ---: |
| Threshold | 33 | 1,629 |
| Six-wheel vehicle | 160 | 2,191 |
| Four-wheel vehicle | 127 | 1,400 |
| Berth | 25 | 180 |
| Yard | 407 | 62,161 |
| Depot | 272 | 41,267 |
| Station without terrain extension | 298 | 21,792 |

The original layout comparison was a one-time extraction audit. Only the doorway fixture travels with the repository. See [native checks](native.md) for reproduction of the standalone compile tier. A successful analyzer run cannot resolve live prefab availability, verify callback execution or establish power, physics or save safety.

## Native verification preparation · 0e8b26d

A fresh single-branch clone built the Python wheel and installed it offline into a new CPython 3.10.6 environment. All 16 tests passed under isolated Python, including four synthetic checks of native evidence. The catalogue probe passed the retail compiler in the clone. The expanded Threshold probe also compiled against the existing local export during development.

With SE2 already running, the [live runner](native.md) rejected launch before staging a world. The waiting command was cancelled at the user's request. No standalone game process or save was created. Fresh extraction, spawn, visual inspection, power switching, reload and cleanup after a live run remain unverified. That launch path is historical and has been retired.

## Offline roadmap and consumer verification · 0.1.0.dev1

- Fifty-one Python tests exercised schema 1, all proper poses against independently reconstructed axes, mount patches, geometry, deterministic source, CLI repairs, route and damage counterexamples, preview coordinates, component construction and replay checks. No external game data needed. The source archive was unpacked into a temporary directory, the wheel installed offline in a clean environment and all tests passed in 1.35 seconds including setup and cleanup. The archive included the agent skill and compiler sources. Both packages were checked for game files and private evidence.
- The existing local 361-entry catalogue produced a seeded two-root industrial project (seed 23, 198 placements). Declared checks and opposing mount directions passed. Its custom namespace export compiled against 4.1.1.97. The generator made no measured power claim. Two independent outputs matched byte for byte for the project JSON, HTML, SVG views, preview index and C# sources.
- The retail compiler accepted the revised catalogue callback, unmodified Threshold export, spawn and reload callbacks, and an isolated blueprint validator call. These cases do not start a game.
- An independent agent queried the door and deliberately placed Threshold row 32 over row 31. Applying the suggested correction recovered 33 blocks and 1,629 cells. Both generated files carried the chosen namespace. Follow-up fixes covered extreme ratings, source indices across roots and the installed command set.
- Static front and isometric proxy views were visually inspected. A Node simulation exercised viewer controls with a mock canvas. No real browser interaction or current in-game visuals were verified.
- Hostile Frontiers b1af0fa adopted the library. Its complete offline suite passed all twelve groups in 7.31 seconds. A separate consumer copy without a sibling source tree reproduced all regional source files, duties, Relay, Rime and Mule from the installed wheel. Local previews for twelve sites, both vehicles and the berth round-tripped without overlaps or disconnected direction graphs.
- Only one retail build was available. No game, player world, asset redesign or publication was involved. Outstanding gates are listed in the [roadmap](../ROADMAP.md).
