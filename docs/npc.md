# Rehearse a shift on a layout

A gate operator must leave a panel during an alarm, cover the gate and return to finish the inspection. A porter checks the cargo lane before heading to the tailgate. Run [the example](../examples/shift.json) against the default two-axle Plant from seed 23 with a local catalogue.

```powershell
$env:GRIDFORGE_CATALOG = (Resolve-Path local/catalog.json).Path
gridforge generate Plant local/plant-shift.json --seed 23
gridforge npc local/plant-shift.json examples/shift.json --replay local/shift.html
```

Generate once into a new file. Repeat the second command after editing the scenario. The Python entry point is `gridforge.npc.simulate(plans, checks, scenario)` with plans and checks from `gridforge.project.parse` and a scenario dictionary.

## Read the trace

Open **local/shift.html** offline. Drag the time slider or jump to an event to see which worker is moving, working or inactive. Solid lines show past movement and dotted lines show planned movement. Obstacles are drawn at foot height. Route checks also consider headroom. The inspector uses a fresh filename and refuses to replace an earlier run.

With project setup, use `.gridforge/gridforge.cmd` and the installed `.gridforge/examples/shift.json`. Copy the example outside the managed directory before editing.

The operator starts work at tick 6. The alarm takes effect at tick 9, so three of eight work ticks have elapsed. The operator reaches the post at 15, leaves at 18 when the alarm clears and returns to the panel at 24. Five ticks of work remain. The operator leaves for the power bay at 29 and returns to the home post at 103. The porter becomes inactive at 29 and stays inactive through 150.

A successful command writes a JSON report to stdout. Each actor trace records changes of state or task and the position at that transition. Use `expect` to check intermediate positions. A failed simulation exits with status 1 and writes diagnostics under `error.issues` on stderr. A malformed scenario uses `error.code` and `error.message`.

## Author a scenario

- Set `ticks` from 1 to 10,000. Samples include both tick 0 and the final tick. Events take effect before sampling. Movement advances one horizontal cell between samples.
- Give each of 1–32 actors a unique string `id`, a `home` coordinate and 1–64 ordered `stops`. Each stop has an `at` coordinate, a nonempty `task` and an integer `wait` from 1 to the scenario length. Actors return home for one tick of `post` duty before repeating the loop.
- Positions specify the lower corner of the actor in shared 25 cm cells. The optional `size` defaults to `[3,8,3]` with each dimension between 1 and 40. The entire footprint needs floor support. Routes use static block boxes and declared door openings on a level deck. All normal legs, including the return, are checked even for a short rehearsal.
- Optional `events` entries require `actor`, `tick` and `event`. An `alarm` sends the actor to its optional `response` coordinate, defaulting to home. A `clear` resumes the interrupted stop with its remaining work. A `casualty` removes the actor from traffic permanently. Use at most one event per actor per tick.
- Optional `expect` entries require `actor`, `tick` and `state`. Add `task` or `at` to check either. States are `walking`, `work`, `responding`, `alert`, `inactive` and `blocked`. Blocked routes still fail the run.

For a counterexample, change the operator's tick 29 expectation to `work`. The report shows the actual walking sample. For a `traffic` issue, inspect the first overlapping positions or swapped cells for each pair and stagger a departure or revise the route. Actors plan independently and do not yield.

These ticks are abstract steps. The offline model checks declared schedules and clearance. It cannot verify native navigation, interactions, animations, witness behavior or game-time speed. A task label alone does not operate a block.
