---
name: gridforge
description: Author and validate Space Engineers 2 grids in Python or JSON, generate procedural industrial projects, inspect offline previews and export simulation C# with GridForge. Use for agent correction loops, catalogue changes, mount checks and engineering scenarios.
---

## Start with the player's route

Identify approach direction, gate, work position, maintenance side and exit. Reserve a turning area and wheel sweep. Separate moving roots from foundations. Describe what should fail after losing the battery, closing a door or removing a support. Work in a new local project file and preserve the original.

## Inspect the installed tool

Run `gridforge --help`, `gridforge poses` and `gridforge schema`. If commands are missing, verify the active environment and reinstall the current checkout. Set `GRIDFORGE_CATALOG` or pass `--catalog <file>` before the command. Use `gridforge query <substring> --face Up` to find exact keys, including trailing spaces. Compare versions with `gridforge diff old.json new.json`. Without a local catalogue use only synthetic tests. Never manufacture GUIDs or infer dimensions from names.

## Choose a starting point

- For a seeded control room, storage, landing pad and parked vehicle, use `gridforge generate Plant local/plant.json --seed 23`. Options include bays, depth, pad, axles (0, 2 or 3), paint and declared ratings. Inspect the result before editing. See `docs/components.md` in the checkout.
- For custom structures use `from gridforge import Plan`. N faces −Z with +Y up. One metre spans four cells. `p.deck(x,-1,z,width,depth)` counts 10-cell tiles. Place equipment at Y = 0. `p.put(kind,x,y,z,"Steel","N")` takes the minimum occupied corner and computes the native pivot.
- Schema 1 projects have a name, ordered roots and optional checks. Each root has a unique name, optional dynamic flag and ordered blocks. Use `gridforge.project.document(name, plans, checks)` and `parse(data, catalog)` for JSON round trips. Power, access, sweeps, damage and openings require explicit assumptions. See `docs/engineering.md`.

## Run a bounded correction loop

1. Run `gridforge analyze local/plant.json --isolated` when roots require gaps. Read JSON on stderr on failure. Use the zero-based root-local index for edits. `at` is a cell. An engineering report lists scenario-specific issues. Never interpret an empty list of declared tests as verified usability.
2. Run `gridforge preview local/plant.json --output local/views --cut 8` even on overlaps. Open preview.html or inspect the SVGs and preview.json. `gridforge locate local/views/preview.json 0 0 0` maps a diagnostic cell to source placements and projected pixels. `--highlight` uses a global part index.
3. For an overlap, compare the affected rows. `gridforge repair local/plant.json local/proposal.json --limit 4 --mounts` tries upward shifts on a copy. Accept an edit only when it preserves the route, support, appearance and function. If the same issue recurs, change the layout. Never drop blocks or assertions to force success.
4. For an isolated block, bridge a real opposing mount or split an independent root. Test both sides of each claim, such as a powered door and a disabled producer. Remap every dependent check when adding or removing placement rows.
5. Export with `gridforge export local/plant.json --namespace Example.Construction --mounts --output local/scripts`. Compile both files with the host's queued simulation call. In an existing consumer preserve its lifecycle and generated method names. For Hostile Frontiers use its own Tools/GridForge authoring scripts and inspect_site.py.

## Report evidence

Finish the full feature and pass all applicable offline tests before launching SE2. Keep the 12-second limit per offline test including setup and cleanup. Batch native-only checks for the finished revision into one planned session outside that limit. Start again only for a necessary dependency such as a same-version reload or after fixing a failure and passing offline checks again. Never auto-retry or interrupt an occupied session. No desktop control. Report generated paths, catalogue identity, assumptions, failures, compiler results and outstanding native gates separately. Never claim a proxy box proves a working mount, path, vehicle, power supply or save round trip.
