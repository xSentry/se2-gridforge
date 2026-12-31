# Changelog

## Unreleased

- GridForge now searches the web for real-world design references and relevant examples from other games alongside both SE2 Workshop searches.

- `gridforge view` discovers plans and blueprints recursively in a folder. Drop another folder into the window or reload to find new models. The optional `--link` flag provides a local chat link to launch the viewer.

- The 3D viewer now has a collapsible **Models** sidebar on the right with previews and direct selection.

- Added [`gridforge view`](docs/render.md#explore-in-3d) for interactive Studio, Clay and Silhouette inspection of plans and blueprints. Use `--detach` to leave the window open after the first frame.

- Added [installed mod profiles](docs/mods.md), schema 2 plans, offline packaged-model rendering and dependency manifests for native blueprint and C# exports. Existing vanilla plans and catalogues continue to work.

- Adopted the [GridForge Community License v1.0](LICENSE) for free use, private changes and pull requests. The license permits shipping generated code and the embedded runtime inside finished creations.

- Project setup installs the GridForge tools, agent skill and documentation without copying design generators. Refresh an existing installation with the same catalogue, SDK and installation mode.
- Inspection checks sloped windows against neighbouring SDK meshes when the render dependencies are available. Use [`--glazing`](docs/render.md#check-sloped-glazing-against-the-frame) to require this check.
