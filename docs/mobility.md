# Screen a flight or drive offline

Start with the loaded mission. Choose the mass including cargo, gravity, speed at the approach and the distance remaining to brake. Record where each number came from. A plausible mass range needs a second run at its upper end. The tool does not weigh a grid. The ratings come from exact local block definitions, matched against the catalogue's server prefab. A matching Mod SDK is required. This command uses only the Python standard library.

For a full mission use [operating profiles](operations.md). The single-case command accepts `--density`, `--margin`, `--charge`, `--hydrogen`, `--seconds`, `--stock items.json`, `--clearance` and repeatable `--sector`. It budgets at least the straight return time. It assumes vacuum, full charge, empty tanks, no fuel stock and no renewables unless supplied by the relevant check.

## Reproduce two checks

From the checkout, set `GRIDFORGE_CATALOG` and `GRIDFORGE_SDK` as in [render setup](render.md). Choose fresh output paths. In a managed project, the wrapper supplies both paths for the CLI. See [running the examples](design.md#run-the-studies) for Python.

```powershell
python examples/dart.py local/dart.json
gridforge mobility local/dart.json flight --mass 36000 --gravity 0 --speed 10 --stop 25 --exhaust 8
python examples/marmot.py local/trucks
gridforge mobility local/trucks/Marmot.json drive --mass 30000 --gravity 9.81 --speed 10 --stop 30 --radius 1.25 --friction 0.6 --auxiliary 500
```

These are author-supplied scenarios. Dart is a vacuum rescue cutter with a 35 t dry allowance and 1 t payload. Marmot is a 30 t loaded tanker on a level surface. Both start facing −Z with +Y up. Use `--root` for one dynamic root in a fleet. Other roots remain obstacles. Read the full report on stdout or the error object on stderr when a check fails.

| What to inspect | How to interpret it |
| --- | --- |
| `equipment` | Root-local device indices, headings and recognised SDK ratings. Check for missing devices, particularly inherited or modded components. Recheck indices after edits. |
| `logistics` | Selected root only. [Check cargo paths, production links and gas feeds](engineering.md#trace-supplies-before-adding-the-shell). Disabled devices provide no service. |
| `power` | Battery discharge and available reactor output against all recognised motors at once, explicit consumption, active gas and production converters and `--auxiliary` for extra loads in the same rate units. Check both rate and remaining energy. Hydrogen has a separate rate and reserve budget. No actual inventory or power switching is simulated. |
| `flight` | Six independent force totals and net accelerations in m/s². Local forward is assumed to be force direction. Each nozzle needs its full box cross-section clear for `--exhaust` cells behind it. This depth is a design allowance. Gravity acts down. Upward force must beat weight. A forward-moving ship uses **Backward** for stopping. A positive gyro torque is required. |
| `drive` | At least two aligned pairs of upright, outward-facing wheel modules on a common centreline. Checks axle spacing against the assumed tyre diameter and speed against the SDK controller limit. Ideal acceleration and braking are capped by the smaller of total torque divided by radius and mass, and friction times gravity. All wheels are assumed driven and equally capable of braking. |
| `straight_trip` | Accelerate from rest to test speed, brake to rest, reverse and stop at the starting point. Each phase uses constant acceleration. The occupied bounding box sweeps toward −Z and back against other roots, rounding travel up to whole cells. Add a wider authored sweep for tyres and end clearance. The energy check budgets peak demand over the whole manoeuvre. There is no cruise leg. |

Use SI units except where stated. Each stopping estimate uses speed squared divided by twice the available acceleration. It omits command delay, slope, drag, load transfer, rotational inertia and slip dynamics. The drive result is an optimistic bound. An empty road sweep cannot establish ground contact. Add real obstacles and floor checks to the scenario, and inspect both steering locks under compression. Check a pilot view and keep exhaust away from berths. Repeat power, sweep and mobility checks after changing armor or payload.

## Break the design deliberately

- Repeat Dart's command with `--disable 1`. The battery stays in place and stops contributing. Expect a battery deficit. Increase gravity to 9.81 in a separate run and check that insufficient lift fails. Disabling a single sideways jet should fail its axis.
- Repeat Marmot's command with `--friction 0.1`. At 10 m/s the ideal stop grows past 50 m. Reduce approach speed or require a longer lane. Repeat with a disabled wheel index from the report to check the missing pair.
- An issue in a declared route, clearance, sweep, power or damage check also fails the command. Those scenarios run as authored, independently of `--disable`, which changes mobility and the selected network. The mount check allows possible contacts. Review [engineering assumptions](engineering.md).

Unsupported propulsion, absent ratings or an unknown operating envelope are reasons to withhold a readiness claim. Before using a design in a mission, an authorized native trial still needs a pilot, measured mass, loaded acceleration and braking, rotation or steering, power loss and recovery, clearance and a safe return. A clean offline report alone cannot certify flight or driving.
