# Blueprint exchange feasibility

**Offline result.** The installed libraries can read, edit and rewrite existing native blueprint payloads in a standalone .NET process. GridForge still ships no blueprint importer or writer. Creating a new blueprint from a plan and pasting it in SE2 remain unverified.

## Offline experiment

The private probe used retail 4.1.1.97 with .NET 9 and Playtest 4.2.0.1565 with .NET 10. Copies came from the Steam Workshop installation, retail UGC cache and Playtest blueprint library. Deduplicating by the contents of both binary files gave 22 distinct pairs from 52 copies. These include two versions of one Workshop item. The 21 retail-compatible pairs passed on retail. The remaining pair referenced a cockpit member retail could not read and passed on Playtest. Select the matching build before reading.

1. Load the matching VRage and Game2 assemblies in an isolated process. Push them through `MetadataManager.Instance.PushContext` and initialize the thread's `BumpAllocator`.
2. Give each stream a named `SerializationContext`, a fresh `EntityProxySerializationContext` and a definition resolver. The probe used GUID placeholders. Abstract projectile references required looking up the concrete definition type in installed data. Placeholders lack simulation behavior. The native `CountBlocks` helper asserted on a placeholder grid.
3. Use `BinaryArchiveReader.ReadMainChunk<EntityBundle>()` for `grid.json.vrb` and `ReadMainChunk<EOBUpdateContext>()` for `snapshot.vrb`. The latter contains component schema and migration information. Inspect each builder's hierarchy children for block and child transform data. Preserve the distinction between roots and builders.
4. Join each block's composite GUID to `$Value._entity.Definition` in the catalogue entry's server definition. Check the file's `$Value.Guid` against the catalogue prefab first. All 361 local entries yielded distinct composite IDs. Directly comparing composite IDs with prefab IDs misses the mapping.
5. Write each main chunk to a new stream with `BinaryArchiveWriter.AddMainChunk` and Brotli compression. Dispose the writer before reading the bytes. Compare a second serialization after rereading with the first output. Original archives may use different versions or compression.

Across 105,241 direct block children (95 to 41,396 per sample), the probe compared root count, ordered builder and block composite IDs, local positions, quaternions, packed paint and build progress. All 22 pairs stabilized byte-for-byte on the second write. Changing the first block's paint survived rereading in each case. Restoring it reproduced the initial reserialized grid bytes. A separate process reopened the edited 95-block grid and its snapshot from disk. A distinct 6,930-block legacy `grid.json` also passed the selected field comparisons after reading with `JsonStreamSerializer<EntityBundle>` and writing binary.

**Limits.** Comparisons start after native deserialization, which may migrate or discard source data. They cannot prove lossless import, correct mechanical relationships or equipment state. Five composite IDs across 27 placements in three designs were absent from the retail catalogue. One cached grid contained 837 blocks against 838 declared. Its Steam installation counterpart had 838. Report such differences and preserve the source. Never combine files from different copies.

## In-game API

The installed Game2.Simulation assembly and XML expose `Keen.Game2.Simulation.GameSystems.Blueprints.BlueprintHelpers`. Inspection showed that `SerializeGrid` takes a live grid and a block through replication-aware wrappers. Its result is a network operation carrying a detached EntityBundle. The local documentation describes connected entities in the bundle. This is a server operation. It does not specify a portable disk format.

A minimal local script calling `CountBlocks(EntityBundle)` and `ValidateBundle(EntityBundle, bool, bool)` passed the retail compiler. `ValidateOverlappingBlocks` takes an entity object builder. None of these observations proves a working write, a stable format, permission to distribute native data, or safe loading of an arbitrary external bundle.

## Preservation requirements

| Category | GridForge schema 1 | Unresolved native boundary |
| --- | --- | --- |
| Placement | Exact block key, lower corner, proper orientation, paint preset, construction fraction | Resolve server GUID against the matching catalogue, recover pivot from native transforms, reject nonintegral offsets |
| Roots | Ordered static or dynamic plans sharing a coordinate frame | Mechanical constraints, subgrids, moving transforms and ownership |
| Equipment | Declared loads, access points and checks | Actual charge, terminal settings, inventories, hotbars and scripts |
| Identity | Local authoring names | World entity identifiers, ownership, factions and player data must stay local |

The next experiment should use an owned disposable fixture with a rotated asymmetric block. Verify the transform-to-pivot conversion, create a matching snapshot and fresh container metadata, then test library discovery and paste on the same build through an authorized channel. Compare root and block counts, signed pivots, poses, colours and progress. Include unknown-prefab, damaged and disconnected cases. Reject unsupported state with a loss report. Do not silently flatten subgrids or write into a player's blueprint library. Keep [distribution review](distribution.md) separate from technical feasibility.
