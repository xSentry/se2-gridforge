# ![GridForge for Space Engineers 2](docs/media/gridforge.svg)

Describe a ship, rover or station to your AI coding agent. GridForge lets it build with real SE2 blocks, show you the design from any angle and generate code to spawn it in a mod.

## Install once

Open your SE2 mod folder and paste this into Codex.

```text
Install GridForge (https://github.com/xSentry/se2-gridforge) and use it in my project.
```

For standalone work, say “Install GridForge (https://github.com/xSentry/se2-gridforge) for standalone use.” Follow the [installer instructions for agents](docs/integration.md#agent-setup). Project setup adds one instruction to `AGENTS.md` so future grid designs use the skill automatically. All tools, plans and previews stay outside the mod. Open a new agent session if skill discovery needs a refresh.

## Make something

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

## Explore a design in 3D

Ask your agent to **open the design in GridForge**. Drag to orbit, right-drag to pan and scroll to zoom. Double-click a surface to centre it. Switch between textured Studio, Clay and Silhouette with **1**, **2** and **3**. Press **R** after an edit to reload at the same angle.

With the [renderer set up](docs/render.md#set-up-once), open a whole folder in one window. GridForge searches subfolders and opens **☰ Models** on the right with thumbnails. Drop more folders onto the window or press **R** to pick up new designs.

```powershell
gridforge view local/designs --detach
```

The [3D viewer](docs/render.md#explore-in-3d) also opens individual plans, imported blueprint JSON and trusted native blueprint folders. It uses the installed Mod SDK and writes no gallery or image files. For a clickable chat link on this PC, use `--link` in place of `--detach`.

## Workshop blocks

[Choose installed mods](docs/mods.md) with `gridforge mods list`, `gridforge mods search` and `gridforge mods build`. Use qualified keys such as `airlocks:Standard` in a schema 2 plan. GridForge can validate placements, render packaged meshes, read and write native blueprints and export C# with a dependency manifest. Vanilla plans keep schema 1. The [native paste check](docs/native.md#blueprint-paste) verifies single-grid blueprint placement with the selected block definitions.

## Native SE2 blueprints

[Create a ship from a plan](docs/blueprints.md#create-a-ship-from-scratch) without a template or spawn script. GridForge reads local game and Mod SDK definitions. An optional [configuration file](docs/blueprints.md#configure-devices-cargo-and-joints) sets device options, toolbar actions, cargo and articulated subgrids. New blueprints and generated spawn scripts automatically create [K-menu groups](docs/blueprints.md#terminal-groups) such as Thrusters, Gatlings and Hydrogen Tanks.

To [refit an existing binary blueprint](docs/blueprints.md#edit-an-existing-blueprint), import it with an equipment report. Use the report and block order to write a JSON patch that adds, removes, moves or rotates blocks and edits groups, toolbar slots, device settings and inventories.

```powershell
gridforge blueprint import $folder --game $game --equipment --output local/original
gridforge blueprint edit local/original/blueprint.json --patch local/refit.json --game $game --sdk $sdk --output local/refit
gridforge blueprint import local/refit --game $game --equipment --output local/review
gridforge render local/review/blueprint.json --sdk $sdk --output local/views
```

If an older GridForge blueprint lacks `BaseMetadata.Title` or entity `DebugName` fields, use an empty patch (`{}`) in the refit workflow above. Check `repaired_debug_names` in the result. The original stays untouched.

You can also [transfer blocks between grids and rewire joints](docs/blueprints.md#transfer-blocks-and-rewire-joints). Creation and editing support [closed mechanical loops, multiple supports per grid and rotor offsets](docs/blueprints.md#joint-starting-positions). GridForge checks that every support agrees on the starting pose and checks clearance before writing the blueprint.

Use [blueprint motion](docs/blueprints.md#simulate-mechanical-motion) on an import to sweep rotors, hinges and pistons together. Review synchronized motion, SDK collision pieces, drive power and support deflection in the local report. Use `loads: "auto"` in a scenario for estimated mass and inertia, or supply measurements. The replay shows box previews. Live SE2 stability remains unverified.

Edits go to a new folder. Keep the original import and its private `native/` files together. After a native grid change, GridForge verifies the archive offline and renders a new 200 × 200 thumbnail with the render extra. Use `--no-thumbnail` to retain the original icon. GridForge does not install the result. In-game loading remains unverified.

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
