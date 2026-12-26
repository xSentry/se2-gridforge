# Extraction record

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

## Standalone acceptance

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
