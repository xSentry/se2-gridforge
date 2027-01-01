# Design a grid for play

Start with the impression the player should get and the action they came to perform. Sketch both the outside and the space the action needs. If the two disagree, try a different arrangement while change is cheap. Preserve the user's constraints and existing work.

Use the [design references and block catalogue](#first-build-inspection) for design work. [Review the plan with both directors](workflows.md#iterate-the-plan-before-building) before building any geometry. After the full skill reading, use the links below to revisit the decision at hand. The examples illustrate possibilities. They do not prescribe equipment, rooms, proportions or a sequence of deliverables.

- For an open brief or similar-looking alternatives, [develop a design idea](form.md) and [compare the shapes](#compare-shapes-that-fit-the-work).
- For weak connections or an unfinished surface, study [construction at different scales](construction.md). If a change of state matters, [compare solutions](#compare-fixed-and-moving-prototypes).
- For a place people move through, [shape the experience](space.md), [vary repeated sections](space.md#build-rhythm-into-the-grid) and [fit the activity](#plan-a-working-shift).
- If forms merge or attention goes to the wrong place, compare [color and material](construction.md#compose-color-and-material) under [different lighting](space.md#light-the-activity).
- For a working model, [prove the complete task](#prove-the-complete-task) and use the relevant [command recipes](workflows.md).

### Use the guides during design

When revisiting a section, include its subsections through the next heading of equal or higher level. In a long file, locate the heading and take that range in manageable chunks. Keep catalogue dumps and long reports in separate calls so they cannot displace the design guidance. Save evidence of consequential decisions alongside the plan. A single comparison can demonstrate several principles.

For example, the reference's opening reads clearly because the structure sets it back in shadow. The first model loses the opening when approached from the side. Pulling back the infill exposes a lit return, but also costs reach. Compare the same oblique view and the hand position after the change. Keep the improvement only if the task still works. This is stronger evidence than recording that a guide was read.

## Critique without the explanation

Look before reading the rationale. What catches the eye first? What seems possible here? Compare that impression with the brief and a useful reference at a similar angle. Locate the first distance or moment where the idea breaks down.

If the forms merge at a distance, try shifting weight or opening a gap. If the outline works but parts look pasted on, redesign a junction. If the structure holds up close but the action is hard to discover, move the viewpoint back to where the player makes the decision. An extra lamp cannot reveal a destination hidden behind a wall.

Change the cause and repeat that view with the same scale, light and load. Did the intended improvement survive a turn around the object or a walk back through the space? Keep what works. Reopen the layout when the problem goes deeper than its finish.

## Prove the complete task

Start with what the player expects to do, what needs to connect, and what the build should look like in use. Sketch the external shape and working spaces together. Validate the complete task at the first usable section and again after detailing. Keep the notes proportional to the build. For concepts give proposed checks.

### Keep the gameplay promise

Describe success without naming hardware. Identify who acts, what changes, who or what receives the result and how the player can tell it worked. Derive necessary capabilities from the brief, expected workload and environment. Separate requirements from preferences and assumptions. A role name, guide example or popular reference cannot dictate a parts list.

Follow the work across every boundary. Check compatibility, scale, access, effort, protection and recovery where relevant. Look at how other builders handle the same constraint and compare viable methods in the active catalogue. Test the chosen method at the intended pace and volume with both sides present. A possible interaction may still be impractical if it requires repeated trips, special positioning or outside assistance. If the choice hinges on an unknown, test the plausible alternatives or ask about the missing constraint.

Ask once whether changing shape would materially improve the job. A shift in deck height, a better position or a stock door often suffices. Use the [prototype comparison](#compare-fixed-and-moving-prototypes) for a real conflict that remains. Revisit the choice if new evidence changes it.

### Follow the task across boundaries

Resolve missing details from the intended use. Compare a plausible harder case when a convenient assumption removes an interface. For example, an empty bay hides traffic conflicts, a fully charged battery can hide a shortfall at the saved starting charge, and a jetpack can bypass ground access. Check the original or saved conditions first. When a different mission really is appropriate, state why and name the excluded use. Do not add a ground requirement to an explicitly space-only brief.

Trace the actual start, each handoff, the observable outcome and a safe exit or reset. Keep the original conditions and record the result at each transition. A short note can cover a simple interaction. For complex journeys, a table can reveal where separate tests assume incompatible states.

Build only the surroundings needed for the test in a private copy. Place the operator, other equipment and load together at the actual boundary. Use [engineering checks](engineering.md#model-the-task) and player-height views. Can the operator act from that position? Carry the resulting state into the next test. If someone must step aside, include the retreat, their waiting position during the sweep and the return.

Break a critical transition in a copy. Check that the test catches it, then try recovery from where the fault leaves everyone. Detecting a jam does not get anyone out. A narrower proxy, missing crossing or untested interaction leaves that part open.

### When the evidence disagrees

Separate a design failure from a limitation of the test. A known obstruction calls for a geometry change. If the solver assumes level support across every foot cell, inspect the actual tread profile, height, headroom and contact from both sides. Test the same body against a changed section. An interior-only route, a single-cell slice or an assumed activation can isolate the problem but cannot resolve the original crossing.

Reopen the decision when solving one task sacrifices another. Try a different arrangement that removes the cause, then compare motion if a real conflict remains. Hold the original environment, protection needs and operator effort constant. An exposed opening may improve egress at the cost of cover. A projecting part may improve reach at the cost of ground clearance. A fixed device that looks steerable may require moving the entire host to aim. Compare those consequences in the intended use before accepting a trade.

If a feasible revision remains, make it and repeat the original test. If the remaining question needs a missing capability, inaccessible evidence or a live run outside scope, identify the precise limit and classify the result as provisional. Do not present an unresolved core function as complete.

### Follow one passenger through a lift cycle

Start with the car at rest and the passenger on the pad. Check the crossing onto the lower car. Keep the crew member at the reachable control and the passenger on the car. Trace the command from the saved setting to the drive. If the saved speed is zero and no start command is verified, mark activation unknown. Continue the geometric checks under an explicit motion assumption.

Move the passenger with the car through the stroke while the crew member stays on the deck. Check headroom, deck edges and the waiting position throughout. At the upper stop, start the exit route from the passenger's transformed foot position. Verify disembarkation before resetting the empty car. Repeat for the return trip. Cut power halfway through a loaded stroke in a test copy. A blocked crossing confirms detection. Recovery still needs a way to reach safety from that height.

### Record the result

Keep enough evidence to locate the first unsupported claim. These examples illustrate different levels of proof.

| Question | Evidence to keep | Decision or open issue |
| --- | --- | --- |
| Does a moving assembly earn its place? | When proposed, compare the simple option with the integrated assembly under the same conditions | Show what improves, what becomes harder and how it looks in both states. |
| Did the operator reach the task? | Path across the exterior boundary, working stance and unobstructed aim from that stance | Geometric access can pass while the interaction prompt remains untested. |
| Did the task succeed? | Input and resulting state at the target, including the receiving side of a transfer | A connected port or stored toolbar reference alone leaves the action open. |
| Can the user leave and restore service? | Return path in the changed state, disabled case and a deliberate obstruction | A safe exit with the machine stuck does not demonstrate a restart. |

After each failed trial name the cause, change the design and rerun the failing case plus earlier passing cases affected by the change. Stop when the agreed checks pass or the remaining uncertainty needs unavailable evidence. Preserve the last passing revision and identify exactly what could not be verified.

## First build inspection

Apply this inspection to every new design, redesign and detail pass, from a single seat to a multi-deck station. Keep the scope of a refit. For concepts use available local data without setup, give the reasoning in chat and label unbuilt tests as proposed.

Before sketching the shell, research the job and scale across the sources below. Use generic search terms. Keep private project names, files and prompts out of every search. Honour source restrictions. For offline or no-web requests skip all online searches and use the brief and permitted local references. If a source is inaccessible or lacks relevant views, disclose the gap and continue with the others.

### Find relevant Workshop builds

Search the public **Space Engineers 2** Workshop automatically.

1. Replace `rover` in both searches with a URL-encoded role. Check [Total Unique Subscribers](https://steamcommunity.com/workshop/browse/?appid=1133870&searchtext=rover&browsesort=totaluniquesubscribers) for reach and [Top Rated All Time](https://steamcommunity.com/workshop/browse/?appid=1133870&searchtext=rover&browsesort=toprated) for community ratings. Report the actual sort. Neither measures downloads or proves the build works.
2. Work down each list to the highest relevant blueprints. Open item pages, verify the game and inspect public images. Skip unrelated mods, collections and mismatched roles. If matches are sparse, try a synonym or search for the key task separately. Aim for two distinct builds from different creators. Record title, creator, item link, sort and what you could actually see. The [older studies](#workshop-observations-and-original-exercises) are examples only.

3. Take notes before opening the catalogue. Choose one relationship for form and another for the working interface. Close the references and develop original geometry. Never subscribe, download or import a blueprint for inspiration. Avoid tracing distinctive outlines, layouts, livery or placement sequences. If the result reads as a repaint or scaled copy, change the massing and interfaces and inspect again.

### Search the web for real-world examples and other games

Search for the requested structure or vehicle in use. For fictional builds, find a real place or machine that handles the same constraint. Inspect photos, plans or sections from architects, operators or manufacturers. For a lunar rover garage, try `heavy vehicle maintenance bay floor plan`. Trace the vehicle path, where technicians walk and how the roof spans the doors.

When another game offers a comparable task, search for that building or activity with the game title and terms such as `gameplay` or `walkthrough`. Inspect in-game views or developer demonstrations. Follow the player from approach through use to exit. What tells a driver which bay is open? A still can show a signal above a door. To claim it changes when the bay fills, look for the transition in footage or documentation.

Link the original pages, credit the creators and identify the game where applicable. Distinguish observation from inference. Check whether a useful idea survives SE2 scale, block limits and player controls. For example, try separating the foot entrance from the vehicle lane and check whether the driver can still see the bay signal from the cab.

### Compare the references with the blockout

1. Keep the strongest views alongside the blockout. Borrow specific design solutions. Estimate proportions from visible landmarks, follow the silhouette through each section and study how the reference joins parts. Distinguish visible features from guesses about the interior. Combine useful ideas from different builds around your own payload, framing and identity. Link the sources. Avoid duplicating a complete design or importing its blueprint for inspiration.
2. Compare a similar view of your actual model against each chosen reference. Point to the changed geometry. “Both have wings” tells the player little. “The wing root starts below the canopy, rises over the cargo shoulders and ends in a recessed fan housing” identifies something they can inspect. If the effect disappears without stripes or paint, revise the underlying form. Look again after fitting equipment.

### Vehicle design

Apply these rules to vehicles of every size, including ships and ground craft. Derive the purpose from what the vehicle must actually do. Carry these decisions into [both directors’ reviews](workflows.md#independent-design-review). For a [large ship](#large-ships), apply the staffed base rules as well.

**Reject square, circular or ball-like vehicle forms, including near-squares, cubes, discs and faceted approximations of a sphere, unless the user specifically asks for that geometry or the task requires it.** Avoid broad, unrefined rectangles even when the aspect ratio is far from square. Apply this to each of the six [axis views](render.md#six-sided-vehicle-study) at blockout and final review. A strong profile cannot compensate for a rectangular or circular plan, a ball-like main body or an undeveloped belly.

**Judge the main body independently.** Inspect every vehicle twice from all six directions, first complete and then with its main body isolated. Trace the actual cabin, load bay, cockpit, continuous armour and structural transitions. Hide external attachments such as wheels, tracks, turrets, pods, aerials and projecting weapons. Keep the actual chassis, wheel arches and load-bearing structure. On flying vehicles also exclude wings and fins. For blended wings or multiple hulls follow the occupied and load-bearing sections. Show where the wing ends and body begins, and check each primary hull. Never manufacture a rectangular body by cropping an arbitrary strip.

Trace the dominant volume from nose through the widest section to the tail. Compare widths from above and below, depths in both profiles and corner transitions at both ends. Look for long parallel runs, blunt cross-sections, unbroken slabs and abrupt terminations. Judge real contour changes at thumbnail size. A square bounding box around a swept shape is harmless. Clipped corners, one small notch, lamps or a pointed nose on an otherwise rectangular hull do not resolve the underlying shape.

**Rounding a box is not a redesign.** Inspect the dominant mass with trim hidden. Does the contour bulge uniformly around one centre, with interchangeable ends and nearly the same curvature in every direction? A clipped octagon with a small nose can still read as a ball. Give the approach, working volume and departure end distinct sections. Locate the widest and deepest points where the payload or machinery needs them, then vary how the shoulders, roof and keel lead into and out of those sections. Keep useful curves, round intakes, wheels and local cylindrical sections. A circular component or a round cross-section of a long, directional hull does not by itself make the whole vehicle spherical.

**Flying proportions.** Require **structural body length / full deployed span ≥ 1.25** at blockout and final review. Use [common-scale measurements](render.md#six-sided-vehicle-study). If the body is too short, redistribute working volume along its length or pull the lifting surfaces and propulsion closer in. Keep both ends purposeful. Repeat balance, clearance and mobility checks after changing proportions. If explicit dimensions conflict with the minimum, flag the conflict and keep the result provisional unless the user overrides it.

Change the working section first. Try pulling the flanks inward beyond the widest load, varying shoulder depth, narrowing the tail around the exit, stepping the keel or blending a fairing into the central hull. Preserve useful local rectangles such as a flat docking face or straight aisle. For a boxy or round main volume, cite the explicit request or identify the exact constraint and show which requirement a shaped alternative fails. A rectangular payload alone is insufficient. Refine exposed planes and junctions in clay even where the outline must stay straight. Repeat the six views and affected functional checks after changes.

**Shape armour in section on every vehicle.** Start with the space needed inside. Compare a section through the widest occupied or working volume with one where it narrows. Let the plates follow that change. For example, carry a shallow shoulder over the widest bay, tighten its slope as the bay ends and turn its lower edge back into the chassis. Follow the line across the roof, flanks and underside in unpainted oblique views. A bevel around a constant box leaves the same box underneath. Keep useful flat mounting faces and resolve how their edges meet the shell.

At the weakest transition, compare two actual block arrangements. A long slope can spread a change of depth, a half block can seat a plate behind a lip and a handed corner can return that lip into the next face. Check both ends and the reverse side. Inspect the mesh and confirmed mounts, then recheck clearance and coverage where a taper removes material. Apply this to light skins too. Shape alone proves no damage resistance.

**Choose armour by role and exposure.** Start with the requested class, likely attack directions and the capabilities that must survive. Mark crew, controls, power, propulsion, ammunition, load paths and escape routes on sections through the vulnerable faces. Follow each likely hit through gaps, joints and exposed devices. Place heavy armour where it intercepts a consequential hit. Use light armour where mobility matters more than added protection.

**Keep critical equipment inside armour on every combat vehicle**, including transports expected to enter combat. Enclose batteries, generators, fuel, ammunition stores and essential control and distribution equipment behind a continuous protective shell. Inspect roof, underside, flanks, rear and open seams in combat configuration. A visible battery casing, cosmetic trim or exposed access face fails. Use protected service covers and prove removal. Where a working face must see outside, such as a sensor or nozzle, shield its root and keep vital internals behind armour.

Separate power banks and their supports so a single local loss cannot remove all essential supply. At loaded duty test loss of the largest source or bank by output, the largest by stored energy if different, and a credible hit to shared supports or distribution. Run these cases separately. Recalculate simultaneous draw, stored energy, control and mobility through a safe stop, withdrawal or controlled landing and crew exit. Test any load shedding with the actual controls and remaining sources. If full combat capability is lost, state what survives and for how long. A warning to abort without a feasible recovery fails both design and review.

- A tank intended to take sustained fire should use heavy armour throughout its armoured shell. Check roof, flanks, underside and rear as well as the glacis. Preserve suspension travel and access.
- An attack ship can concentrate heavy armour on the forward arc and around vulnerable thruster roots. Leave lower-risk fairings light. Check what is exposed on withdrawal and keep intakes, exhausts and firing arcs clear.
- On a **light fighter**, reserve heavy armour for vital locations. Protect the pilot or a critical power or control path where the threat warrants it. Keep the rest light and preserve the requested agility.

Treat these as role examples. A changed mission can change the coverage. For combat designs compare the proposed protection with a plausible alternative under the same payload and operating conditions. Record actual catalogue grades, protected zones, remaining exposure, mass difference and the limiting performance change. Budget at blockout and repeat with the finished configuration. Recheck acceleration, delayed stops, lift or axle loads, steering, power and endurance as applicable. Revise the layout if protection and mobility conflict. Neither a block count nor a heavy-armour percentage proves survivability.

**Consider a hinged landing hatch** when the closed panel could double as a landing surface, bridge a height change or shield people during deployment. Where it would resolve a real conflict, [compare working alternatives](#compare-fixed-and-moving-prototypes). Integrate the pivot, bearings and supports into the surrounding structure. Check the closed seam, intermediate sweep, deployed slope and ground contact, suited passage both ways, stowage, controls and recovery after power loss. Keep a simpler door when it already serves the task and the hinge adds no useful capability.

### Landing gear and boarding height

[Decide whether the ship lands](landing-gear.md#decide-whether-the-ship-lands). Ships that never touch down may omit gear. For required or fitted landing gear apply the [landing gear design standard](landing-gear.md) during planning, blockout and final review. Stock gear can mount directly on a suitable hull hardpoint. Any purpose-built extension under the hull makes the assembly custom, even when it ends in a stock block. Reject plain posts and stacked spacers carrying either contact type. For stock gear use the active catalogue and verify the actual block dimensions, mounting faces, orientation and contact surfaces.

**Magnetic plates count as landing contacts only on a custom gear assembly.** A custom leg, skid or foot must carry the load from its contact surface through a distinct support into the frame and keep the hull clear. It can be fixed or retractable. Identify the support and trace the load path with the magnetic pad hidden. A plate stuck directly to the hull, a cosmetic surround, a connector or a flat belly never qualifies, even if it can lock to the pad.

Build a stance around the loaded centre of mass and the expected landing surface. Integrate the legs or feet with structural supports, armour and fairings. Recess the mounting structure where a low floor matters, leaving the feet clear to make first contact. Check the nose, tail, belly, weapons, exhausts and open hatches against the pad. Compare fixed and retracting assemblies if clearance in flight conflicts with the landing stance. Keep the simplest arrangement that passes both the structural and visual checks. Repeat the [gear inspections](landing-gear.md#inspect-the-assembly) after changing the hull or stance.

**Test the intended terrain.** For a field or combat landing ship, assume uneven, unprepared ground unless the brief restricts operations to prepared pads. Define a representative slope, local bump beneath a low projection and uneven foot heights before choosing the stance. State dimensions and why they suit the mission. Keep the level test as a control. Test uphill, downhill and cross-slope with payload extremes and during unloading. Trace first contact, supported centre of mass, hull and tread clearance, open door or ramp, the suited route to actual ground, exhaust, release and departure. A pitch sweep over a plane misses local obstacles. If the hull strikes, a foot floats without adequate remaining support or troops cannot exit, revise the geometry and retest. A pad-only fallback cannot clear field duty. Keep unresolved terrain behaviour provisional.

Measure the entry rise **from the actual ground with the gear supporting the ship**. Include foot projection, sill, door travel and any intermediate step. Repeat loaded, empty and during boarding. For walk-in access on vehicles and buildings, accept an individual rise **up to and including 50 cm (two 25 cm cells)** as a design assumption. A 25 cm step is ordinary. A higher rise within that range is no reason by itself to add a ramp or redesign the entrance. Check each transition, including repeated steps, landing depth, carried loads and headroom. Above 50 cm provide another means of access or demonstrate traversal. Respect stricter user requirements and observed movement failures. This assumption does not change collision geometry or the game engine. A continuous-level solver can reject it without demonstrating an obstruction. Inspect tread, headroom and the full suited footprint both ways. Record an assumed step separately from verified walking. Do not prescribe a ramp solely because that solver failed. If the deployed gear creates a real access problem, change the section or [compare a hinged hatch](#compare-fixed-and-moving-prototypes).

### Work from the silhouette into the joints

Use [form development](form.md) to turn observations into alternatives. Use [construction](construction.md) to decide where the structure needs a secondary form and where a quiet surface is enough.

### Survey the palette

Use the active vanilla or requested mod profile. This PowerShell example produces a compact list instead of printing thousands of mount cells. Keep the unfiltered result for the whole design.

```powershell
$blocks = & $session.command query | ConvertFrom-Json -AsHashtable
if ($LASTEXITCODE -or !$blocks) { throw 'Catalogue query failed' }
$keys = @($blocks.Keys | Sort-Object -CaseSensitive)
function Show-GridForgePalettePage([int]$start = 0) {
    $end = [Math]::Min($start + 50, $keys.Count)
    for ($i = $start; $i -lt $end; $i++) {
        $key = $keys[$i]
        '{0}/{1} "{2}" {3}' -f ($i+1), $keys.Count, $key, ($blocks[$key].size -join 'x')
    }
}
Show-GridForgePalettePage 0
```

For a profile, insert `--catalog $modSet.catalog` before `query`. For the project CLI use `gridforge query`. Inspect the complete list by family, including blocks usually found inside buildings. Look beyond familiar armour, wedges and coloured cubes. Check each shortlisted candidate in the installed definitions and a small assembly. A vent insert can have a deep body. A compact lamp may mount on only one face. A rail can cross a sightline even when its bounding box fits. Check apparent scale against the grip, tyre, suited head or access hatch beside it.

Call `Show-GridForgePalettePage 50`, then 100 and so on in the same shell until the last row reaches the total. In a fresh shell reload the query and function. Recover any truncated rows. A filtered search, sample or count alone leaves the survey incomplete. Record the profile and total reviewed. Repeat when the catalogue changes. If unavailable, state the gap and leave exact choices unverified.

### Test the shape and armour together

For each distinct area record the job, candidate keys, chosen key and pose, rejected alternative, required clear space and likely failure. Include working equipment, a support and a useful fitting in the first section. Give trim room to turn and end.

Try a representative junction at its actual scale before repeating it. Look for useful differences between candidate blocks in context.

- **Shape.** Build two versions of the hardest join around the same equipment. Compare a short slope with a longer or half slope. Try a corner and its inverse where the plane turns. Check both hands, the return underneath, actual mount faces and the mesh in grazing light. A smoother brow loses if it fouls the hitch at full articulation.
- **Armour.** Follow [Vehicle design](#vehicle-design) for vehicles. Elsewhere choose grades by the loads, hazards and exposure of each zone. Use actual prefab keys and mass evidence. A single grade can be appropriate. Record unverified protection assumptions and retest the affected supports and systems. Paint cannot change the grade.
- **Scale.** On a compact tug, fit the coupling, guard and recessed work light together. Check the beam, sightline, clearance and removal path with the guard installed. On a carrier, test each distinct deck and bay type, then inspect the first, middle and last repeats and every transition. Look for an inaccessible service face at a bulkhead or a bevel cut short at the hangar. Reuse a proven section only where the job and clearance still match.

| Inspect | What should be there on the first pass | Try to break it |
| --- | --- | --- |
| Approach and nose | Distinctive section, protected lenses with a real beam path, grille or intake where the machinery warrants one, a bumper carried by the frame | Cover paint and lamps. Can a worker tell a parts cart from a plough or a patrol truck? |
| Cab and threshold | Glass with visible framing, a sill, grip and foothold where a suit approaches, a thin supported shade, instruments visible from the seat | Aim from the ground and from a step on each side. Move one cell. Test the rail, helmet, wheel and guard against the sightline. |
| Flanks and frame | Arches following the swept tyre, structural rails, actual panels, breakers, tools, vents and covers near the equipment they serve | Follow one seam from nose to tail. Check both ends of cables. Inspect the hidden side and the panel with its neighbour installed. |
| Work end | Job-specific hardware visible on approach, a marked latch, protected coupling, clear load path, local work light and distinct tail signature | Carry a load to it. Try an oblique approach, low aim, lights off, damaged support and blocked primary route. |
| Underbody and roof | Continuous paths from payload to chassis, crossmembers, accessible packs, solid feet under masts and adequate travel | Inspect from below and above. Check confirmed mounts separately from possible contacts. Remove the critical support in a copy. |

Choose fittings that serve this particular owner. A fleet may share controls and brow geometry while the work changes between trucks. A recovered machine might carry a replacement plate, a repair brace and a mismatched case. Keep stripes at genuine pinch points. Allow an uninterrupted field beside the key control. Cut unrelated ornaments and avoid repeating tiny blocks across quiet surfaces. Review the distinct families actually used against the shortlist. A high count of armour variants can conceal an empty design.

### Diagnose weak details

| Symptom | Design change | What to verify |
| --- | --- | --- |
| The silhouette looks like a toy | Compare the operator, glazing, grip size and structural thickness. Reduce oversized trim. Set stance, wheel size and arch together from the actual load. | Inspect the unpainted profile beside a known-scale part. Check compressed and steered clearances and the nearest visible ground. |
| A broad panel still looks empty after painting | Break it at a real service joint. Recess functional equipment, support its edges and terminate a rail or utility run there. Leave room for hands and a clear patch beside controls. | Inspect from the working position. Remove a fitting in a copy. If its absence changes neither the job, construction nor identity, reconsider it. |
| The shape suggests the wrong job | Find the feature causing that reading. Change the outline and bring the most distinctive working equipment into the first normal approach view. | Hide titles, paint and context. Compare the nearest lookalike from both approach and departure. |
| The render shows a useful fitting but the player cannot use it | Move the mounting face or clear the obstruction. Check both ends of a working connection and provide a safe operating position. | Try the intended target and an adjacent miss. Retest the supporting structure, access and equipment with the load in place. |
| A clear sightline starts where a suited operator cannot stand | Widen the foothold, move the grip or lower the target. Leave a visible route from the ground to the controls. | Support both boots and clear the torso and helmet. Aim from that same stance and check hand reach. Test the next stance beside it. Keep native interaction and exit checks open. |
| A mechanism passes in isolation but fails when installed | Revisit mass distribution, operating clearance and supply before enclosing the machinery. | Inspect real mounts. Exercise empty, loaded and failed supply scenarios and identify the remaining native checks. |

### Before showing the first model

Use the [critique](#critique-without-the-explanation) on the unembellished geometry. Test the most doubtful interaction from the player's actual approach. Choose additional angles to expose what the first image hides.

Hide the title. At approach distance name the job, direction and likely owner. Compare the nearest lookalike. For vehicles compare all six unwarped views with the reference and explain departures in terms of actual scale and use. Test the weakest view in raw SDK materials, clay and silhouette. At suit height find the first grip, control and work target. Trace a visit and return with the lights off. Inspect both front blind corners, the rear, roof and underside. Keep these notes private until the reviewers have recorded their own first impressions.

## Plan a working shift

Start with the busiest ordinary day. Who arrives while another crew is asleep? What comes in full and leaves empty? Where does a mechanic stand while the line runs? Infer a practical answer from the mission, site, duration and size. Record assumptions beside the plan. For an abandoned site, work out its former routine first, then interrupt it where the story requires.

### Staffed bases and outposts

Apply the following to ground bases, outposts and [space stations](stations.md). Apply the same requirements aboard [large ships](#large-ships) for the full voyage. Treat a standalone staffed site as a continuing operation unless the user specifies temporary use. A watch length determines staffing. It cannot define the life of the facility. Infer the crew, visitors, peak loads, resupply interval, environment and production duties from the brief. Size the site around them before fixing the footprint. A small outpost can share rooms and shorten supply runs. Keep the functions. For an explicitly dependent annex, identify and verify the host connection and capacity. For temporary or unmanned sites record which needs genuinely disappear and how service or recovery works.

At blockout reserve usable room and connection space for each required function. At delivery show the installed chain and furnished spaces. Record any unavailable function as a gap. Do not invent a depot, shorten the shift or reduce staffing to excuse a missing function.

### Fit people and work to the available space

Keep a table or sketch per deck showing location, occupancy, neighbours, actual contents and usable floor area in cells. For a single seat or unattended site sketch the operator or service position. Count people at work, meals, rest and handover. Reserve space in every option for storage, equipment, conveyor turns, working clearances and furnishings. Reject a layout that fits only by losing a required function.

| Brief | How the layout changes |
| --- | --- |
| Short sortie, rover or unattended relay | Concentrate detail at the seat or service hatch. Give the operator a step, handhold, sightline, reachable controls, secured tools, light and access to charge or refuel. Put the cargo face on the unloading side. Leave overnight facilities at home. |
| Small liveaboard or remote post | Provide receiving and suit storage, general stores, a service bench, a watch desk with local storage and handover space, rest, hygiene, meals and first aid. Combine mess, briefing and off-duty space around a folding or shared work surface. Screen the bunk from the entrance and work lights. Put personal kit, washing and provisions within a few steps. Keep dirty repairs out of food prep. |
| Permanent base, long-haul ship or staffed station | Allocate quiet quarters, hygiene, catering, common space, watch stations, administration, medical support, stores and engineering by crew and duty. Give visitors a route to their destination without entering quarters or machinery rooms. Add specialist rooms for the work actually done. |
| Large, busy or multi-deck facility | Group cabins around local washrooms and a shared lounge. Distribute tool stores, aid points and controls near remote work areas. Separate crew, freight and maintenance lanes. Align landings, shafts and service risers across decks. Provide a second way out of vulnerable occupied wings where possible. Scale large unmanned holds by handling and inspection needs even with a tiny crew. |

Draw the crew journey, freight journey and repair journey over the same plan. Mark crossings, door queues, turning space and the narrowest return path. Move a doorway or turn a machine before widening the whole building. In a tight craft, schedule loading and boarding separately if they share a ramp. Where freight handling and passenger movements overlap at peak demand, give them separate lanes. At low throughput a shared gangway can serve staggered arrivals if maintenance and emergency access remain available when it closes. Keep clear space for staging, manoeuvring, future expansion or a view when it serves a purpose.

Place the largest object with its user, nearby activity and whatever needs to open beside it. Include real wall thickness, floor depth, headroom and equipment backs. If the fit is tight, try turning the work or separating conflicting activities in time. Where the job requires concurrent use, keep that overlap in the test. Try one furnished section before repeating it.

For example, the default [route](engineering.md#model-the-task) body occupies 3 × 8 × 3 cells. Two people passing abreast need at least six clear cells across even before allowing elbow room. A four-cell doorway can pass one at a time. Try a wider landing outside it and recess the locker that snagged the queue. Use the actual suit and load envelopes when known. A single successful path leaves simultaneous traffic untested. For competing shifts on a level deck, [rehearse the crossing](npc.md) with both actors.

### Furnish the action at player height

Use the applicable rows below. Place actual catalogue fixtures and check their posed meshes. Label scenic substitutes and exclude them from working capacity. Choose furnishings from the action. What arrives in someone's hands? Where can they set it down, see the result and leave safely? Locate tools, supplies and controls at the point of use. An unused room label or an empty floor with enough square metres proves little. Show the difference between shared and personal spaces through what stays there between visits.

| Space | What the player should find |
| --- | --- |
| Arrival and suit change | A sheltered threshold, controls reachable from both sides, somewhere to wait clear of the door, suit storage, bench and resupply on the way back out. Separate dirty gear from the clean route. Where pressure matters, fit the suited party between both closed doors and provide a way to recover from either side. |
| Sleeping chambers and hygiene | A berth and personal storage per resident unless sharing is justified, a clear way to get up, reading light, privacy and a ledge for small belongings. Screen toilets and washing from the corridor. Put linen, laundry and waste nearby. Buffer sleepers from engines, queues and galley light. |
| Galley, mess and recreation | Follow provisions from pantry to prep counter, serving edge, seats, tray return and cleanup. Seat the largest meal group and leave a path behind occupied chairs. Give a long-stay crew a different place to relax, with a view, shared activity or quiet corner. |
| Office, dispatch and bridge | Face the relevant work or approach. Provide the operator's seat, console, work surface, local storage and a place for a handover. Let a visitor reach the counter without walking behind the operator. Separate private meetings, planning and communications when simultaneous duties compete. |
| Clinic and emergency response | Keep the route from the busiest hazard or berth short. Allow corners for a casualty and helper, treatment access along the bed, supplies, a wash point and screening. On a day craft put the aid kit close to the exit. |
| Cargo, hangar and workshop | Mark receiving, inspection, stock, outgoing orders and returns. Face container access toward picking aisles and ports toward services. Leave a set-down area for the largest load, tool rail, parts bins, lit bench and room to pull a failed component out to the bay. Protect the pedestrian edge. |
| Engineering and utilities | Group noisy equipment along a service passage. Face gauges, controls and inspection panels toward the mechanic. Give tanks protected supports, batteries an accessible rack and a large reactor its own room with fuel access, shutdown controls and a removal route. Keep escape routes clear of the work area. |

Carry the same visual language between rooms. Put a landmark at each decision point, deck identification at landings and a distinct shape or light at the next control. Check from both directions without relying on colour alone. Detail the floor edge, ceiling services and back of the door as well as the focal wall. Vary repeated bays with evidence of a particular user or task, such as a half-cleared repair bench, a spare filter beside its housing or a night watch desk facing the berth. Keep worktops usable. Match wear, repairs and personal effects to age, ownership and upkeep.

### Follow one shipment and one power cycle

For bases, outposts, space stations and large ships, provide a complete logistics chain from an accessible receiving point through sized general storage to each relevant consumer and back to collection or dispatch. Include consumables, spares, defence supplies and fuel where needed. Show the real conveyor ports, compatible sizes, junctions and service access. Direct mating can serve a short branch. One cargo box touching one gun proves only that branch. Document manual handoffs for goods or endpoints that cannot use conveyors. Test loss of a branch and trace replenishment with the next delivery present.

1. **Size the cargo room.** List incoming lots, consumables, spares, work in progress, finished stock, returns and waste. Find the largest simultaneous inventory between collections, including a delayed pickup where plausible. Check container mass, volume, stack and item limits where known. Leave room to unload the next batch. Carry the loaded mass into vehicle checks. Keep fast-moving stock near the handoff and secure hazardous stores away from living traffic. For whole craft, pallets and oversized parts, trace the physical handling route through the smallest opening and around the tightest turn. Only count compatible inventory items as conveyor freight.
2. **Choose the work done here.** A transfer depot may only need storage and dispatch. For manufacturing, choose a real product and work backwards through installed recipes to raw inputs. Compare required batches per shift with machine rates and processing time. Size parallel machines and buffers around the slowest step. Place the operator, queue controls, input staging, output collection and reject bins along that sequence. State any assumed rates or off-site steps.
3. **Route real ports.** Start with the hardest turn from the loading face. Use matching opposing ports directly for a compact pair. For multiple bays, run a full-size conveyor along a service wall or under a removable deck with accessible junctions. Reserve vertical runs before stairs and doors. Branch to stores, tools, machines, reactors, refill points, weapons and other supported consumers as fitted. Only conveyors, cargo and supported connector interiors relay paths. A narrow branch cannot pass full-size goods. Check [supply paths](engineering.md#trace-supplies-before-adding-the-shell) even for a small craft. A connected graph alone leaves rates, filters and live transfer open.
4. **Separate gas needs.** Trace ice delivery to the O2/H2 generator and compatible branches to oxygen and hydrogen tanks, suit or medical refill points and hydrogen propulsion as required. Budget starting fill, consumption over time, peak flow, conversion power and return reserve for each gas. Locate external refill access clear of hot exhaust and traffic. Record any manual supply and unmodelled crew demand. Never assume a docked visitor supplies a missing network. On airless sites include crew oxygen, refill and pressure recovery after each opening. Record quantities the simulator cannot verify.
5. **Select and size the site's power grid automatically.** Compare the options below against peak demand, sustained load, available area and local conditions. Record the chosen mix, counts, effective output and why the other options fit less well. Fit the working sources, storage, distribution, isolation and restart controls. Batteries buffer interruptions. A standalone staffed site requires replenishable generation even if the opening charge lasts several shifts.
6. **Give the operator control.** Decide what runs during normal duty, peak work, standby and recovery. Group lights by area and separate essential services from loads that can wait. Put a local stop by the machine and status where the decision happens. Use meaningful equipment names, terminal groups and supported toolbar actions when configuring a blueprint. Check the saved targets. Distinguish a proposed shutdown sequence from controls the player can actually use.

#### Choose generation by demand and environment

| Option | Selection and sizing evidence |
| --- | --- |
| Solar panels | Start here for low or intermittent loads with usable exposure. Account for orientation, parked vehicles, shading, night and eclipse. Size the illuminated surplus to restore reserves. |
| Wind turbines | Consider exposed stationary sites with atmosphere, adequate spacing and clear airflow. Check calm intervals. Combine with solar where the profiles complement each other. |
| Nuclear reactors | Consider sustained high loads, constrained sites or long renewable gaps at any scale. Verify compatible fuel, receiving, storage, feed, service clearance and resupply interval. Budget a source outage. |

Use the active catalogue and [operating profiles](operations.md). Compare peak supply including discharge limits with simultaneous demand. Integrate deficits through the longest credible shortfall above restart reserve. Run consecutive duty and recovery phases without resetting charge between shifts. Demonstrate that the next cycle can start with replenished stores and no accumulated charge deficit. The offline model credits only renewable surplus for battery charging. For reactor service show sustainable direct supply and separately substantiate any claimed recharge. Test loss of the largest source and essential service recovery. If site conditions are unknown, state assumptions and test poor conditions before approval.

### Large ships

Treat a large ship as a **mobile base under every [vehicle rule](#vehicle-design)**. Apply this when the brief calls it large or its mission implies a base aboard, such as a carrier, a multi-deck crewed freighter or a self-contained expedition ship. Judge by use, occupied decks and endurance. A small crew can operate a very large ship. Record the classification and assumptions before choosing the hull. For an unmanned ship retain the logistics, machinery and visiting maintenance crew's needs. Keep narrow refits within scope and report inherited gaps. Apply [space habitation and recovery](#space-habitation-and-recovery) as well.

#### Plan the voyage and decks together

1. **Start with a manifest.** Count watches, sleepers, passengers, visitors and returning flight crews at peak occupancy. Set the longest interval between verified supplies, a plausible delay and the diversion or rescue time. Apply [staffed base planning](#staffed-bases-and-outposts) and [furnishing](#furnish-the-action-at-player-height) across the ship. Record usable area, occupancy and equipment per deck. Fit quarters, hygiene, meals, recreation, medical care, offices, stores and repair facilities to actual demand. Show handover on the bridge, communications, docking control and local machinery shutdown. Separate quiet spaces from engines, hazardous stores and hangar traffic.
2. **Draw a section through the ship.** Align crew passages, freight handling, maintenance access and service risers across decks. Mark isolation doors, suiting points, deck changes and emergency routes. Check the largest replacement part from its installed position to the receiving bay. Where craft dock or embark, use the largest intended visitor to trace boarding, unloading, refuelling, launch and a missed approach clear of people, exhaust, weapons and moving doors. Give hangar operations a visible control position. Keep the hangar usable without opening living decks to space.
3. **Carry the [shipment and power cycle](#follow-one-shipment-and-one-power-cycle) through flight.** Size storage and conveyor branches for provisions, spares, propellant, mission cargo, returns and any embarked craft. Include production only where the mission calls for it. Compare departure, peak simultaneous cargo and return loads, including carried craft, armour, fuel and reserves. Recheck thrust, braking, manoeuvring room, docking and any landing gear at the limiting loads. A mining ship may be heaviest coming home.
4. **Budget a second departure.** Combine continuous habitation and service demand with each phase's propulsion, loading, production, launch or combat loads. Select onboard generation for actual attitudes and eclipse. Give wind no credit in flight. Track battery discharge and energy, reactor feed, oxygen and hydrogen separately through delay, diversion, recovery and replenishment. Verify any shore supply against a specific host, transfer rate and berth time. Run the [next cycle](operations.md#interpret-the-evidence) without resetting stocks or borrowing the emergency reserve.

### Space habitation and recovery

For large ships and [space stations](stations.md), count residents, visitors and visiting crews aboard at peak occupancy. Mark gravity, suit access, isolation boundaries, assembly points and recovery time on the deck plan. Fit [crew facilities](#furnish-the-action-at-player-height) and plan for [weightless transitions](#connect-the-building-to-its-surroundings). For unattended installations test the visiting service party.

**Plan an exterior repair.** Use the [ISS Quest airlock](https://www.nasa.gov/international-space-station/international-space-station-assembly-elements/) as a reference. Separate suit preparation, refill, tools, spares and staging from the passage between the inner and outer doors. Check a suited worker with the largest tool, controls on both sides, exterior lighting and a clear route to the equipment. Disable the usual return hatch and trace an alternate entry or assisted recovery before suit reserves run out.

#### Lose a compartment

Use [NASA's crew access guidance](https://www.nasa.gov/reference/8-0-architecture-vol-2/) and the [IMO's approach to survivability](https://www.imo.org/en/ourwork/safety/pages/passengerships.aspx) as design references. The following are GridForge gameplay checks. Record assumed hazards and distinguish spatial studies from demonstrated SE2 behaviour.

- **Separate the exits.** Give each occupied deck and major occupied zone two separated ways out to protected assembly areas and onward to distinct exits. Provide an alternative to the main vertical route. Two hatches behind one lift, airlock, exposed passage or powered control can fail together. Close the busiest crossing and trace the surviving path from the bridge or station control, quarters, engineering and remote work areas. Repeat with the primary exit unusable. Keep escape clear of cargo, hot machinery and hangar doors.
- **Get everyone to safety.** At player height follow deck identifiers, directional markings and emergency lighting with normal lights off. Check suited clearance, controls on both sides, a casualty with a helper, queues and the last person through. For pressurized spaces, fit the suited party between closed airlock doors and budget cycles, gas and time for the whole queue. Check how a player reaches the controls without gravity where relevant. Check travel, docking and landed states as applicable. A drop from a high hatch or a step into vacuum needs a credible onward route. Show how everyone can shelter until recovery or transfer to a rescue craft. Count usable places, supplies, access and launch clearance after the failure. If relying on suits, show endurance and a reachable destination.
- **Contain the damage.** Separate habitation from the hangar, machinery and hazardous cargo with closable boundaries. Isolate a breached or burning section in the study. Trace the surviving route to medical aid, repair stores, local shutoffs and an alternate control position. Check access from the intact side, pressure recovery where relevant and how the crew restores service without reopening the hazard. Never infer pressure containment from a closed mesh.
- **Keep essential services running.** Separately lose the largest power source or bank. Shed optional loads. Trace surviving control, communications, lighting, doors, life support and any propulsion needed to stop or divert. Check for a shared feed, junction or compartment that defeats both supplies. Walk through a restart from the surviving supply, including the first powered door, control and fuel feed. Compare remaining output, energy and consumables with time to restart, reach refuge or receive help. Retain all combat recovery requirements. Identify unsupported systems and scenic substitutes. Give them no working capacity.

Keep a short record for each failure showing the disabled element, people affected, surviving path, limiting capacity, required time, available reserve and first unverified step. A blocked route should fail the original test. Show the alternate succeeds with the obstruction still present. Where a capability cannot be demonstrated, state the gap and keep the affected claim provisional.

### Connect the building to its surroundings

- **Surface sites.** Follow the grade from road to ramp to sill. Carry heavy bays down to foundations. Keep landing exhaust, reversing trucks, entrances, antennas and generators out of each other's way. Give a roof installation a repair approach. Show where the next module could attach without leaving a dead conveyor.
- **Ships and orbital stations.** Define local up, gravity assumptions and the transition from docking to interior travel. Provide orientation cues and handholds through weightless sections, and secure loose kit. Compare full and empty load distribution. Trace how docking loads, tanks and engines meet the frame. Aim windows from actual seats. Align exterior access covers with equipment behind them.
- **Habitable volumes.** Trace the boundary around each occupied zone, including deck penetrations, glazing, hangar doors and utility runs. Plan air supply, circulation, isolation and emergency suit access where the environment calls for them. Give heat-producing machinery a plausible cooling path. Check available definitions before claiming simulated functions. A sealed-looking room, vent detail or closed-door render cannot establish pressure or cooling.
- **Failures.** Trace a blackout from a dark workstation to an exit and the restart controls. Block the main passage or lose a supply branch in a copy. If claiming redundancy, check that the alternative avoids the same failed junction, doorway or room. Identify what can shut down first, what must stay supplied and how the crew restores service. Separate design intent from configured actions and tested behaviour.

### Try the plan against a real day

For **a one-seat yard tug**, trace the loaded approach from the pilot's eye. Keep an alignment mark visible over the load. Fit a small store against compatible ports, protect the battery behind a service cover and light the handoff. Give the pilot a grip and a place to secure the inspection kit. Test the loaded stop, the empty return and a missed charging slot. If a trim piece blocks the only way to reach the coupler, reshape it.

For **six resident miners in two crews of three**, allow six berths and lockers. Three mess seats work with staggered meals. A shared briefing over breakfast needs six places. Let the returning crew shed gear by the rover bay while the next crew collects tools. Put dispatch overlooking the apron, a washroom between changing and quarters, and the galley beside the mess. Take ore directly from the unloading face to bulk storage along the workshop wall. If the base exports ore, use the saved refinery space for staging and repairs. If it makes parts, fit the processing chain, reserve outgoing capacity and rerun the power cycle with both crews present.

For **a large orbital repair station**, follow a visitor to reception, a damaged module to inspection and a technician from spares to the far side of the occupied berth. Give dispatch sight of both traffic and the transfer floor. If the shortest repair route crosses the waiting area, move the parts store or add a service connection. Try the same job with the main lift unavailable. Review each landing separately when the route model cannot represent the transition. A second lift behind the same blocked door leaves the crew stranded.

## Shape the build around changing tasks

When states compete for the same space, sketch them over one another. Mark the first collision, loss of reach or exposed edge. Look at where the person or payload would be if movement stopped there.

**Never leave a vehicle compartment permanently open unless its intended function or the brief requires it.** A pickup bed can stay open to accept loads from above. Its cab still needs to close. An opening needed only for boarding or loading needs a working closure for travel. Reserve its space in the blockout, then check access with it open and protection with it closed. A gap left for convenience or to avoid fitting a door is a design defect. Enclosure alone does not establish airtightness.

**Never add fixed stairs to a small vehicle entrance just to reach the ground.** This includes stairs assembled from individual blocks. Resolve the height difference in the layout first. A projecting substitute still has to clear the terrain in use. The rule does not require a moving assembly.

### Choose what moves

Start with the change the player needs. Adjust the layout and try stock devices first. If two states still need incompatible geometry, reserve space for a [linked assembly](blueprints.md#design-a-moving-assembly) while the frame is open.

| Required change | Candidate | Decision to test before plating |
| --- | --- | --- |
| Fold, tilt or change pitch | Hinge for a boarding ramp, folding guard or adjustable sensor | Locate the pivot so the inside corner clears the sill and the outer tip clears the ground and bystanders throughout the arc. |
| Reach, lift or retract in a straight line | Piston for a cargo lift, docking arm or retractable service rack | Budget the retracted body, extended shaft, head and carried load. Can the operator still reach the return control at full extension? |
| Turn around an axis | Rotor for a crane, scanner, rotating berth or indexed tool station | Check the farthest corner and the counterweight through the permitted sector. Identify the parking angle and the route still open during rotation. |
| Reach a target from several directions | Rotor, piston and hinge for a transfer arm | Choose axis order from the load path. A motor near the base carries the downstream actuators too. Compare turning while extended with retracting before turning. |

### Compare fixed and moving prototypes

Build the linked comparison when the user requests movement or when a material problem remains that movement could solve. Test the conflict in the actual working and travel states. A simple design that satisfies both needs no extra mechanism. If both alternatives fall short, change the section or placement instead of choosing whichever failed less. Diagnose a proxy failure before choosing hardware. For example, a continuous flat support check can reject a small step without establishing whether a player can step over it. Inspect the height, footing, overhead clearance and actual obstruction. Keep the live crossing open if the tool cannot model it.

Look at both ends of a moving assembly and the surrounding structure [as a single design](construction.md#let-movement-justify-the-construction).

1. **Freeze the test before choosing.** Record the task, acceptance limits, payload, operator size, environment and failure case. Fix the reference plane for each dimension in a common frame. Measure from the same boundary on both versions. If the hull grows around a mechanism, count that growth against the original envelope. Record the overhang in cells or metres, the blocked sector, the lost capacity or the failed route.
2. **Build both versions at full scale.** A short editable section is enough if it contains the real interfaces, nearby obstacles, load and controls. Fit the simplest plausible [linked subgrid](blueprints.md#design-a-moving-assembly) into a copy. Use the actual pivot, stroke or rotation axis. A sketch, a detached prop or a previous fixture in empty space cannot demonstrate fit.
3. **Repeat the same checks.** Compare parked, working and maintenance views from matched cameras. Exercise deployment, the closest intermediate pose and return. Test both versions after power loss and consider a jam partway through travel. Include added mass, power, control access and recovery. Keep the original result visible if a diagnostic proxy passes. A one-cell foot slice cannot clear a failed three-cell-deep walking test.
4. **Decide from the evidence.** Prefer the moving version when it removes the drawback and meets the other requirements. Keep fixed when the measured benefit is too small or the mechanism introduces a worse limitation and the fixed version still meets the brief. If neither passes, revise the design and repeat. Recheck the winner in the complete build.

For each decision, save both plans, configuration and motion inputs, matched views and reports. Summarise the original drawback, paired results, choice and residual cost. If the user explicitly rules out moving grids or requests only a concept, document the limitation within scope. When tools or definitions are missing, complete feasible work, identify the missing check and label the choice provisional.

### Review the shape before adding fittings

For an open brief, change a major spatial relationship between alternatives. Try moving the payload between the engines, below a bridge or behind a forward cab. Keep capacity and clearance constant. Compare bare top, side, end and underside views in the parked and working states. If the alternatives differ only in fins, stripes or surface fittings, reopen the layout.

Trace a section through the working end, widest load and exit. On each flank, follow the skin into the cockpit, engine mount or occupied bay. On the belly, follow a landing load to the frame and identify which equipment takes the first impact. Protect vulnerable packs while keeping replacement paths open. Break a long uniform housing where a real intake, brace or service opening belongs. Remove a fitting that implies an unavailable control. Keep plain surfaces where they help the player read the mechanism.

Save the weakest matching views before and after the structural change. Once the detail is installed, rerun the sweep, route, exhaust, sightline and equipment checks it might affect. A one-cell trim piece can obstruct a weapon or catch a moving panel.

## Choose a footprint that fits the brief

Start with the identity in the brief, including any faction, reference or established local style. If it is implicit, infer what the occupants value and what the site makes difficult. For a sparse brief, choose a plausible working premise and label it as an assumption. Translate it into decisions a player can see at a distance and touch up close. Treat this guide's examples as exercises. Derive fresh forms and motifs from the current brief instead of copying the examples into the build.

Sketch the occupied areas and the empty space between them. For a base, draw the foundation edges, outdoor work, entrances and paths between buildings. Include the site as a whole and each new structure within it. For a craft, draw the hull around the load, crew, propulsion and openings. Check the actual deck plan when a roof or common landing pad hides the layout from above.

Similar or identical footprints can be the best choice. Two ice depots might use the same unloading bay so drivers can line up from the same bay markings at either site. Keep that arrangement where it works. If one depot now sorts loads by grade, try separate docks around a central stockpile and compare the truck routes. A shorter queue might justify the extra space.

When a familiar layout comes to mind, ask which part of this brief led you there. A glance at recent designs can reveal habits such as putting every entrance in the centre or routing every job through the same hall. If convenience is driving the choice, sketch an alternative around the most demanding task. Judge it by access, fit and character. Keep the familiar solution if it works best. There is no need to change a shape or add decoration just to make it different.

## Compare shapes that fit the work

For an open brief make three connected, editable alternatives using the active catalogue. Keep crew, payload, envelope, orientation, terrain, moving parts, exhaust, doors and access requirements comparable. Mark the primary and weakest views. Write one sentence a player could verify from an unpainted thumbnail. From a distance compare the largest gap and section changes, then trace one support to its load and inspect what the brightest mark identifies up close. Use different references for form and the working interface. Explain one relationship you can test in two views. A reference image supplies no dimensional limits.

Keep the task, load and relevant constraints comparable. Explore a change that would matter even if all the paint and fittings disappeared. Different answers can share an envelope. For a focused edit, preserve the features the user wants kept.

Compare connected rough plans with `gridforge compare a.json b.json c.json --output local/choices.png` using your actual paths. Open the image. Compare the unpainted views before reading the scores. What carries the load? Where does daylight pass through? A convincing top view may hide a weak profile. Use `--root` to isolate a parked object. A matching outline in one projection does not settle the comparison. Name the winning feature and trade-off. Preserve that feature while revising the weakest view. Keep the simpler version when the added geometry disappears during play.

## Workshop observations and original exercises

The links below are visual references. Observations refer to cover images. Performance and internal layouts cannot be inferred from them.

| Study | What to look at | Try in a different build |
| --- | --- | --- |
| [Superhawk](https://steamcommunity.com/sharedfiles/filedetails/?id=3819383409) and [Lancer](https://steamcommunity.com/sharedfiles/filedetails/?id=3860082478) | A continuous dark centre leads the eye forwards. Edge colour stops at a change of plane. | Draw a rescue cutter's centreline from winch to canopy. Break the shoulder at the rescue bay. Keep the canopy above the nose when viewed from the side. |
| [Scorpio](https://steamcommunity.com/sharedfiles/filedetails/?id=3807084886) and [ProtoJet](https://steamcommunity.com/sharedfiles/filedetails/?id=3857107612) | Wide end masses, a narrow body and gaps separate the functional groups. Small coloured caps emphasise the extremities. | Give a survey craft two forward instrument pods. Leave one continuous slot of sky between each pod and the neck. Check the slot from below. |
| [ARTIC-1](https://steamcommunity.com/sharedfiles/filedetails/?id=3853119791) and [Mission Runner](https://steamcommunity.com/sharedfiles/filedetails/?id=3621168964) | A long unbroken plane or rail holds a much busier strip of machinery together. | Give a tanker one calm dorsal shell. Sink the service run below it and expose only the couplings at each end. Trace the run from the maintenance side. |
| [Manta Freighter](https://steamcommunity.com/sharedfiles/filedetails/?id=3690484680) | The loading aperture dominates the end elevation. Stacked machinery frames it and the ramp carries it down to human scale. | Size a salvage berth around the largest recoverable load. Set the inner door back behind a load frame. Verify both the cargo sweep and a separate operator lane. |
| [Latitude](https://steamcommunity.com/sharedfiles/filedetails/?id=3861063480) and [LMTV](https://steamcommunity.com/sharedfiles/filedetails/?id=3796577122) | The window band and wheel openings read immediately. A plain cargo box works because the cab, chassis and exposed gear have distinct depths. | Locate axles and stance first. Step the cab forward of a detachable load, recess a dark sill and use the gap for a service step. Test both sides, cab sightline and tailgate. |
| [Alpha Station](https://steamcommunity.com/sharedfiles/filedetails/?id=3860324962) and [Vulcan Station](https://steamcommunity.com/sharedfiles/filedetails/?id=3793326276) | One station narrows in stages below a broad crown. The other stretches above a void on discrete supports. Both have a visible structural order. | Choose a vertical hub or a lateral span to fit the approach. Separate public and utility volumes with an open throat. Carry the main load down through piers or back into a spine. Draw the underside before furnishing the roof. |

### What survives a change of scale

These additional covers appeared in the first three pages of the [SE2 top-rated Workshop list](https://steamcommunity.com/workshop/browse/?appid=1133870&browsesort=toprated&section=readytouseitems) during this review. The list changes. It includes props and mods as well as grids. Use it to find examples, never as proof of performance or a universal style preference.

| Compare | Visible relationship | Test it on a new design |
| --- | --- | --- |
| [P.U.P. Scout One](https://steamcommunity.com/sharedfiles/filedetails/?id=3767882563) and [CV-11](https://steamcommunity.com/sharedfiles/filedetails/?id=3763396898) | The roof, dark windscreen and lower lamp band run across the cab. The body steps back above the wheels. | Cover the cargo area. Can you still read the face at tyre height? Check from the seat before extending the visor and shorten it if it hides the approach. |
| [Rebar](https://steamcommunity.com/sharedfiles/filedetails/?id=3763508197) and [TOAD](https://steamcommunity.com/sharedfiles/filedetails/?id=3651167222) | A continuous painted lip groups several smaller mechanical parts. The outer profile stays simple across a dense undercarriage. | Fit a strip above a wheel bank or landing gear. Terminate it against a brace, cut it at moving joints and inspect from below. |
| [VTOL Shuttle](https://steamcommunity.com/sharedfiles/filedetails/?id=3759515974) | Two large round openings interrupt a compact shell. The small illuminated equipment is gathered on a lower ledge. | Cut machinery into a shoulder. Leave room for thrust and service. Check whether the opening still reads at an oblique angle. |
| [Polis-1](https://steamcommunity.com/sharedfiles/filedetails/?id=3438948225), [Darkspot Hangar](https://steamcommunity.com/sharedfiles/filedetails/?id=3488585509) and [Rioku Labs](https://steamcommunity.com/sharedfiles/filedetails/?id=3824365708) | Perimeter lamps outline a working floor. Repeated ceiling frames lead to a brighter destination in the narrow aisle. | Draw a path of light on the threshold, the turn and the task. Switch the lamps off in the preview. Keep the route readable by shape and contrast alone. |

## Turn a reference into an edit

Look for a relationship that explains the effect in the reference. If a tip rises, what do the root thickness, changing span and gap underneath contribute? Check in a second view where available. Borrow the principle that survives the new constraints.

1. **Draw sections through the machinery.** Write a short table of longitudinal position, half-width, floor, shoulder, roof and reserved opening in cells. For a station, take one section along the route and one across the load. Locate the biggest change in each. Move one section before adding a row of smaller blocks.
2. **Build a short sample of the hardest join.** Include a flat, a slope, its corner, the matching inverted corner and the return on the other face. Place both hands next to a real window, engine or lamp. Render an oblique view and its reverse. Save the exact kinds and pose pairs. Half slopes and full slopes can face different ways under the same pose. Occupied boxes hide that mistake.
3. **Carry a line through depth.** Let one large surface meet a setback, a reveal and a smaller facing. For example, end a roof on projecting eaves, inset the glass, then bring the sill back out to meet the pier. Continue one of those edges around the corner. Use a darker value where the surface actually recedes. Resolve both ends of a band before repeating it.
4. **Give the eye a rest.** Keep one uninterrupted field beside the busiest group. Tie the group to a task, joint, power source or moving part. A repeated detail should stop or change spacing at a structural break. Try removing every second mark. Keep the quieter version if the function survives.
5. **Run a critique after each change.** At thumbnail size, read the working end without the title. At normal distance trace the load to a support. At suit height look through glass, approach a control and turn back. Record the camera, observed defect, proposed edit, protected feature and result. Keep the last passing plan. A new light angle can expose a problem but cannot count as a geometry fix.

Start [scored build review](workflows.md#review-the-build) at blockout with fresh directors. Have the Art Director challenge the visual composition and the Engineering and Gameplay Director test the working layout while major changes are cheap. Require a fresh assessment of the finished design against the brief and references. Where the intended purpose, orientation or interaction is unclear, change a physical cue and retest. Check the original defect from the matched camera and a second view, and verify that the change preserves clearances.

### Remove unintended steps

Read [the mesh outline and clay passes](render.md#separate-shape-from-paint) before the finished materials. The occupied boxes in `compare` give a fast check on size and arrangement. A flat box, a round cap and a slope can occupy exactly the same cells. Judge the edge on the mesh.

**Start at the widest point.** Mark where the outline first widens, where it holds its width and where it narrows. Mark the equivalent points in the side view. Place a change at an actual cockpit, wheel, engine or opening. If the widest and tallest sections both run from end to end, even rounded edges can leave a slab. Try moving the peak back a bay or pulling one section in. Check that the intended long straight edge, such as a dock or load bed, still works.

**Resolve the turn once.** Work in the smallest repeat that includes the start, middle and end of the slope. For a rise of one cell in two, start the next piece two cells farther along and one higher. Check the actual bounds and visible rise first. Where the run also turns sideways, use a matching shallow corner base and tip. A full-pitch corner can leave a notch. For a rolled edge, carry a round slope into a round corner. Check the join from below. A dark line that stays open against the background when the light moves is a gap.

**Mirror the surface as well as the position.** Across the boundary between cells −1 and 0, the reflection of a minimum corner `x` with posed width `w` starts at `-x-w`. Across the centre of cell 0 it starts at `1-x-w`. For an exposed face with direction `(a,b,c)`, aim its partner at `(-a,b,c)`. Use a sample to establish the local face direction for each family. Filter `gridforge.rotation.POSE` by `rotate(local, axes)` and inspect the remaining rotations for seam direction, handedness and mounts. A window and an armor slope can face opposite ways in the same pose.

These three independent builds exposed different problems. Try the corresponding edit on a new brief, then test what the edit might have broken.

| First read | Geometry to try | Proof to keep |
| --- | --- | --- |
| Three parallel bars on a fast craft | Pull the paired drives aft, sweep the wing into the fuselage and crown each engine bank with a shallow ramp. Run the long curve into a rounded end. Leave an open channel around the nozzle. | From above, check the gap starts before the cockpit. From the side, the peak belongs over the engines. Repeat exhaust, braking, power and pilot checks. |
| The racer has a curved roof but is rectangular from above | Keep the wheel envelope fixed. Pull the sill inward between the axles, flare it back into the arch, taper the splitter ends and lower the bonnet between the lamps. Join the canopy to the tail with a long descending run. | Overhead outline shows four shoulders. Low front and rear views show an unbroken rim over each tyre. Inspect both locks, intermediate travel and the view past the bonnet. |
| A ring station looks like a washer balanced on a post | Draw one octant. In bay units from the centre seam, cut the outer corner along a constant sum of the two horizontal distances. Use the same rule for the inner opening. Bevel the upper and lower courses with complementary corners, then rotate the section. Flare the lower support into the hub. Interrupt the ring at the arrival with a deep recess leading down to a pier. | The ring stays continuous from above. Its underside points to the entrance. The pier, control and return path are recognisable from player height with the door open and the lamps off. |

Save the early plan with its renders. Show the next reviewer the weakest view beside the revision using the same finish, sun, pose and angle. Ask which edge changed and what job the new shape suggests. If only the colour changed, return to the section drawing. Preserve the last passing version while checking the revised routes or mobility.

### Diagnose a weak render

| Symptom | Next edit | Check again |
| --- | --- | --- |
| Good top view, plank in profile | Move a major mass vertically. Align the break with a window, engine or load transfer. | Side, belly and berth height |
| Stripe breaks into diamonds along a sweep | Run the main plane in one colour. Move the accent to a root or a terminal cap. | Top and low grazing view |
| Stairs down the cheek or teeth along a fin | Pair corners with inverted corners at the change in section. Keep a solid trailing band and slope its end once. | Follow one continuous highlight under a second sun angle |
| Wheels dwarf the cockpit or fenders look like wings | Raise the cab, recess the glazing, shorten the outermost fender strips and turn the fender into the tank supports. | Front, profile, driver and both steering extremes under compression |
| Bridge looks like a sign on a post | Add depth along the approach with a service wing. Repeat the roof bevel at the smaller kiosk and preserve the opening between them. | End elevation, arrival and reverse route |
| Door opens onto visual clutter | Align the working face to the aperture and simplify the area around the control. | Same standing point with shut, half-open and open panels |

## Develop the chosen shape

Let the working section inform the outside. Follow a change in width or height through the adjoining faces. Does it express what happens there? Check the view from inside the transition and the space an adjacent object actually occupies. Rework the section if the design depends on a single flattering angle.

**Ships.** Check the section changes along the nose, canopy, engine shoulders and stern. Trace the underside, engine exits and docking line. Carry a bevel through neighbouring sections and check both hands in SDK views. Verify forward control, gyro authority, six clear thrust directions, loaded stopping room, fuel, energy and exhaust through the outbound and return legs. Test an obstructed service withdrawal in a copy. See [flight and travel checks](mobility.md).

**Vehicles.** Mark tyre envelopes at rest, steer and compression. Keep clearance through the arch and a gap to the deck. Check the driver's view over the nose and down at the near obstacle. A thin cabin roof, dark glazing band, protected lights and one strong bumper line can establish a face. Keep the load bed quieter. Compare loaded and empty profiles and trace where the cargo weight meets the frame.

**Stations and encounters.** Approach from the actual spawn vector. Give the player one landmark before arrival, one threshold on foot, then one focal object at the task. Break a long frontage with a deep working recess, a projecting occupied room or a real service court. For a checkpoint, pull a booth back one bay, span the lane with a beam above the swept envelope and put controls under the shelter. Check that the parked truck hides neither the entrance nor the alarm. On the way out, make the return landmark visible without turning around. Model guard sightlines, alternate routes and the blocked-door case separately.

**Interiors.** Start at eye height. Show the next action from the threshold. Give controls a standing space and power equipment a removal path. Repeat a bay spacing until a decision point interrupts it. Leave an uninterrupted patch behind a panel so its outline survives. Light the action and leave quiet surfaces beside controls. Inspect the closed and disabled cases. A cutaway cannot tell you what the doorway hides.

For rovers compare the nearest visible ground from the seated camera at rest and over the grade change. Check powered mirrored axles and sample intermediate steering under compression as well as both locks. For stations check the entrance along the actual arrival lane, including from below a pier on a low approach. Close the public door in a copy. Confirm that the public route fails there and an independent service route still works. For a docking approach, keep the alignment mark visible from the seat with the load in place at hold and contact. Check the loading side too.

## Finish the details

Build a decorative pass into the exterior and every occupied area. Give the player something specific to discover beyond the first view. Use the build's identity to decide where people spent effort, what they display, what they protect and what they leave plain.

- **On approach**, frame the arrival and give the structure a recognisable motif. Trace it around corners and resolve how it meets the ground, roof, underside or next module. Check the service side and the view on departure for unfinished expanses, exposed ends and details that no longer fit their surroundings.
- **At the threshold**, adapt that motif to a different scale or material. Look for an unexpected source in the crew's tools, trade or traditions. How might someone who works here recognise it in the joinery, the lighting or an ornament in a shared room? Keep the strongest interaction cue at the actual control.
- **Within reach**, dress each place for its particular occupants and moment. A meticulously maintained depot might have flush tool recesses with a fitted return slot for each gauge. A crew keeping an old depot alive might have a hand-built bracket holding a replacement gauge beside the outline of its predecessor. Use available pieces and label scenic substitutes. Preserve working surfaces, sightlines and maintenance clearance.

Inspect repeated bays side by side. Keep repetition that explains structure, symmetry, safety or standard equipment. Change the fittings, lighting, edges or signs of use where the job or occupants change. If a decorative assembly could move unchanged between unrelated rooms or builds, redesign it around something local. Leave quiet areas beside focal details. A minimalist finish still needs precise seams, deliberate spacing and resolved transitions.

Hide the title and inspect the weakest exterior and interior views at player height. What tells you whose place this is and what happened here? If the answer depends on the caption, paint alone or the same prop scattered everywhere, revise the geometry and dressing. Repeat the views and affected checks. Save the layout and detail choices with the sketch.

## Design the skin around the machinery

1. **Check the working sections.** Draw cuts at the narrowest passage, first deck change, service bay and docking face. Trace conveyor and maintenance space through transitions. Check the shoulder, waist, corner and underside together in clay.
2. **Separate three scales.** The silhouette carries the job at long range. At middle distance show how the shell is held together with a recessed rail, exposed truss or a band that follows the section. Close up, terminate the rail at an actual hatch, clamp, mounting pad or vent. Leave the adjacent field quiet. On a hauler the roof brow turns down around the windshield, the fenders break above the step and the paired lamps mark the limits of the cab. Remove a detail run and keep it out if both the job and the build's character read equally well.
3. **Choose surfaces by wear and use.** Compare a broad painted fairing with a dark structural setback, exposed metal at loading edges and glass with a real view behind it. If the livery uses stripes, carry them around the section and end them at a joint. Save a separate accent for an interaction or hazard. Break repetition by changing construction at the bay or load change. Check tile repeats, reflections, glow and glass from both sides with another sun angle. Record material fallbacks.
4. **Revisit the [shift plan](#plan-a-working-shift).** Check the finished skin from inside. Does a new brace block the only locker, a window frame cut across the seated view or a ceiling duct steal headroom above the stairs? Follow the route back with doors and lights in both states. Check that exterior maintenance hatches have an approach.
5. **Recheck in company.** A clear empty bay can lose its walking route when occupied. Stage the actual visitor, check the approach, stop, handoff and departure, then inspect the reverse view from the seat. A sill can hide the adapter during the last metre. Provide a visible reference or specify a spotter. Run [logistics and docking checks](engineering.md#trace-supplies-before-adding-the-shell) after every move of a hatch, floor, tank or machine.

Compare the full vehicle, `--network` and [player cameras](render.md). Replacing a real conveyor with a cosmetic pipe should leave a recognisable truck and fail the logistics check.

In a separate sightline scene, put two rows of contrasting posts outside the swept lane and a target beyond the stopping point. Verify both edges and the target through the windscreen. Repeat from the seated position under the canopy. Ask reviewers to identify the front, purpose, entry and weakest junction before the rationale. Where readings differ, change a physical cue and retest in the matched view and a second angle. Check that the edit preserves use and that another detail pass adds something readable before keeping it.

## What to return

Show the actual views and the [complete task](#prove-the-complete-task) result, including the first unverified transition. For a moving design show the simpler option, the benefit and the assembly in context. Keep the evidence concise. See the [boundary check](engineering.md#check-the-boundary-as-well-as-the-destination).

Compare actual placements with the shortlist in every area. Resolve placeholders and unexplained repetition. Explain the visual choice that mattered most and show the evidence for it. Link the references, editable model, checks and relevant renders. State catalogue coverage, unresolved assumptions and the limits of the rendering or simulation. Keep the area decisions and original alternatives with the sketch. Show the weakest view before and after, explain a fitting choice and armour trade-off, and report the operating cost. Include exact cameras, engineering report, available interactive preview and any staged builders. State the next native checks. Keep the report proportionate to the request.
