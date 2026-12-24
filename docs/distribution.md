# Distribution decision record

**Keep this snapshot private.** This is an engineering risk assessment, not legal advice. The licences below apply to original work only. Review the applicable agreement again at release and obtain written clarification where scope is uncertain.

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

## Component licences

[Zlib](../LICENSE) covers original tooling, including the Python generator, compiler harness, tests, documentation and examples, except for the following components. Keep the notice in source distributions, clearly identify altered source and never misrepresent who wrote the original. Forks may change the name and sell copies. We ask forks to use distinctive branding and avoid suggesting official status. No trademark rights or endorsement are offered.

[Zero-Clause BSD](../LICENSE-0BSD) covers the original simulation source in src/gridforge/runtime and tools/probes, plus GridForge-authored C# scaffolding and fragments emitted by the generator. This avoids passing a notice or credit requirement to Keen under section 9. The Python implementation remains under Zlib. The wheel contains both components, hence its SPDX expression Zlib AND 0BSD. User layouts remain subject to their own rights. Neither licence grants rights to game data, third-party work or a user's design.

These are unmodified open-source licences. Both allow commercial reuse of the covered code. This does not authorize selling SE2 mods or bypassing restrictions in the applicable game agreement. The project is independent and has no claimed approval from Keen. Before publication verify contributor rights and the permitted channels for the utility, examples and generated mods separately. Retain the private package classifier until publication is authorized.
