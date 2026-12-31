# Screen a flight or drive offline

Start with the loaded mission. Choose the mass including cargo, gravity, speed at the approach and the distance remaining to brake. Record where each number came from. A plausible mass range needs a second run at its upper end. The tool does not weigh a grid. The ratings come from exact local block definitions, matched against the catalogue's server prefab. A matching Mod SDK is required. This command uses only the Python standard library.

For a full mission use [operating profiles](operations.md). The single-case command accepts `--density`, `--margin`, `--charge`, `--hydrogen`, `--seconds`, `--stock items.json`, `--clearance` and repeatable `--sector`. It budgets at least the straight return time. It assumes vacuum, full charge, empty tanks, no fuel stock and no renewables unless supplied by the relevant check.

## Check your ship or rover

From the checkout, set `GRIDFORGE_CATALOG` and `GRIDFORGE_SDK` as in [render setup](render.md). Choose fresh output paths. In a managed project, the wrapper supplies both paths for the CLI. Substitute your plan paths and operating assumptions.

```powershell
gridforge mobility local/ship.json flight --mass 36000 --gravity 0 --speed 10 --stop 25 --exhaust 8
gridforge mobility local/rover.json drive --mass 30000 --gravity 9.81 --speed 10 --stop 30 --radius 1.25 --friction 0.6 --auxiliary 500
```

These are author-supplied scenarios. The first case assumes a vacuum rescue cutter with a 35 t dry allowance and 1 t payload. The second assumes a 30 t loaded tanker on a level surface. Both start facing −Z with +Y up. Use `--root` for one dynamic root in a fleet. Other roots remain obstacles. Read the full report on stdout or the error object on stderr when a check fails.

| What to inspect | How to interpret it |
| --- | --- |
| `equipment` | Root-local device indices, headings and recognised SDK ratings. Check for missing devices, particularly inherited or modded components. Recheck indices after edits. |
| `logistics` | Selected root only. [Check cargo paths, production links and gas feeds](engineering.md#trace-supplies-before-adding-the-shell). Disabled devices provide no service. |
| `power` | Battery discharge and available reactor output against all recognised motors at once, explicit consumption, active gas and production converters and `--auxiliary` for extra loads in the same rate units. Check both rate and remaining energy. Hydrogen has a separate rate and reserve budget. No actual inventory or power switching is simulated. |
| `flight` | Six independent force totals and net accelerations in m/s². Local forward is assumed to be force direction. Each nozzle needs its full box cross-section clear for `--exhaust` cells behind it. This depth is a design allowance. Gravity acts down. Upward force must beat weight. A forward-moving ship uses **Backward** for stopping. A positive gyro torque is required. |
| `drive` | At least two aligned pairs of upright, outward-facing wheel modules on a common centreline. Checks axle spacing against the assumed tyre diameter and speed against the SDK controller limit. Ideal acceleration and braking are capped by the smaller of total torque divided by radius and mass, and friction times gravity. All wheels are assumed driven and equally capable of braking. |
| `straight_trip` | Accelerate from rest to test speed, brake to rest, reverse and stop at the starting point. Each phase uses constant acceleration. The occupied bounding box sweeps toward −Z and back against other roots, rounding travel up to whole cells. Add a wider authored sweep for tyres and end clearance. The energy check budgets peak demand over the whole manoeuvre. There is no cruise leg. |

Use SI units except where stated. Each stopping estimate uses speed squared divided by twice the available acceleration. It omits command delay, slope, drag, load transfer, rotational inertia and slip dynamics. The drive result is an optimistic bound. An empty road sweep cannot establish ground contact. Add real obstacles and floor checks to the scenario, and inspect both steering locks under compression. Keep exhaust away from berths. Repeat power, sweep and mobility checks after changing armor or payload.

## Check what the solver leaves out

The command estimates straight travel. The following calculations and views are separate design checks. Use SI units. Repeat at the limiting load distribution as well as maximum mass. A lighter return with a shifted centre of mass can be the worse case.

### Thrust and stopping room

Verify the dynamic root, control direction, gyro torque, simultaneous power and clear thrust in all six directions for the flight model. Read the force opposing each direction of travel at the weakest point in the [operating profile](operations.md). Gravity helps arrest a climb and works against arresting a descent. For a level craft descending vertically, use `a = F_up / mass - g`. If this is zero or negative there is no finite stop under these assumptions. Hover alone provides no braking reserve.

For example, 600 kN upward on a 50 t mass gives 12 m/s² before gravity and 2.19 m/s² net at 1 g (9.81 m/s²). At 10 m/s downward, `v² / (2a)` gives 22.83 m. One second at constant speed before thrust takes effect adds 10 m. A 30 m approach that passed the ideal estimate now falls short. If speed changes during the delay, use the actual distance and new speed at brake onset. Compare against usable clearance to the first obstruction, including the leading extent of the craft. Check lateral braking separately. The independent axis estimates do not prove combined manoeuvres.

Repeat after shaping the shell. Check exhaust, the occupied berth and space to withdraw a serviced part. Block the withdrawal path in a test copy and confirm the clearance check detects it. A clear nozzle inside the vehicle does not establish safety at touchdown.

### Axle loading under braking

For a rigid two-axle vehicle on level ground let `L` be wheelbase, `x` the centre of mass distance aft of the front contact and `h` its height above the road. Use positive braking magnitude `a` and local gravity `g > 0`. With no other applied moments, the fraction of total normal load on the rear is `(x - h * a / g) / L`. The front carries the remainder. Under braking the rear loses `h * a / (g * L)` of total load. At zero speed change the rear fraction should reduce to `x / L`. Reverse the reference axle when testing travel in the opposite direction.

For `L = 4 m`, `x = 1.6 m` and `h = 1.2 m`, braking at `0.6 g` reduces the rear share from 40% to 22%. Moving the load forward to `x = 0.6 m` gives −3%. That indicates contact would be lost before reaching the assumed deceleration. Rework the load position, support spacing, height or planned deceleration and recalculate stopping room. Do not quote the original ideal stop as achievable.

For tandem or multiple axles, state the assumed support centres of the front and rear groups. Repeat with the limiting contact positions, recomputing both `x` and `L` from the same world coordinates. This brackets possible pitch sensitivity under the stated assumptions. It cannot determine individual wheel loads, suspension response or usable grip. If the centre of mass is unknown, show a plausible range and the limiting position `x = h * a / g` instead of assuming a centered load.

### Travel clearance

Check powered mirrored wheel pairs, ground allowance and both directions of travel. Compare the clear distance available with braking room including delay. Sample intermediate steering angles under compression as well as both locks. For example, try 5° increments across a ±20° range with `--compression 1`. Inspect flagged contacts in the [mesh](render.md#inspect-a-change-of-state).

In profile, sight from the last tyre contact toward the lowest trailing projection. For a rigid level example with a point 0.25 m high and 2 m behind that contact, the line rises only `atan(0.25 / 2) ≈ 7.1°`. Compare that limit with the intended change of grade. Check the lowest point on each overhang, underbody breakover and suspension travel against the actual terrain. A clear flat-road sweep can miss a strike immediately past the wheels.

## Break the design deliberately

- Repeat the flight command with `--disable` and your battery index. Check the power margin. Increase gravity to 9.81 in a separate run and check that insufficient lift fails. Disabling a single sideways jet should fail its axis.
- Repeat the drive command with `--friction 0.1`. At 10 m/s the ideal stop grows past 50 m. Reduce approach speed or require a longer lane. Repeat with a disabled wheel index from the report to check the missing pair.
- An issue in a declared route, clearance, sweep, power or damage check also fails the command. Those scenarios run as authored, independently of `--disable`, which changes mobility and the selected network. The mount check allows possible contacts. Review [engineering assumptions](engineering.md).

Unsupported propulsion, absent ratings or an unknown operating envelope are reasons to withhold a readiness claim. Before using a design in a mission, an authorized native trial still needs a pilot, measured mass, loaded acceleration and braking, rotation or steering, power loss and recovery, clearance and a safe return. A clean offline report alone cannot certify flight or driving.
