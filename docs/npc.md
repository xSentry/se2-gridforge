# Rehearse a shift on a layout

Create a scenario for your own layout using the [scenario fields](#author-a-scenario). Save it as `local/shift.json` and use a fresh replay path for each run.

```powershell
gridforge npc local/plan.json local/shift.json --replay local/shift.html
```

The Python entry point is `gridforge.npc.simulate(plans, checks, scenario)` with plans and checks from `gridforge.project.parse` and a scenario dictionary.

## Read the trace

Open **local/shift.html** offline. Drag the time slider or jump to an event to see which worker is moving, working or inactive. Solid lines show past movement and dotted lines show planned movement. Obstacles are drawn at foot height. Route checks also consider headroom. The inspector uses a fresh filename and refuses to replace an earlier run.

A successful command writes a JSON report to stdout. Each actor trace records changes of state or task and the position at that transition. Use `expect` to check intermediate positions. A failed simulation exits with status 1 and writes diagnostics under `error.issues` on stderr. A malformed scenario uses `error.code` and `error.message`.

## Author a scenario

- Set `ticks` from 1 to 10,000. Samples include both tick 0 and the final tick. Events take effect before sampling. Movement advances one horizontal cell between samples.
- Give each of 1–32 actors a unique string `id`, a `home` coordinate and 1–64 ordered `stops`. Each stop has an `at` coordinate, a nonempty `task` and an integer `wait` from 1 to the scenario length. Actors return home for one tick of `post` duty before repeating the loop.
- Positions specify the lower corner of the actor in shared 25 cm cells. The optional `size` defaults to `[3,8,3]` with each dimension between 1 and 40. The entire footprint needs floor support. Routes use static block boxes and declared door openings on a level deck. All normal legs, including the return, are checked even for a short rehearsal.
- Optional `events` entries require `actor`, `tick` and `event`. An `alarm` sends the actor to its optional `response` coordinate, defaulting to home. A `clear` resumes the interrupted stop with its remaining work. A `casualty` removes the actor from traffic permanently. Use at most one event per actor per tick.
- Optional `expect` entries require `actor`, `tick` and `state`. Add `task` or `at` to check either. States are `walking`, `work`, `responding`, `alert`, `inactive` and `blocked`. Blocked routes still fail the run.

To test a failed expectation, require `work` at a tick when an actor is walking. For a `traffic` issue, inspect the first overlapping positions or swapped cells for each pair and stagger a departure or revise the route. Actors plan independently and do not yield.

These ticks are abstract steps. The offline model checks declared schedules and clearance. It cannot verify native navigation, interactions, animations, witness behavior or game-time speed. A task label alone does not operate a block.
