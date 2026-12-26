# Working on GridForge

Read [README](README.md), [architecture](ARCHITECTURE.md) and [evidence](docs/evidence.md). Treat the [roadmap](ROADMAP.md) as planned work. Keep main as the only local branch and use focused Conventional Commits 1.0.0. Never publish or migrate a consumer without authorization.

## Choosing the right layer

- For a layout request, use the [GridForge skill](skills/gridforge/SKILL.md). Start with a player approach, a task and an exit. Preserve maintenance space, access and readable controls. Record untested assumptions.
- For new geometry, work in `src/gridforge/plan.py`. Preserve minimum corners, cell units and existing pose meanings. Test a rotated asymmetric block with independent expected coordinates. Include a counterexample and verify rejected placements leave no cells or progress.
- For catalogue changes, keep the native probe and parser aligned. Cover incomplete and duplicate records, exact names and changed bounds. Use synthetic data for committed tests. Never infer dimensions from names.
- For exports, keep the runtime under `src/gridforge/runtime` and probes under `tools/probes`. Use the same namespace in both generated files. Keep output deterministic, free of paths and timestamps. Do not hard-code encounter logic, owners, local installations or credentials.
- Keep generated scripts out of source control. Inspect the diff, wheel and tracked file list for proprietary data and unrelated changes. Follow [distribution guidance](docs/distribution.md).

## Verification

Install the checkout with `python -m pip install -e .` in a development environment or reinstall the wheel after changes. Run `python -m unittest discover -s tests -v`. Test the console command outside the source tree when packaging changes. For runtime, catalogue or exporter work, run [native compilation](docs/native.md) if the local installation is available.

Each test must finish within 12 seconds including setup and cleanup. Use only bounded offline cases and recorded evidence. Current cold startup exceeds the budget. Do not start SE2 or use desktop automation. Use only programmatic workflows. Never launch into an occupied game session, edit vanilla data, overwrite player saves, stop foreign processes or delete by wildcard. Assign one operator per live run. Record exact owned IDs and verify cleanup, including interrupted runs. Keep raw logs private. Check player-height views before reading telemetry. Prove walkability by movement and power by switching supply. Distinguish authored, offline-tested, compiled, spawned, visually inspected and independently reviewed results. Update the evidence and limitations when they change.
