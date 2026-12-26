# Distribution decision record

## GridForge permissions

The [GridForge Community License v1.0](../LICENSE) covers the original project materials. You may use GridForge for free, including at work, modify it privately and [contribute changes](../CONTRIBUTING.md). The license preserves [GitHub’s public repository and fork permissions](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#5-license-grant-to-other-users).

Link to the [official repository](https://github.com/xSentry/se2-gridforge) instead of uploading a copy. Outside the license exceptions, mirrors, unofficial releases, package uploads, bundles, rebranding, resale and paid hosted services require prior written permission from the project owner.

You may distribute your own designs and finished mods. Section 4 covers generated methods, layout files and the exported runtime when integrated into a creation, including in source form. You can ship the mod without a separate GridForge license file. A reusable copy of the tooling or runtime falls outside this exception.

## Project release boundaries

The repository owner authorized publishing the full main history on GitHub, including the existing showcase images. Keep local game data, catalogues, session logs and new SDK renders private. GridForge can grant rights only to its own material. The following notes track separate questions about third-party rights and release channels.

## Official guidance

The [SE2 EULA](https://2.spaceengineersgame.com/eula/) reviewed here is marked updated 30 November 2026. Its Modding paragraph limits redistribution of game material to qualifying in-game mods for lawful users. It requires identification as a modification and attribution to Keen. Commercial mod use requires express written permission. Section 9 addresses authorized creation tools, UGC licensing to Keen and sharing through designated platforms. Its warranty language raises questions about imposing attribution obligations on Keen.

Section 9A provides separate permissions for qualifying experimental plugins. GridForge produces simulation source and needs no installed plugin. Do not assume that section authorizes a general offline extractor, compiler reflection or public hosting of mod scripts. Compare the [Steam agreement](https://store.steampowered.com/eula/1133870_eula_1) for the applicable installation.

Keen’s [modding guides](https://2.spaceengineersgame.com/modding-guides/) cover official tools, examples and mount points. The [Mod HUB announcement](https://2.spaceengineersgame.com/space-engineers-2-alpha-vertical-slice-1-5-modding/) describes Workshop publishing. This establishes a mod workflow. It leaves the distribution classification of a standalone code generator unresolved.

## Separate the deliverables

| Material | Third-party checks and release limits |
| --- | --- |
| Original Python, tests and docs | Confirm authorship and third-party rights. Ask whether an independent utility and its examples may be hosted on GitHub and PyPI |
| C# template, probes and compiler harness | Obtain confirmation for source distribution, use of the installed parser via reflection and creation tools outside the SDK. Split or omit components if required |
| Generated scripts | Section 4 covers GridForge’s embedded code. Check game identifiers, UGC classification, required notices and approved distribution channels before sharing |
| Raw definitions, GUIDs, mount directions and dimensions | Keep local. Individual identifiers may be functional facts, but bulk metadata rights and contractual restrictions remain unresolved. Ask about minimal embedded GUID references separately from full catalogue redistribution |
| Game and SDK assemblies, assets and textures | Never ship with GridForge. Use a local installation. Use synthetic fixtures for CI. Keep logs, screenshots and worlds local pending review |
| Offline SDK renderer | Reads licensed source models and texture maps in place. Keep all rendered images private. No SDK files, derived mesh bundles or previews in distributions. Review optional dependency terms and SDK usage rights before any release |
