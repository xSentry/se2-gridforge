# GridForge for Space Engineers 2

![GridForge cutaway illustration of a two-grid industrial site with a parked vehicle and landing pad](docs/media/gridforge.svg)

Describe what you want to build in plain English. Your AI coding agent can use GridForge to draw alternatives, check whether the parts fit and give you a **3D preview you can open in your browser**. Ask for changes until the design works for you.

**[Give this to your agent](#give-this-to-your-agent)** · [See the demo](#two-ships-one-cargo-bay) · [Use real SE2 blocks](#use-real-se2-blocks) · [Developer quickstart](docs/quickstart.md)

## Give this to your agent

Open a folder where you want to work in a coding agent that can run local commands. Paste the whole message below. You can try this with **Python 3.10 or newer** and no game installation, mod project or programming experience.

```text
Set up GridForge and show me the offline ship demo.

Use the existing se2-gridforge checkout if available. Otherwise clone
https://github.com/xSentry/se2-gridforge into its own folder here.
Read AGENTS.md and README.md. Check for Python 3.10 or newer. If it's
missing, help me install it for my system before continuing.

From the checkout, use a project virtual environment, install with
python -m pip install -e . and run python examples/demo.py using that
environment. Keep the results local. Don't launch SE2 or change my mod.

Show me comparison.png and give me clickable links to both preview.html
files. Which ship would fit through an 8 metre wide hangar door?
Explain how you checked the width. Then let me choose one to revise.
```

## Two ships, one cargo bay

![Actual GridForge output showing a compact hull above a wide twin-boom hull, each from the front, side, top and two opposite angles](docs/media/hulls.png)

The [demo](examples/demo.py) keeps the cockpit and cargo bay the same. In row **01**, the pods hug the hull. In row **02**, they sit farther out on wings. Each column uses the same scale for both ships. The compact ship spans **6.5 m** and the wide one **11 m**, so only the first fits across an 8 m opening.

Open either **preview.html**. Drag to rotate, scroll to zoom and click a block to see its size. Lower the **Y** slider to slice through the hull. The demo uses fictional blocks to show shape and clearance. It doesn't simulate flight.

Try a follow-up in the same chat.

```text
I like the wide ship. Make a third version that leaves half a metre
of clearance on each side of the 8 metre door. Keep the cargo bay and
the tall fins. Show all three at the same scale and keep the originals.
```

<details>
<summary>Run the demo yourself in Windows PowerShell</summary>

From the repository folder, run the following commands. The script prints the paths to both interactive previews and the comparison image in a fresh folder under `local/`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe examples/demo.py
```

</details>

## Use real SE2 blocks

GridForge needs a private **block catalogue** for your game version. This file tells it the exact names, sizes and attachment directions of the blocks you have. Reuse an existing `catalog.json` from the same build or have your agent help you create one.

**Open your mod folder** in the agent and paste this next. Keep the GridForge checkout beside the mod folder.

```text
Set up GridForge for this Space Engineers 2 mod on Windows. Read the
mod's instructions and GridForge's docs/integration.md and docs/native.md.
Check for an existing setup and a private catalog.json matching my build.
If it's missing, check the prerequisites and explain what the native
batch will do. Ask before starting the game. Never use my player saves.

Once the catalogue is ready, use tools/setup_agent.py from the GridForge
checkout with --live and --catalog, targeting this mod folder. Include
--sdk if the matching Mod SDK is installed. Keep local files out of Git.
Verify the setup with .\.gridforge\gridforge.cmd query SlidingDoor and
tell me which checks and previews are available.
```

- **First catalogue** · The [documented Windows setup](docs/native.md#run-a-native-batch-from-a-clean-checkout) uses Steam retail 4.1.1.97, PowerShell 7.3+ and the .NET 9 SDK. Leave Steam running and SE2 closed. The batch starts the game three times to collect block data, test a powered doorway and reload its disposable world.
- **Mod SDK** · Basic shapes and cutaways work with the catalogue alone. Plans with conveyor devices need the matching SDK for validation and export. [Textured previews](docs/render.md) also need the optional rendering packages.
- **Getting into the game** · Save the editable GridForge plan as JSON. For a scripted mod, GridForge can [generate C# code](docs/integration.md) that your mod uses to spawn grids. It [cannot open or save native SE2 blueprints](docs/blueprints.md).

## Work with an agent

Start a fresh session in your configured mod folder. Give the agent a task a player should be able to complete.

```text
Read .agents/skills/gridforge/SKILL.md. Build a freight checkpoint.
The driver parks outside, walks to a service window, picks up a parcel
and returns to the truck. Keep the staff entrance and battery accessible.

Compare two layouts. Show the driver's approach and a cutaway with
the truck parked. Check the walking route and truck exit. Fix any
obstructions and show me what changed. Keep this offline and return
the editable plan, preview and a list of things to test in SE2.
```

### What else can I ask it to check?

| Ask your agent | What GridForge found in earlier projects |
| --- | --- |
| “Can my loaded tug stop before the gate on slippery ground?” | At 5 m/s, [Brindle](examples/brindle.py) needed an estimated **2.32 m** to stop. Reducing traction raised that to **12.74 m**. |
| “The tank still fits. Why did the supply line break?” | At [Iris](docs/evidence.md#connected-designs-with-the-41197-catalogue), rotating a cargo container left its footprint unchanged but moved the ports out of alignment. |
| “Will the base last a calm night?” | [Haven](docs/evidence.md#connected-designs-with-the-41197-catalogue) fell short on solar and wind alone. One full battery covered the modeled shift. |
| “What happens when the lights go out?” | In a [recorded SE2 trial](docs/evidence.md#native-threshold-on-windows-retail-41197), the doorway stayed shut during a blackout and opened after power returned. |

The first three results are offline estimates or geometry checks. Test actual walking, docking, power and handling in SE2 before relying on a new design.

## Explore further

[Ship and station designs](docs/design.md) · [Interactive previews](docs/preview.md) · [Crew shift replay](docs/npc.md) · [Conveyors and docking](docs/engineering.md) · [Flight and driving](docs/mobility.md) · [Fuel and production](docs/operations.md)

**For developers** · [CLI, Python and JSON examples](docs/quickstart.md) · [Plan format](docs/contract.md) · [Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Verification record](docs/evidence.md) · [Distribution status](docs/distribution.md) · [Roadmap](ROADMAP.md)
