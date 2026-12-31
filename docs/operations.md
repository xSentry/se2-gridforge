# Budget a complete mission

Use the matching catalogue and Mod SDK. Start with the maximum carried load, where the grid works, what must run together and how it gets home. Keep the assumptions beside the editable design. For a base, include the production shift and the longest interval without usable sun or wind. For a ship, include lift, thinning air, vacuum, recovery and a diversion reserve. A short full-power test alone says little about endurance.

A dynamic child such as a motorised tray cannot use `station` mode. Keep its dynamic flag and model travel with [joint motion](blueprints.md#simulate-mechanical-motion). Charge the supplying grid for the missing load through `auxiliary` without counting the same device twice. If a separate supply cannot be modelled by a supported profile, report that gap and show the separate estimate. Do not select a vehicle mode just to satisfy the profile check.

## Check your plan

For a native delivery, reimport with `--equipment` and reconcile the profile with the **saved** state. Check battery cell fill ratios, fuel, ammunition distribution, enabled devices and control targets. Run the full declared duty cycle at those starting conditions with the original reserve. If it fails, keep the failure and test the required recharge or resupply separately. State the minimum tested preparation before departure. A shorter mission or a fully stocked profile cannot validate the original as delivered.

First separate independently powered grids, dependent equipment and purely passive structures. A station profile with no supply can report `battery` even with a zero deficit. For a passive sign, bracket or test floor, record why no powered service is required and run the [complete task checks](design.md#prove-the-complete-task) without inventing a battery. For dependent equipment, include the load in the supplying grid's budget and verify transfer separately. A zero recognised load alone cannot establish that a device is passive.

From the checkout with `GRIDFORGE_CATALOG` and `GRIDFORGE_SDK` configured, use a fresh destination.

```powershell
gridforge operate local/plan.json
gridforge validate local/plan.json --mounts --require-operations
gridforge export local/plan.json --require-operations --output local/export
```

In copies of your plan, set the initial tank fraction to 0.1, remove the rockets or move the reactor above the junction. Compare the first failed phase or blocked direction. Repeat after any change to the shell.

## Declare a scenario

Put one or more objects like the following in the project's `checks.operations` array. Alternatively, save one object in a file and run `gridforge operate plan.json --profile shift.json` to append a temporary scenario. Each scenario starts afresh. Within it, the phases run in order with shared reserves.

```json
{
  "root": "Plant",
  "mode": "station",
  "charge": 0.8,
  "end_charge": 0.25,
  "auxiliary": 50,
  "phases": [
    {"name":"Production", "seconds":1800, "density":1, "solar":0.55, "wind":0.3},
    {"name":"Calm night", "seconds":3600, "density":1}
  ]
}
```

Embedded scenarios run during CLI validation, analysis, inspection and export. `operate` requires at least one scenario. Use `--require-operations` with `validate`, `analyze` or `export` when every root needs a profile. For mixed projects check `unassessed_roots` against the exact names of the documented exceptions. Ordinary geometry drafts can still omit scenarios. In a Python host, call `gridforge.engineering.analyze(plans, checks, sdk=...)` and require `ok` and no unexplained omissions before emission. Low-level exporters receive placements alone. Neither a profile nor an export fills inventories, applies charge settings or configures AI. The host must arrange those conditions.

| Input | Meaning |
| --- | --- |
| `root`, `mode`, `phases` | Exact root name, static `station` or dynamic `flight` or `drive`, and 1–64 timed phases. Each requires positive `seconds`. |
| `mass`, `speed`, `stop` | Required for motion. Loaded kg including fuel and cargo, approach m/s and allowed stopping metres. The author supplies the mass. Repeat at the upper bound. |
| `exhaust`, `margin` | Flight requires positive exhaust depth in 25 cm cells. Optional lift reserve as a fraction of weight, e.g. 0.2 for 20% above hover. |
| `radius`, `friction` | Drive requires tyre radius in metres and a positive traction coefficient. Use positive gravity in every drive phase. |
| `charge`, `hydrogen` | Initial battery and tank fractions from 0 to 1. Defaults are 1 and 0. `end_charge` and `end_hydrogen` set minimum final fractions, default 0. |
| `stock` | Whole item counts keyed by SDK display identifiers. Only applicable ice, fuel and ammunition are accepted. Missing means zero. Inspect the equipment list for exact keys. |
| `sectors`, `clearance`, `ammo_per_mount` | Required grid directions such as `["Forward","Up"]`, unobstructed distance in metres (default 25), minimum compatible ammunition items for each enabled mount (default 1). |
| `auxiliary`, `disable` | Additional continuous electrical rate in SDK units and root-local indices taken offline. Disabled blocks still occupy space. Check fuel, coverage and feeds again after a loss. |

Every flight phase requires explicit `gravity` and `density`, even in zero gravity and vacuum. Each phase can specify a descriptive `name`, downward `gravity` in m/s², air `density` and `end_density` in [0,1], signed vertical displacement `rise_m` for flight and usable fractions `solar` and `wind`. Defaults are zero, with end density equal to start density. Join successive flight densities exactly. Supply the largest relevant gravity for each leg, including descent. Rising to a given altitude does not set density or gravity. The 400 m example uses synthetic conditions to exercise a transition. It does not describe a particular planet.

## Interpret the evidence

- **Electricity.** Read `power.demand`, `reserve` and `stored_after` together. Supply counts available rates. A battery with adequate discharge can still run empty. Full motor and known converter loads overlap for the full phase. Check recognized consumers against the build and budget missing peak loads in `auxiliary`. Specify effective renewables after shading, orientation, clearances and weather. Wind requires air and a stationary root. Only renewable surplus charges batteries, capped at the SDK rate and capacity. Rates times seconds are assumed compatible with stored quantities.
- **Fuel.** Each reactor takes the installed recipe's fuel. Ordinary and enriched fuel are distinct. The estimate shares whole items of each type across matching reactors up to their mass limits, spreads output over the phase and carries unused fuel energy forward. No credit for automatic reactor restocking. Hydrogen motors draw gas. The estimate caps ice conversion by available `OreIce`, throughput and current demand. Remaining flow must fit both tank discharge and stored volume. There is no assumed free refill or surplus gas storage. Check [cargo and gas paths](engineering.md#trace-supplies-before-adding-the-shell) separately from actual inventory, throughput and transfer settings.
- **Flight.** The installed thrust class gives density endpoints. The model interpolates and clamps, so electric ion and atmospheric motors favor opposite ends of the envelope. Hydrogen performance follows its own curve. It samples both ends and every internal breakpoint before taking the weakest force in each direction. Check lift ratio, braking direction, deficits and minimum rest-to-rest vertical time. Full simultaneous demand is a conservative allowance. A phase with no vertical travel has no distance objective. Run [mobility](mobility.md) for a straight return and author clearance sweeps for the actual route. No orbital mechanics, drag, attitude control or terrain are simulated.
- **Weapons.** Give each mount a role and a resupply route. Fixed guns use local forward. Turrets use local up with SDK elevation limits and engagement range. Reports give the first intervening block along each tested cardinal centre line, including other grids. Reserve appropriate stock for the assignment. Counts above inventory slots need cargo reloads. Items are not necessarily individual shots. No firing duration, tracking, traverse, recoil, muzzle position, player safety or friendly-fire protection is established. Review moving envelopes, crew paths and docking lanes separately. A static render may omit moving subparts.

Keep the failed case alongside the corrected report. Measure actual loaded mass, transfer, power loss and recovery, steering or flight, weapon operation and safe return in an authorized native trial before claiming in-game readiness.
