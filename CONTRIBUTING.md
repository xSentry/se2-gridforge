# Contributing to GridForge

Pull requests are welcome. Fork the [official repository](https://github.com/xSentry/se2-gridforge) on GitHub, make your changes on your fork and open a pull request against upstream main. Keep releases and package uploads with the project owner.

## Contribution terms

Read section 5 of the [GridForge Community License v1.0](LICENSE) before submitting. You keep your copyright. By submitting work for inclusion, you confirm you have the right to license it under these terms and grant Markus Block a perpetual, irrevocable, worldwide, non-exclusive, royalty-free right to modify, distribute, sublicense and relicense it as part of GridForge and its derivatives, including under different terms.

## Development and verification

Work locally on main. Read [AGENTS.md](AGENTS.md) and [distribution boundaries](docs/distribution.md) before adding data or dependencies. Keep a change focused on one user-visible outcome and include a failure case.

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
python -m pip wheel --no-deps . -w dist
```

For a packaging change install the exact wheel in a new environment with `python -m pip install --no-index <wheel-path>` and run the tests from outside the checkout with `python -I -m unittest discover -s <absolute-tests-directory>`. Inspect the wheel with `python -m zipfile -l <wheel-path>`. Expect the Python package, Forge.cs, bridge source and project, and distribution metadata including `.dist-info/licenses/LICENSE`.

For native changes follow [the retail workflow](docs/native.md). Include the engine build, commands, observed behaviour, negative case and untested paths in the change record. Use synthetic fixtures and short sanitized observations. Avoid raw logs, local catalogues, screenshots, game code, binaries and project-specific content.

Use Conventional Commits such as `fix(geometry): preserve pivots under inverted axes`.
