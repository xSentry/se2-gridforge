# Distribution decision record

The repository owner authorized publishing the full main history on GitHub, including the existing showcase images. No licence is selected. The assessment below records open distribution questions. Keep local game data, catalogues, session logs and new SDK renders private.

## Official guidance

The [SE2 EULA](https://2.spaceengineersgame.com/eula/) reviewed here is marked updated 30 November 2026. Its Modding paragraph limits redistribution of game material to qualifying in-game mods for lawful users. It requires identification as a modification and attribution to Keen. Commercial mod use requires express written permission. Section 9 addresses authorized creation tools, UGC licensing to Keen and sharing through designated platforms. Its warranty language raises questions about imposing attribution obligations on Keen.

Section 9A provides separate permissions for qualifying experimental plugins. GridForge produces simulation source and needs no installed plugin. Do not assume that section authorizes a general offline extractor, compiler reflection or public hosting of mod scripts. Compare the [Steam agreement](https://store.steampowered.com/eula/1133870_eula_1) for the applicable installation.

Keen’s [modding guides](https://2.spaceengineersgame.com/modding-guides/) cover official tools, examples and mount points. The [Mod HUB announcement](https://2.spaceengineersgame.com/space-engineers-2-alpha-vertical-slice-1-5-modding/) describes Workshop publishing. This establishes a mod workflow. It leaves the distribution classification of a standalone code generator unresolved.

## Separate the deliverables

| Material | Proposed policy before release |
| --- | --- |
| Original Python, tests and docs | Confirm authorship and third-party rights. Ask whether an independent utility and its examples may be hosted on GitHub and PyPI |
| C# template, probes and compiler harness | Obtain confirmation for source distribution, use of the installed parser via reflection and creation tools outside the SDK. Split or omit components if required |
| Generated scripts | Treat user layouts, copied runtime code and referenced game identifiers separately. Determine whether scripts count as UGC, required notices and approved distribution channels before sharing |
| Raw definitions, GUIDs, mount directions and dimensions | Keep local. Individual identifiers may be functional facts, but bulk metadata rights and contractual restrictions remain unresolved. Ask about minimal embedded GUID references separately from full catalogue redistribution |
| Game and SDK assemblies, assets and textures | Never ship with GridForge. Use a local installation. Use synthetic fixtures for CI. Keep logs, screenshots and worlds local pending review |
| Offline SDK renderer | Reads licensed source models and texture maps in place. Keep all rendered images private. No SDK files, derived mesh bundles or previews in distributions. Review optional dependency terms and SDK usage rights before any release |
