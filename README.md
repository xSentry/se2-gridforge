# GridForge for Space Engineers 2

Describe a ship, rover or station to your AI coding agent. GridForge lets it build with real SE2 blocks, show you the design from any angle and generate code to spawn it in a mod.

**[Give this to your agent](#give-this-to-your-agent)** · [Add an encounter](#add-an-encounter-to-my-mod) · [Design your own build](#design-a-standalone-ship-rover-or-base) · [Setup](#setup-notes)

## Built with GridForge

These are offline renders made with the Space Engineers 2 Mod SDK. **Mule, Deepwell and Stillwater** come from work in progress on *Sentry’s Hostile Frontiers*. Lighting and materials may look different in game.

### Ships

| [Dart](examples/dart.py) · Rescue cutter | [Sounder](docs/evidence.md#connected-designs-with-the-41197-catalogue) · Survey ship | [Lark](docs/evidence.md#contour-studies-with-the-41197-catalogue) · Skimmer |
| :---: | :---: | :---: |
| ![White cutter with red-tipped fins](docs/media/dart.png) | ![Survey vessel with twin cylindrical pods](docs/media/sounder.png) | ![Purple and white skimmer with swept engine rails](docs/media/lark.png) |

### Ground vehicles

| Mule · Four-wheel rover | [Brindle](examples/brindle.py) · Yard tug | [Marmot](examples/marmot.py) · Hydrogen tender |
| :---: | :---: | :---: |
| ![Yellow rover with a wide wheel stance](docs/media/mule.png) | ![Orange tug with a tall glazed cab](docs/media/brindle.png) | ![Six-wheel tender carrying a tank behind the cab](docs/media/marmot.png) |

### Bases and stations

| Deepwell · Industrial site | [Meridian](examples/beacon.py) · Exchange station | Stillwater · Solar outpost |
| :---: | :---: | :---: |
| ![Orange truss gantry above an open work area](docs/media/deepwell.png) | ![Two-level exchange with a sheltered approach](docs/media/meridian.png) | ![Purple and white outpost with rooftop solar panels](docs/media/stillwater.png) |

## Give this to your agent

Pick a prompt, replace the build description with your own idea and paste the whole message into a coding agent that can work with files on your PC. Your agent can handle setup.

### Add an encounter to my mod

Open your **existing mod folder**. Tell the agent what the player should see, do and take away.

```text
Use GridForge to add a salvage encounter to my Space Engineers 2 mod.

Build a stranded freight depot with a disabled rover outside. From the
landing area, the player should see a lit service entrance, reach the
breaker, restore power, collect cargo and drive the rover out. Leave
room to repair the rover without blocking the entrance.

Read this mod's instructions and find how it handles encounters, spawning
and saves. Reuse its GridForge setup. If missing, clone
https://github.com/xSentry/se2-gridforge beside this mod and follow its
README setup notes and docs/integration.md. Read the GridForge skill.

Use my game build's block catalogue. Show me textured Mod SDK renders
from the approach, inside the depot and behind the wheel. Check the
walking route, power assumptions and exit clearance. Fix any problems.

Save the editable plans. Integrate the generated C# using this mod's
existing encounter and save logic. Guard against duplicate spawns on
reload. Run the offline tests and tell me what still needs an in-game
trial. Ask before launching SE2. Leave player saves untouched.
```

### Design a standalone ship, rover or base

Open an **empty project folder** if you want to make a build for your own game.

**Can I paste it straight into SE2?** GridForge saves an editable design as JSON. It [can't write a native SE2 blueprint file](docs/blueprints.md). Your agent can prepare a small test mod that spawns the build. Saving a blueprint from the spawned grid is a separate in-game step to verify on your version.

```text
Use GridForge to design a compact rescue ship for Space Engineers 2.
I want to fly it into an 8 m wide hangar, pick up a stranded engineer
and get back out. Leave half a metre on each side. Include a passenger
seat, accessible batteries and a clear route from the hatch to both seats.

Work in this folder as a standalone project. Reuse GridForge if available
or clone https://github.com/xSentry/se2-gridforge alongside it. Follow
the README setup notes and read skills/gridforge/SKILL.md in GridForge.
Use my SE2 block catalogue and matching Mod SDK.

Show me two textured designs from the front, rear and boarding height.
Measure the widest point and explain the trade-offs. Let me pick one
before detailing it. Check access, power and loaded flight assumptions.

Save the editable plan and renders. Prepare a small local test mod that
spawns the finished ship once in a disposable world. Explain how to try
it in SE2 and what remains unverified. Ask before launching the game.
Do not touch my existing worlds or publish anything.
```

## Setup notes

You can leave these steps to your agent. For both prompts, use **Windows, Python 3.10+ and a local copy of SE2**. Keep the GridForge checkout beside the project. The [setup guide](docs/integration.md#agent-setup) explains how to connect them.

1. **Find your blocks.** Reuse a private `catalog.json` from your game build. It lists block names, sizes and attachment directions. If you need one, the [first-time setup](docs/native.md#run-a-native-batch-from-a-clean-checkout) was tested with Steam retail 4.1.1.97, PowerShell 7.3+ and the .NET 9 SDK. Start Steam and leave SE2 closed. The batch launches SE2 three times to collect block data, test a powered doorway and reload its disposable world.
2. **Enable textured renders.** Install the matching Space Engineers 2 Mod SDK and follow the [renderer setup](docs/render.md#set-up-once). Use the Python environment with the render dependencies when running `tools/setup_agent.py` with `--live`, `--catalog` and `--sdk`. The SDK also supplies conveyor data for checking connected equipment.
3. **Check the connection.** From the project folder run `.\.gridforge\gridforge.cmd query SlidingDoor`. A matching block means the project can read the catalogue. Start a fresh agent session if needed to discover `.agents/skills/gridforge/SKILL.md`.

## Refine a design

Once you have a first design, ask for a specific change and keep the camera in the same place so you can judge the result.

```text
From the driver's seat I can't see the gate. Move the cargo rack
behind the cab. Show me the same driver's-eye render before and after.
Check that the rear connector is still reachable and connected.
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
