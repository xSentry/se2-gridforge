# Distribution decision record

**Keep this snapshot private.** This is an engineering risk assessment, not legal advice. No licence is selected. Review the applicable agreement again at release and obtain written clarification where scope is uncertain.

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

## Licence recommendation

Consider **MIT** for independently owned tooling after clearance. Its short notice is easy to preserve across forks and packaged source. Apache-2.0 offers an express patent grant with additional notice obligations. A separate permissive grant such as 0BSD for original template fragments could simplify generated scripts if approved. Resolve compatibility with Keen’s UGC terms before copying any licensed runtime into a distributed mod. No open-source licence can grant rights to Keen materials on the author's behalf.

Before publishing, record the owner's decision, permission evidence, provenance, scope of each licence, generated-code notices and allowed channels. Audit Git history, source archive and wheel independently. Check for bundled data and identifying paths. Remove the private package classifier only after clearance. Keep publishing a toolkit and submitting a mod as separate decisions.
