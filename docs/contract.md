# Authoring contracts 1 and 2

Use [schema 2](mods.md) for an explicit mod profile, with the same coordinate, rotation and root rules. The examples below use vanilla schema 1.

The Python library, console command and `python -m gridforge` share one implementation. Use `gridforge schema` to generate a Draft 2020-12 JSON Schema for editors and structured agent responses. Schema validation checks shape. The parser also rejects duplicate keys, invalid identifiers and invalid game data.

The optional [checks.operations array](operations.md) ties timed scenarios to roots. CLI validation and export enforce embedded profiles. Add `--require-operations` to reject uncovered roots. Inspect `unassessed_roots` even on a passing analysis.

## JSON and Python

For a [jointed native blueprint](blueprints.md#design-a-moving-assembly), each root uses local coordinates. The separate configuration places the grids relative to one another during native creation. The shared frame described below applies to ordinary plan checks without that configuration.

```json
{
  "schema": 1,
  "name": "Pair",
  "roots": [
    {"name":"Base","blocks":[{"kind":"ArmorCubeLight50","x":0,"y":0,"z":0}]},
    {"name":"Cart","dynamic":true,"blocks":[{"kind":"ArmorCubeLight50","x":10,"y":0,"z":0}]}
  ],
  "checks": {"clearance":[{"name":"Service","lower":[2,0,0],"size":[3,8,3]}]}
}
```

Every root shares one coordinate frame. Single-root inputs may put `blocks` and `dynamic` directly beside `name`. Missing schema means 1. Defaults are static, Coal, N and complete. Use distinct C# identifiers for the project and roots where separate builds share a namespace. A project may have a root of the same name.

```python
from gridforge import export, validate_roots
from gridforge.engineering import analyze
from gridforge.project import document, parse, read

name, plans, checks = parse(read("pair.json"))
validate_roots(plans, isolated=True)
report = analyze(plans, checks)
if report["ok"]:
    export(name, plans, "local/pair")
round_trip = document(name, plans, checks)
```

`parse` places blocks and returns checks for the caller to evaluate. `Plan.validate` checks connectivity. `validate_roots` adds cross-root collision checks. `export` always checks geometry and [recognised conveyor networks](engineering.md#trace-supplies-before-adding-the-shell). For logistics equipment supply the matching Mod SDK via `sdk=`, `--sdk` or `GRIDFORGE_SDK`. In Python use `gridforge.logistics.logistics(plans, sdk=folder)` to read individual socket paths separately. In Python explicitly run engineering and mount checks before export. The CLI runs declared engineering checks on validate, generate, analyze, repair and export. Use analyze or add `--mounts` to require a connected opposing-face graph. `--isolated` rejects inter-root face contact. A host with delayed spawning can combine `gridforge.export.method(plan)` and `runtime_source(namespace)` from the export module.

## Diagnostics

Success prints a JSON value to stdout. Input and model failures return 1 with `{"error":{"code":"…","message":"…"}}` on stderr. Command syntax errors return 2 with argparse usage. Consumers should accept extra fields. Never parse translated prose for a decision.

| Code | Recovery |
| --- | --- |
| block, pose, paint, coordinates, progress, range | Query the exact catalogue key and supported poses, use integer cell positions and valid progress |
| overlap | Inspect `root`, `index`, `existing_index` and `at`. `suggested_lower` stacks the rejected block on the first obstruction. Another obstruction may remain |
| root_overlap, adjacent | Compare both roots and their indices. Move the entire affected assembly if its internal clearance matters |
| isolated, empty | Supply a face-connected path or separate independent roots |
| mounts | Check `mounts[root].unreachable` and contact triples. Rotate the component or add a support |
| engineering | Read `engineering.issues` for specific route, damage or supply failures |
| constraint, input | Fix generator parameters, schema, catalogue or destination |

`repair` copies the input and tries up to eight upward moves by default. `--limit` accepts 1–32. It writes a new file only after validation. It does not repair cross-root collisions, power or gameplay intent. `preview` allows overlaps for inspection. Use `gridforge locate local/views/preview.json 0 0 0` to map a cell to original root rows, global placement indices and projected pixels.

## Compatibility and upgrade policy

| Layer | Current support | Upgrade check |
| --- | --- | --- |
| Python | 3.10+ with 3.10.6 exercised on Windows | Install the wheel in a new environment and run the test suite |
| Project | Schema 2 with declared mods, schema 1 and the original single-root shorthand | Preserve placement order and root-local check indices. Reject unknown schema versions |
| Catalogue | Legacy name map, schema 1 snapshot and private schema 2 profile | Use `gridforge diff old.json new.json` before switching. Recheck changed GUIDs, bounding minima, dimensions and mount cells |
| Export | LF partial C# and shared Forge runtime on SE2 4.1.1.97 | Regenerate in an empty folder. Compile consumer calls against the exact runtime |
| Builder | Host-supplied full-block builders compiled on 4.1.1.97 and 4.2.0.1565 Playtest | Use a separate output directory. Confirm the host provides placement and lifecycle |
| Native | [Threshold spawned, cycled power and reloaded](evidence.md#native-threshold-on-windows-retail-41197) on Windows retail 4.1.1.97 | Repeat on other builds. New layouts and host gameplay need their own checks |

Before 1.0, record breaking changes in the changelog with migration steps. Once stable, retain documented APIs through a major series, announce deprecations at least one minor release before removal and change the schema number for incompatible inputs. A package version change alone never upgrades an old save. Keep the catalogue, generator revision, seed and authored project together for repeatability.
