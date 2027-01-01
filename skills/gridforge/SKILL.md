---
name: gridforge
description: Use GridForge for Space Engineers 2 (SE2) ships, rovers, bases, stations, buildings and blueprints with vanilla or subscribed Workshop blocks. Design crew spaces, conveyors, production and power, plan NPC schedules, patrols and encounters, place blocks, compare shapes, inspect offline SDK renders and cutaways, revise plans and export simulation C#. Design and test moving subgrids with hinges, pistons and rotors.
---

## Mandatory full reading

Before any GridForge work, every agent must read this skill, the active project instructions, `README.md`, `ARCHITECTURE.md` and **every Markdown guide under `docs/` in full**. This includes concepts, small builds, refits and reviews. Use the toolkit root in this checkout, `.gridforge/` in a managed project or `$source` in a standalone session.

The current guides are `blueprints.md`, `components.md`, `construction.md`, `contract.md`, `design.md`, `distribution.md`, `engineering.md`, `evidence.md`, `form.md`, `integration.md`, `landing-gear.md`, `mobility.md`, `mods.md`, `native.md`, `npc.md`, `operations.md`, `preview.md`, `quickstart.md`, `render.md`, `space.md`, `stations.md`, `workflows.md`. Include any additions. If a guide is missing, locate the matching toolkit copy or stop and report exactly what is missing. Do not start design work with incomplete coverage.

Read one file at a time in bounded ranges. Track the last continuous line received and the file's line count. Recover any omitted middle or tail in smaller ranges before starting work. Headings, excerpts, summaries, file counts and commands whose output was truncated do not count as complete reading. Keep a compact coverage record in working notes. Reading all guidance does not mean performing every example, running unrelated operations or expanding the request.

Preserve original files and host behavior. Work in a fresh private revision. For viewing alone use “Show a design to the user” in `docs/workflows.md`. Skip design research for technical inspection or a mechanical edit with no design choices.

## Design for the player

Start with the approach, task and exit. What should the player notice, understand and be able to do? Infer capabilities from actual use and workload. Keep the brief fixed while exploring different ways to serve it. For concepts, use available evidence without setup or generated files and label proposed checks.

Develop form and function together. Balance visual weight and relative scale in blockout. Integrate supports and moving parts. Let construction and use vary the surface detail. Inspect the weakest face in clay. Keep narrow edits within scope.

For design work at any scale follow “First build inspection” in `docs/design.md` before selecting blocks. Search the SE2 Workshop by total subscribers and all-time ratings. Also search the web for real-world examples and, when the task has a useful parallel, how other games implement it. Respect source restrictions and skip all online research when offline. Survey the full active catalogue with unfiltered `gridforge query`. Link influences and disclose missing evidence. Adapt a visible relationship from a reference and compare it with your geometry from a similar angle.

On open briefs compare three arrangements that change a major spatial relationship. Let use and identity drive the structure and palette. In working notes pair a design idea with the edit it led to and a view or test that could show it failed. Use the actual result to revise. A reading list or block count cannot demonstrate application.

Follow “Vehicle design” in `docs/design.md`. Check every vehicle from six sides, complete and body-only. Reject boxy, circular or ball-like bodies unless requested or necessary. Flying vehicles require **structural body length / full deployed span ≥ 1.25**. Shape armour around the protected volume and carry its edges through corners. Match armour coverage to role, exposure and loaded mobility. Consider a hinged landing hatch where it improves access.

**Decide whether each ship lands from its mission.** Ships that never touch down may omit gear. Document how they operate and recover without it. Size alone never qualifies. Any intended touchdown requires gear. Follow `docs/landing-gear.md` during planning and both build reviews. For required or fitted gear, appropriately sized stock gear may mount directly to an integrated hull hardpoint. Any dedicated extension makes it custom. Magnetic plates always require custom gear. **Reject a plain block tower carrying either device**, even if it locks. For custom gear require a structural mount, primary support, lateral stabilization, lower transition and proportionate contact. Compare two distinct custom concepts before building custom gear. Prototype each distinct custom assembly before repeating it. Inspect the underlying support with contact devices and decoration hidden.

For new layouts infer crew, nights aboard, visitors, environment, payload and resupply interval. Keep a furnished deck sketch or service position with the editable source. Apply the role-specific checks in “Develop the chosen shape” and “Finish the details” in `docs/design.md`. A battle lander must handle representative uneven ground unless the user specifies prepared pads only.

For staffed bases and outposts follow “Staffed bases and outposts” and “Follow one shipment and one power cycle” in `docs/design.md`. Automatically size and fit living and office space, stores, maintenance, complete conveyor chains and site-appropriate generation for repeat operation. Verify replenishment before approval.

**For space stations** apply the base rules, “Space habitation and recovery” in `docs/design.md` and `docs/stations.md`. Plan the role, busiest traffic, support craft and next expansion before choosing a shape. Review the seven station scenarios at blockout and final. Rings are allowed. Fixed stations have no vehicle proportion, landing gear or flight requirements.

**Treat large ships as mobile bases and vehicles.** Follow “Large ships” in `docs/design.md` before fixing the hull. Apply all staffed base and vehicle rules together. Review a deck section, voyage loads, replenishment and independent escape routes during planning. At blockout and final review check loss of a compartment, primary exit and largest power source, including refuge or evacuation for everyone aboard. Keep the vehicle scoring and round limit.

**Never expose batteries or other critical internals on combat vehicles.** Protect them behind armour and demonstrate safe recovery after losing the largest power source or bank. For walk-in access accept individual rises up to **50 cm inclusive** as an offline assumption. Verify footing, clearance and actual movement separately.

**Never leave a vehicle compartment permanently open unless its intended function or the brief requires it.** Give interior spaces a working closure for travel.

**Never add fixed stairs to a small vehicle entrance just to reach the ground.** Assess what must change between states. When a real conflict remains, read “Compare fixed and moving prototypes” in full. Prototype an integrated linked alternative if motion is requested or can resolve that conflict. A simple solution that works can stay simple.

Follow “Prove the complete task” through the real boundaries and recovery. Critique the weakest render before explaining the design. When a critical step fails, change the design and repeat the original test. If the test itself is inconclusive, seek independent evidence. A smaller proxy cannot clear a failure. Only hand off an unresolved core task as a prototype with the blocker and attempts identified.

## Require two independent reviews

**Plan before building.** Follow “Iterate the plan before building” in `docs/workflows.md`. After research, send the same design idea to two independent subagents (the **Art Director** and the **Engineering and Gameplay Director**) with `fork_turns="none"`. Revise it against both critiques and return it to both until they agree on the same plan. Only then place blocks or build prototypes. For concepts alone, stop with the reviewed plan. Planning and all plan reviews are unscored and never consume build review rounds.

At blockout launch a fresh pair in the same roles with `fork_turns="none"`. Every agent reads all guidance. Each build reviewer applies only their own checklist in “Independent design review” in `docs/workflows.md`. Keep first impressions blind. For final review replace Art once with a fresh reviewer and retain Engineering. Reviewers never delegate. If nesting fails, ask the parent to arrange reviews.

Require both approvals on the same revision before detailing and before delivery. Each director tests the strongest objection to approval. Revise and retest. Vehicles and space stations require **10/10 on every applicable subscore**. For either, stop reviews after **eight paired rounds total** from the first scored blockout through final review. Replanning never resets the count. Incomplete or below-target work stays provisional.

## Use the tools

In a standalone session use the launcher's command and private workspace. In a managed mod work from its root with `.\.gridforge\gridforge.cmd` and preserve existing scripts and host integration. Otherwise use the project's installed `gridforge` with `GRIDFORGE_CATALOG` or `--catalog <file>`. Use an authorized matching catalogue. If unavailable, identify the gap and limit tests to synthetic data. Never invent GUIDs or infer dimensions from names.

Use `docs/workflows.md` for geometry, review commands, native blueprints, validation, export and NPC recipes. Apply the guidance that fits the request.

- For native creation, refits and joint motion use `docs/blueprints.md`. For subscribed blocks or a modded save use `docs/mods.md` before planning and keep the selected profile through reimport.
- For routes, handoffs, logistics and docking use `docs/engineering.md`. Check each independently powered root with `docs/operations.md` and assess loaded travel with `docs/mobility.md`, including the independent braking and clearance checks. Budget dependent equipment on its supply. Verify specified settings. Ignore default gun and thruster power states unless requested.
- For inspection and presentation use `docs/preview.md` and `docs/render.md`. For simulation schedules use `docs/npc.md`.

## Hand off

Show the design, explain the most consequential trade-off and link the editable source and evidence. Report the first unverified transition, original result before any changed target and remaining assumptions. Keep offline checks, compilation, native behavior and independent review distinct.

Keep design iteration offline. Finish the feature and pass applicable offline tests before launching SE2. Keep the 12-second per-test limit including setup and cleanup. Batch native checks in one planned session outside that limit. Never auto-retry, interrupt an occupied session, or automate the desktop. Publish or migrate a consumer only with authorization. Follow project rules for native verification.
