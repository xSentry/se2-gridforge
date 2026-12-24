---
name: gridforge
description: Author and validate Space Engineers 2 block layouts, diagnose GridForge placement errors and export C# GridBuilder scripts. Use for Python plans or JSON layouts, catalogue queries and native verification.
---

## Plan from the player's route

Identify approach direction, entrance, operating position, maintenance side and exit. Reserve the walking volume and any vehicle turn or wheel sweep before adding equipment. Decide which loads share a root and which parts must move independently. List uncertain requirements as live checks.

## Resolve blocks locally

Use an installed `se2-gridforge` checkout. Run `gridforge --catalog <path> query <substring>` or set `GRIDFORGE_CATALOG`. Preserve exact keys, including spaces. If missing, follow the repository's `docs/native.md`. Never invent GUIDs or substitute synthetic definitions for game output.

## Build and correct

1. Use `from gridforge import Plan`. Create one `Plan("Name")` per connected root, adding `dynamic=True` for vehicles. Coordinates specify minimum occupied cells, four per metre. N faces −Z with +Y up. `p.deck(x, -1, z, width, depth)` takes 10-cell tiles. Place equipment at Y = 0 with `p.put(kind, x, y, z, "Steel", "N")`. Let the library compute pivots.
2. For JSON, supply `name` and ordered `blocks` objects with `kind`, `x`, `y` and `z`. Optional fields are `paint`, `pose` and `progress`. Run `gridforge validate plan.json`. Read stderr JSON at `error` or catch `PlanError.detail` in Python.
3. On `overlap`, inspect `at`, `existing` and the zero-based JSON `index`. Try `suggested_lower` only if placing above the obstruction preserves the intended route and mount. On `isolated`, bridge an actual face or split an independent root. Rebuild from the edited input and rerun. If a correction repeats, revise the geometry instead of suppressing checks.
4. Call `p.validate()` and `p.export("generated", namespace="Example.Construction")` or `gridforge export plan.json --namespace Example.Construction`. For several roots sharing coordinates use `gridforge.export("Group", plans, "generated")`. Verify the runtime and layout are present. Keep the catalogue and generated scripts local.
5. Compile against the target installation. Confirm a queued server call to `Forge.Spawn_Name` exists in the consumer. Use an owned disposable world only for authorized live checks. Report coordinate assumptions, output paths, test results and remaining native checks. Bounding-box connectivity alone cannot prove mounts, clearance, power or playability.
