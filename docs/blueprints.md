# Blueprint exchange feasibility

**Decision for retail 4.1.1.97.** Keep interchange at the GridForge project layer. No native blueprint writer or importer ships. The roadmap calls for a feasibility decision before committing to a format.

The installed Game2.Simulation assembly and XML expose `Keen.Game2.Simulation.GameSystems.Blueprints.BlueprintHelpers`. Inspection showed that `SerializeGrid` takes a live grid and a block through replication-aware wrappers. Its result is a network operation carrying a detached EntityBundle. The local documentation describes connected entities in the bundle. This is a server operation. It does not specify a portable disk format.

A minimal local script calling `CountBlocks(EntityBundle)` and `ValidateBundle(EntityBundle, bool, bool)` passed the retail compiler. `ValidateOverlappingBlocks` takes an entity object builder. None of these observations proves a working write, a stable format, permission to distribute native data, or safe loading of an arbitrary external bundle.

## Preservation requirements

| Category | GridForge schema 1 | Unresolved native boundary |
| --- | --- | --- |
| Placement | Exact block key, lower corner, proper orientation, paint preset, construction fraction | Resolve server GUID against the matching catalogue, recover pivot from native transforms, reject nonintegral offsets |
| Roots | Ordered static or dynamic plans sharing a coordinate frame | Mechanical constraints, subgrids, moving transforms and ownership |
| Equipment | Declared loads, access points and checks | Actual charge, terminal settings, inventories, hotbars and scripts |
| Identity | Local authoring names | World entity identifiers, ownership, factions and player data must stay local |

A future test needs explicit support for file exchange, a known engine build and permission to use the chosen channel. Start with an owned disposable fixture. Compare root and block counts, signed pivots, poses, colours and progress before and after the same-version round trip. Include unknown-prefab, damaged and disconnected cases. Reject unsupported state with a loss report. Do not silently flatten subgrids or write into a player's blueprint library. Keep [distribution review](distribution.md) separate from technical feasibility.
