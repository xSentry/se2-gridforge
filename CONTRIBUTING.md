# Contributing during development

Work locally on main. Read [AGENTS.md](AGENTS.md) and [distribution boundaries](docs/distribution.md) before adding data or dependencies. Keep a change focused on one user-visible outcome and include a failure case.

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
python -m pip wheel --no-deps . -w dist
```

For a packaging change install the exact wheel in a new environment with `python -m pip install --no-index <wheel-path>` and run the tests from outside the checkout with `python -I -m unittest discover -s <absolute-tests-directory>`. Inspect the wheel with `python -m zipfile -l <wheel-path>`. Expect the Python package, Forge.cs and distribution metadata only.

For native changes follow [the retail workflow](docs/native.md). Include the engine build, commands, observed behaviour, negative case and untested paths in the change record. Use synthetic fixtures and short sanitized observations. Avoid raw logs, local catalogues, screenshots, game code, binaries and project-specific content.

Use Conventional Commits such as `fix(geometry): preserve pivots under inverted axes`. No external submissions or publication without owner approval. Contributions must be licensable under the applicable [component licence](docs/distribution.md).
