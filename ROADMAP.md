# GridForge release roadmap

The first alpha should answer one question. Can a developer with a licensed installation start from a clean checkout, build a local catalogue and spawn a checked doorway without another mod or private instructions? [Current evidence](docs/evidence.md) covers offline generation, compilation, fresh extraction and the native Threshold power and reload check. Each milestone below requires its own verification.

## Implementation ledger · 0.1.0.dev1

This snapshot implements the offline features across the roadmap. Version numbers below represent acceptance gates. They are not shipped releases.

| Gate | Available now | Evidence still required |
| --- | --- | --- |
| 0.1 | Clean clone, 361-prefab extraction, powered Threshold, reload and independent consumer | Distribution deferred |
| 0.2 | All 24 rotations, versioned snapshots, contact cells, five rotated cubes splitting into two pairs after damage, corrected glass mounts | Broader coverage of irregular and partial mounts |
| 0.3 | [Interactive preview](docs/preview.md), four-view PNG, SVG, cutaways, selection and headless browser checks | Proxy and in-game views compared for Plant only |
| 0.4 | [Routes, service access, vehicle sweeps, failure graphs and declared power](docs/engineering.md), supported walks, inventory, light and damage trials | Extrapolation beyond measured fixtures needs native calibration |
| 0.5 | [Seeded components](docs/components.md), [offline NPC shifts](docs/npc.md), worker trip and occupied rover round trip | No general claim for arbitrary terrain or vehicles |
| 0.6 | Staging, capture callbacks, reload, evidence and ownership checks, [exchange decision](docs/blueprints.md) | Cancellation and stale ownership use offline counterexamples |
| 1.0 | [Contract 1](docs/contract.md), schema, migration policy, production consumer, builder compilation on two engine builds | Playtest rejects direct spawn and extraction. Full second-build smoke, long-term stability and release remain open |

See the [physical integration record](docs/evidence.md#walking-driving-and-crew) for the exact scope. The working version remains a development build.

Finish the full feature and pass all applicable offline tests before launching SE2. Keep the 12-second limit per offline test including setup and cleanup. Batch native-only checks for the finished revision into one planned session outside that limit. Start again only for a necessary dependency such as a same-version reload or after fixing a failure and passing offline checks again. Never auto-retry or interrupt an occupied session.

## 0.1.0 · First public alpha

**Goal.** Support one documented Windows retail build and one small end-to-end example. Treat dynamic and multiple roots as experimental until separately verified.

| Deliverable | Acceptance and verification |
| --- | --- |
| Python library, wheel and CLI | Build from a clean source archive. Install the wheel without network access into a second environment. Run synthetic tests, query, validate, correct a collision, export twice and compare bytes |
| Local catalogue | From an empty disposable SDK project run the probe against the supported build. Match server files, record build and hash, explain missing rows, reject interrupted logs and verify all example keys |
| C# runtime and example | Compile the unmodified export and a custom namespace with the installed compiler. Stage a fresh EmptyWorld, spawn exactly one 33-block Threshold, check player-height views, operate the door, cut and restore power and reload without duplication |
| Agent and human onboarding | Follow the README and skill independently from a fresh checkout. Resolve one invalid placement from JSON alone. Document catalogue location, project loading and cleanup on failure |
| Distribution | Resolve [licensing questions](docs/distribution.md), choose a licence and channels, audit archive and wheel, record exact supported versions, publish only after explicit authorization |

**Order and dependencies.** Complete implementation and pass the offline suite before the native batch. Freeze the freshly extracted catalogue and generated sources for the doorway pass. Repeat the documented sequence on a clean environment. Review rights in parallel. Require checkpoint evidence and zero leftover owned test worlds.

**Risks.** Parser changes, partial joins, callback registration, transient spawn success, game updates and uncertain distribution rights can each block alpha. Keep the candidate private if any required gate is open. Keep previews and generation experimental until their later acceptance gates. Defer a general launcher, physics predictions and blueprint writing.

## 0.2 · Geometry and compatibility

**Goal and deliverables.** Support all 24 proper axis rotations with stable aliases for the original eight. Capture oriented mount regions where exposed, model opposing contact and add a versioned catalogue diff. Flag unsupported metadata explicitly.

**Dependencies and risks.** Need repeatable extraction and access to patch coordinates. Progress-dependent mounts and hollow volumes can invalidate simple face tests.

**Acceptance and verification.** Reconstruct asymmetric corners for all rotations, preserve all original outputs, test rotated positive and negative contact pairs against native attachment and split behaviour. Detect removed prefabs and changed pivots between two local snapshots. Defer load-bearing strength and dynamic clearance.

## 0.3 · Explain geometry visually

**Goal and deliverables.** Offline interactive 3D occupancy preview with selection by placement index, floor cutaways, orthographic and isometric image export and a JSON mapping of highlighted cells to parts and views.

**Dependencies and risks.** Use stable coordinates and original proxy geometry. Bounding boxes conceal usable voids. Label proxies and avoid redistributing game models.

**Acceptance and verification.** Compare fixed-camera renders of asymmetric fixtures with known extents. Select a collision from JSON, recover both placements through the view, and inspect corresponding local native captures. Verify the preview works offline. Defer photorealistic rendering and live game synchronization.

## 0.4 · Accessibility and engineering checks

**Goal and deliverables.** Check supported paths between declared entrances, consoles and exits, headroom, service space, vehicle envelopes, mount graph disconnection after damage and power supply versus declared loads per root.

**Dependencies and risks.** Require calibrated suit and vehicle dimensions, supported-door states, mount data and measured electrical semantics. Slopes, steps, moving parts and conditional load can defeat occupancy approximations.

**Acceptance and verification.** Pair a traversable route with a blocked lip, a reachable panel with an obstructed one, a removed support with a redundant route and an energized load with an isolated battery. Compare reports to actual walking, driving, damage and power trials. Report uncertainty. Defer stress simulation and arbitrary network solvers.

## 0.5 · Components, buildings and vehicles

**Goal and deliverables.** Parameterize bays, service cores, stairs, landing pads, chassis and parked vehicles. Compose deterministic seeded industrial layouts with explicit approach, work and maintenance routes.

**Dependencies and risks.** Require 0.4 checks and a native driving baseline. Repeating patterns can block exits or leave wheel sweeps inside foundations.

**Acceptance and verification.** Regenerate a fixed seed set twice with byte-identical results. Reject impossible constraints with affected coordinates. In a disposable world enter a control room, access storage, operate lighting and drive the parked vehicle out and back. Defer unconstrained text generation, autonomous driving and flying craft.

## 0.6 · Native automation and exchange feasibility

**Goal and deliverables.** Automate isolated staging, native screenshots, log checks, same-build reload and cleanup. Produce a blueprint feasibility report covering supported APIs, identifiers, lost state and rights.

**Dependencies and risks.** Require stable world ownership markers, approved interfaces and a compatibility matrix. Wrong session selection can harm saves. Blueprint formats can change or omit mod-specific state.

**Acceptance and verification.** Exercise cancellation, occupied game, stale markers and failed launch without touching foreign worlds. Match capture IDs to build and source hashes. If permitted, round-trip a disposable fixture and compare pivots, paints and progress. Otherwise document the blocker. Defer a public blueprint writer until loss and licensing risks are resolved.

## 1.0 · Stable authoring contract

**Goal and deliverables.** Freeze documented Python, CLI, diagnostics, catalogue and runtime interfaces. Publish a support matrix, deprecation policy and upgrade guide.

**Dependencies and risks.** Require independent consumer trials and at least two recorded engine compatibility passes. Engine churn may force a narrower support commitment.

**Acceptance and verification.** Run archived authoring fixtures against each supported toolkit version, compare promised outputs, verify actionable errors for unsupported catalogues and repeat the native smoke suite on supported builds. Independently audit package contents and licences. Defer multiplayer guarantees and unsupported editor internals.
