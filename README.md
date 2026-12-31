![GridForge for Space Engineers 2](docs/media/gridforge.svg)

# GridForge — AI blueprint generator for Space Engineers 2

Describe a ship, rover, station or base to your AI coding agent, or give it a reference image. GridForge uses real Space Engineers 2 (SE2) blocks to turn your design into a native blueprint you can paste in game.

[Edit an existing blueprint](#create-or-edit-an-se2-blueprint), [explore it in the 3D viewer](#explore-a-design-in-3d) or check conveyor connections and moving parts before you build. Mod authors can also generate C# code to spawn designs in SE2 mods.

**Free to use** · [Website and guides](https://xsentry.github.io/se2-gridforge/) · [Install GridForge](#install-once) · [Try the photo example](#build-from-a-reference-photo) · [Browse the gallery](#built-with-gridforge)

<table>
  <tr>
    <th width="50%">Reference photo</th>
    <th width="50%">GridForge render</th>
  </tr>
  <tr>
    <td><img src="docs/media/sandcat-reference.png" alt="Tan armored 4×4 with a shielded roof gun"></td>
    <td><img src="docs/media/sandcat-blueprint.png" alt="Sandcat blueprint with a split windshield, raised fenders and a rotating roof turret"></td>
  </tr>
</table>

## Install once

Open your SE2 mod folder and paste this into Codex.

```text
Install GridForge (https://github.com/xSentry/se2-gridforge) and use it in my project.
```

For standalone work, say “Install GridForge (https://github.com/xSentry/se2-gridforge) for standalone use.” Follow the [installer instructions for agents](docs/integration.md#agent-setup). Project setup adds one instruction to `AGENTS.md` so future grid designs use the skill automatically. All tools, plans and previews stay outside the mod. Open a new agent session if skill discovery needs a refresh.

## Make something

For designs of any size, the skill [searches the SE2 Workshop and the web](docs/design.md#first-build-inspection) for comparable builds and real-world examples. When another game tackles the same task, it also looks at how players use that space. For a freight depot, a real loading dock might inform the layout and a game walkthrough might suggest how to guide drivers to the right bay. The skill surveys the full active block catalogue before choosing blocks. Offline requests skip online research.

The [design guide](docs/design.md) connects [form and reference study](docs/form.md), [construction and detail](docs/construction.md) and [spatial design](docs/space.md) to decisions in the editor. Use the [command recipes](docs/workflows.md) for individual operations. For [space stations](docs/stations.md), plan around visiting ships and check how the station handles busy berths, exterior repairs, emergencies and expansion.

**Standalone**

```text
Use $gridforge to create a moon base for six miners. Show me the approach
from the rover, the walk to the airlock and the route to repair the power
system. Save the editable plan and textured views.
```

**In a mod**

```text
Add a stranded freight depot with a disabled rover outside. The player
should find the breaker, restore power, collect cargo and drive out.
Show me the approach and interior before delivering the finished
structures into the mod. Preserve the existing encounter and save logic.
```

GridForge can deliver C# builders for your simulation scripts. The mod controls spawning and persistence. Players need only the mod.

Start with the [player’s complete task](docs/design.md#prove-the-complete-task). Derive the necessary functions from the intended use and compare ways to deliver them. Choose equipment and moving parts based on the actual constraints of the design.

## Build moving mechanisms

Ask for the task and the states the machine must handle. GridForge can connect subgrids with hinges, pistons and rotors. The [moving assembly guide](docs/blueprints.md#design-a-moving-assembly) includes a four-grid transfer arm and a folding ramp.

```text
Design a service crane that parks inside the vehicle outline, reaches
over the side and lowers a tool to the ground. Show the controls, the
closest clearance during deployment and how it returns with a load.
```

## Explore a design in 3D

Ask your agent to **open the design in GridForge**. Drag to orbit, right-drag to pan and scroll to zoom. Double-click a surface to centre it. Switch between textured Studio, Clay and Silhouette with **1**, **2** and **3**. Press **R** after an edit to reload at the same angle.

With the [renderer set up](docs/render.md#set-up-once), open a whole folder in one window. GridForge searches subfolders and opens **☰ Models** on the right with thumbnails. Drop more folders onto the window or press **R** to pick up new designs.

```powershell
gridforge view local/designs --detach
```

The [3D viewer](docs/render.md#explore-in-3d) also opens individual plans, imported blueprint JSON and trusted native blueprint folders. It uses the installed Mod SDK and writes no gallery or image files. For a clickable chat link on this PC, use `--link` in place of `--detach`.

## Workshop blocks

[Choose installed mods](docs/mods.md) with `gridforge mods list`, `gridforge mods search` and `gridforge mods build`. Use qualified keys such as `airlocks:Standard` in a schema 2 plan. GridForge can validate placements, render packaged meshes, read and write native blueprints and export C# with a dependency manifest. Vanilla plans keep schema 1. The [native paste check](docs/native.md#blueprint-paste) verifies single-grid blueprint placement with the selected block definitions.

## Create or edit an SE2 blueprint

Ask your agent to save a new design as a Space Engineers 2 blueprint or give it the name of a blueprint in your local library. For a refit, say what to change and what to keep.

```text
Use $gridforge to refit my Prospector mining ship. Add two cargo
containers and connect them to the drills. Keep the cockpit view clear
and leave my toolbar as it is. Show me the ship before and after from
the same angle. Save the new blueprint as Prospector Mk 2.
```

GridForge saves edits as a separate copy. When you’re happy with the preview, ask your agent to add the new blueprint to your local SE2 library so you can paste it in game.

See the [blueprint guide](docs/blueprints.md) for more examples, including [setting up toolbar controls](docs/blueprints.md#toolbar-slots) and [checking the clearance of moving parts](docs/blueprints.md#simulate-mechanical-motion).

## Build from a reference photo

Attach a photo to your prompt. Tell GridForge which details to keep and what the vehicle should do in game.

```text
Use $gridforge to build the armored 4×4 in this photo with vanilla SE2
blocks. Keep the wide stance, split windshield, tan armor and raised
fenders. Give it a driver’s seat, a passenger seat and cargo space.
Fit a rotating turret I can aim and fire from the driver’s seat. Keep
the mount low, connect the turret to cargo and make sure it clears the
antennas. Save a playable blueprint and render it from the photo’s angle.
```

## Built with GridForge

GridForge rendered these 16 designs offline with the Space Engineers 2 Mod SDK. Each model is shown at its own scale.

| Bases and stations | Ground and air vehicles |
| :---: | :---: |
| ![Eight bases and stations including a freight depot, orbital platform and glazed workshops](docs/media/structures-selection.png) | ![Four spacecraft above four ground vehicles, including a rescue cutter, yard tug and hydrogen tender](docs/media/vehicles-selection.png) |

## Setup notes

After installation, ask **“Update $gridforge”** to check for changes without opening SE2 or editing a project. New design requests already check for updates automatically.

Use Windows with Git, Python 3.10+, PowerShell 7.3+ and a licensed Steam copy of SE2. Install the matching Mod SDK for textured renders and equipment checks. A first extraction needs the .NET 9 SDK, Steam running and SE2 closed. Let the agent handle the [setup](docs/integration.md#agent-setup).

Each skill request checks GitHub for updates and checks the local game for changes. A missing or outdated catalogue can start SE2 **once** in a disposable world on supported retail builds. An occupied session or unsupported build stops extraction. See [native verification](docs/native.md) for limits and [offline use](docs/integration.md#agent-setup) to avoid launching SE2.

## Refine a design

Once you have a first design, ask for a specific change and keep the camera in the same place so you can judge the result.

```text
From the driver's seat I can't see the gate. Move the cargo rack
behind the cab. Show me the same driver's-eye render before and after.
Check that the rear connector is still reachable and connected.
```

### What else can I ask it to check?

- “Estimate the stopping distance with a full load. Repeat on slippery ground.”
- “Trace the conveyor ports from the rear connector to storage and show me any breaks.”
- “How long can the base run on its batteries without wind or sunlight?”
- “Check the sloped windows against their frames and show me a side view.”

Confirm walking, docking, power and handling in SE2 before relying on a new design.

## License

GridForge is free to use under the [GridForge Community License v1.0](LICENSE). You can inspect the source, make private changes, use it at work and [submit pull requests](CONTRIBUTING.md).

You can share your creations, including mods with generated C# and the embedded runtime. [Game, SDK and third-party permissions](docs/distribution.md) still apply.

Please link to the [official repository](https://github.com/xSentry/se2-gridforge). Redistributing, rebranding, selling or offering GridForge as a paid service requires written permission, subject to the license’s GitHub and contribution provisions.

## Explore further

[Ship and station designs](docs/design.md) · [Interactive previews](docs/preview.md) · [Crew shift replay](docs/npc.md) · [Conveyors and docking](docs/engineering.md) · [Flight and driving](docs/mobility.md) · [Fuel and production](docs/operations.md)

**For developers** · [Developer quickstart](docs/quickstart.md) · [Plan format](docs/contract.md) · [Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Verification record](docs/evidence.md) · [Distribution status](docs/distribution.md)
