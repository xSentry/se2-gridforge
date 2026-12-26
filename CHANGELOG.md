# Changelog

## Unreleased · 0.1.0.dev1

- Added [live project setup](docs/integration.md) for shared source, runtime, guidance and examples. Standalone snapshots remain available.
- Added [operating profiles](docs/operations.md), a strict export option, mixed propulsion and staged power, gas and armament checks. Added the Crosswind and Battery Point test stands.

- Added [conveyor and docking checks](docs/engineering.md), isolated network renders, numbered player tours and [Brindle](examples/brindle.py). Revised Marmot, Meridian and the industrial generator to route real supplies. Review any stored placement indices. Existing designs with logistics blocks now need a matching SDK and a connected network to validate or export. Render dependencies remain optional.

- Added [outline and clay finishes](docs/render.md#separate-shape-from-paint) for inspecting SDK geometry without paint. The [agent workflow](docs/design.md#remove-unintended-steps) now checks the same contour in plan, elevation and a low reverse view before the studio pass.

- Added [Dart, Marmot and Meridian](docs/design.md#run-the-studies), a critique workflow and SDK-based [mobility checks](docs/mobility.md). Added local lighting, layered glazing, armor tile sets, sliding door positions, corrected wheel attachments and tyre contact diagnostics to the offline renderer. Refresh managed projects with the original setup flags to install the new guidance and examples.

- Added matched-scale silhouette comparison, an optional [Mod SDK renderer](docs/render.md) with arbitrary angles and perspective cameras, and a [design workflow](docs/design.md) with four courier studies. Existing projects can opt in by refreshing setup with the render dependencies and `--sdk`.

- Added local agent installation, four-view PNG inspection, shift scenarios and timeline replay.
- Verified retail walking, crew movement, a physical split, lighting, stock access and occupied rover driving in the Hostile Frontiers lab. Moved window lamps onto ceiling mounts. Regenerate affected sites from their seeds.
- Added a host-supplied builder target compiled on two engine versions. The existing spawn target remains the retail default.
- Added all proper rotations, mount cells, versioned catalogue comparisons and delayed grid placement.
- Added multi-root interchange, JSON Schema, seeded industrial plans, engineering scenarios and bounded overlap proposals.
- Added interactive preview, static drawings, section controls and source-row mapping.
- Split compiler checks into bounded cases. Added an opt-in native batch after offline verification and a replay checker for concurrent shutdown observations.
- Verified fresh catalogue extraction, a powered Threshold and same-build reload on Windows retail 4.1.1.97. Added a [consumer guide](docs/integration.md).
- Preserved the original placement aliases and single-root shorthand. New tooling uses the [contract guide](docs/contract.md) and [native workflow](docs/native.md).

## Unreleased · 0.1.0.dev0

- Extracted Python plans, eight poses, grid checks, building patterns and a mirrored vehicle axle.
- Added local catalogue extraction, JSON queries and validation diagnostics.
- Added configurable C# export for static and dynamic roots, a packaged runtime and the existing Threshold example.
- Ported orientation and invalid-placement tests. Added synthetic pipeline tests and standalone retail compilation probes.
- Added a guarded native test runner and checkpoint evidence checker. Live execution remains pending.
- Documented [verification limits](docs/evidence.md) and [public alpha gates](ROADMAP.md).
