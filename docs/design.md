# Design a grid from the inside out

Start with what the player does. Write down where they arrive, what they must recognise, where they work, what needs servicing and how they leave. Give each of those places a physical space before adding a shell. Save the original, the alternatives and the revised winner.

## First build inspection

Apply this inspection to every new design, redesign and detail pass, from a single seat to a multi-deck station. Keep the scope of a refit. For concepts use available local data without setup, give the reasoning in chat and label unbuilt tests as proposed.

### Find relevant Workshop builds

Before sketching the shell, search the public **Space Engineers 2** Workshop automatically. Use generic terms for the job and scale. Keep private project names, files and prompts out of searches.

1. Replace `rover` in both searches with a URL-encoded role. Check [Total Unique Subscribers](https://steamcommunity.com/workshop/browse/?appid=1133870&searchtext=rover&browsesort=totaluniquesubscribers) for reach and [Top Rated All Time](https://steamcommunity.com/workshop/browse/?appid=1133870&searchtext=rover&browsesort=toprated) for community ratings. Report the actual sort. Neither measures downloads or proves the build works.
2. Work down each list to the highest relevant blueprints. Open item pages, verify the game and inspect public images. Skip unrelated mods, collections and mismatched roles. If matches are sparse, try a synonym or search for the key task separately. Aim for two distinct builds from different creators. Record title, creator, item link, sort and what you could actually see. Respect offline or no-web requests. If access, images or matches are missing, say so and continue from the brief. The [older studies](#workshop-observations-and-original-exercises) are examples only.
3. Extract a general idea from each, such as keeping the coupling visible from the seat or interrupting a long hull at a service bay. Close the references. Lay out your own sections from payload, crew, access and equipment. Never subscribe, download or import for inspiration. Never reproduce a distinctive outline, arrangement, livery or block sequence. Compare the result against the references before delivery. If it reads as a repaint or scaled copy, change the massing and interfaces and inspect again.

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

- **Shape.** Build two versions of the hardest join around the same equipment. Compare a short slope with a longer or half slope. Try a corner and its inverse where the plane turns. Check both hands, the return underneath, actual mount faces and the mesh in grazing light. A smoother brow loses if it hides the hitch from the driver.
- **Armour.** Compare available light and heavy variants by zone. Try light fairings where acceleration or range matters and local heavy protection around exposed machinery or a threatened approach. Use actual prefab keys and check mass from available definitions. Keep a single grade when justified. Record any unverified protection assumptions. Recheck loaded handling, braking, lift or support as applicable. Paint cannot change the grade.
- **Scale.** On a compact tug, fit the coupling, guard and recessed work light together. Check the beam, sightline and removal path with the guard installed. On a carrier, test each distinct deck and bay type, then inspect the first, middle and last repeats and every transition. Look for an inaccessible service face at a bulkhead or a bevel cut short at the hangar. Reuse a proven section only where the job and clearance still match.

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

For a level two-axle vehicle, let L be the wheelbase, x the centre of mass distance aft of the front contact and h its height above the road. At deceleration a the simple rigid-body rear load fraction is `(x - h * a / g) / L`. Use a consistent axis and metres. For a tandem group, state the assumed support centre and test both limiting contact positions. If the rear unloads, revisit the layout before quoting an ideal stop distance. A positive estimate leaves suspension, slopes, wheel forces and handling to native checks.

### Before showing the first model

1. Hide the title. At road distance name the job, direction and likely owner from shape, construction and carried equipment. Check the closest lookalike. An accidental tug, toy face or generic box needs a geometry change.
2. Place the six unwarped views beside the design reference. Explain where operator height, rims, clearances or payload justify departures. Avoid pixel matching. Test the weakest view in raw SDK materials, clay and silhouette. A studio image may illustrate the result after this check.
3. At suit height find the first grip, control and work target. Trace a credible visit and return. Look for surface detail on the rear, top and underside as carefully as on the front. Repeat with lights off and inspect the driver’s blind areas at both corners.
4. For a blueprint, reimport and compare the actual kinds, positions, poses, paint, inventories, groups and actions. Break a required path in a private copy and verify the check notices. Distinguish a cosmetic fitting, an authored device, a successful offline check and an observed game action. Honour project-specific independent reviews and preserve their first impressions.

## Plan a working shift

Start with the busiest ordinary day. Who arrives while another crew is asleep? What comes in full and leaves empty? Where does a mechanic stand while the line runs? Infer a practical answer from the mission, site, duration and size. Record assumptions beside the plan. For an abandoned site, work out its former routine first, then interrupt it where the story requires.

### Fit people and work to the available space

Keep a small table or sketch per deck. Give each space a location, peak occupancy, neighbours, actual contents and clear floor area in cells. Include wall thickness, floor depth, headroom and the space behind equipment. Count people at shift change, visitors waiting and equipment being serviced. Size the room by placing its largest object, the operator, the open door and a passing route together. Test one furnished bay before repeating it.

| Brief | How the layout changes |
| --- | --- |
| Short sortie, rover or unattended relay | Concentrate detail at the seat or service hatch. Give the operator a step, handhold, sightline, reachable controls, secured tools, light and access to charge or refuel. Put the cargo face on the unloading side. Leave overnight facilities at home. |
| Small liveaboard or remote post | Combine mess, briefing and off-duty space around a folding or shared work surface. Screen the bunk from the entrance and work lights. Put personal kit, washing and provisions within a few steps. Keep dirty repairs out of food prep. |
| Permanent base, long-haul ship or staffed station | Allocate quiet quarters, hygiene, catering, common space, watch stations, administration, medical support, stores and engineering by crew and duty. Give visitors a route to their destination without entering quarters or machinery rooms. Add specialist rooms for the work actually done. |
| Large, busy or multi-deck facility | Group cabins around local washrooms and a shared lounge. Distribute tool stores, aid points and controls near remote work areas. Align landings, shafts and service risers across decks. Provide a second way out of vulnerable occupied wings where possible. Scale large unmanned holds by handling and inspection needs even with a tiny crew. |

Draw the crew journey, freight journey and repair journey over the same plan. Mark crossings, door queues, turning space and the narrowest return path. Move a doorway or turn a machine before widening the whole building. In a tight craft, schedule loading and boarding separately if they share a ramp. In a busy depot, give them separate lanes. Keep clear space for staging, manoeuvring, future expansion or a view when it serves a purpose.

For example, the default [route](engineering.md#model-the-task) body occupies 3 × 8 × 3 cells. Two people passing abreast need at least six clear cells across even before allowing elbow room. A four-cell doorway can pass one at a time. Try a wider landing outside it and recess the locker that snagged the queue. Use the actual suit and load envelopes when known. A single successful path leaves simultaneous traffic untested. For competing shifts on a level deck, [rehearse the crossing](npc.md) with both actors.

### Furnish the action at player height

Use the rows that fit the brief. Place the objects in the build. A room name on a plan does little for the player standing inside. Use actual catalogue blocks and inspect their posed meshes. Where a fixture is unavailable, suggest its shape with supported pieces, preserve the use space and identify scenic substitutes. Never count them toward working capacity.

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

1. **Size the cargo room.** List incoming lots, consumables, spares, work in progress, finished stock, returns and waste. Find the largest simultaneous inventory between collections, including a delayed pickup where plausible. Check container mass, volume, stack and item limits where known. Leave room to unload the next batch. Carry the loaded mass into vehicle checks. Keep fast-moving stock near the handoff and secure hazardous stores away from living traffic. For whole craft, pallets and oversized parts, trace the physical handling route through the smallest opening and around the tightest turn. Only count compatible inventory items as conveyor freight.
2. **Choose the work done here.** A transfer depot may only need storage and dispatch. For manufacturing, choose a real product and work backwards through installed recipes to raw inputs. Compare required batches per shift with machine rates and processing time. Size parallel machines and buffers around the slowest step. Place the operator, queue controls, input staging, output collection and reject bins along that sequence. State any assumed rates or off-site steps.
3. **Route real ports.** Start with the hardest turn from the loading face. Use matching opposing ports directly for a compact pair. For multiple bays, run a full-size conveyor along a service wall or under a removable deck with accessible junctions. Reserve vertical runs before stairs and doors. Branch to stores, tools, machines, reactors, refill points, weapons and other supported consumers as fitted. Only conveyors, cargo and supported connector interiors relay paths. A narrow branch cannot pass full-size goods. Check [supply paths](engineering.md#trace-supplies-before-adding-the-shell) even for a small craft. A connected graph alone leaves rates, filters and live transfer open.
4. **Separate gas needs.** Trace ice delivery to the O2/H2 generator and compatible branches to oxygen and hydrogen tanks, suit or medical refill points and hydrogen propulsion as required. Budget starting fill, consumption over time, peak flow, conversion power and return reserve for each gas. Locate external refill access clear of hot exhaust and traffic. Record any manual supply and unmodelled crew demand. Never assume a docked visitor supplies a missing network.
5. **Choose supply for the site.** Compare simultaneous peak demand with available generation plus battery discharge. Compare the energy deficit over the longest shortfall with usable stored energy above the restart reserve. A short-range tug can return to charge if the turnaround works. Check solar orientation, shading by parked craft and eclipse. Allow wind only on stationary roots with air, exposure and clearance. For sustained loads that justify a reactor, budget compatible fuel and its delivery. Check how long it takes to recharge before the next shift using [operating profiles](operations.md). The estimate credits only renewable surplus for battery charging.
6. **Give the operator control.** Decide what runs during normal duty, peak work, standby and recovery. Group lights by area and separate essential services from loads that can wait. Put a local stop by the machine and status where the decision happens. Use meaningful equipment names, terminal groups and supported toolbar actions when configuring a blueprint. Check the saved targets. Distinguish a proposed shutdown sequence from controls the player can actually use.

### Connect the building to its surroundings

- **Surface sites.** Follow the grade from road to ramp to sill. Carry heavy bays down to foundations. Keep landing exhaust, reversing trucks, entrances, antennas and generators out of each other's way. Give a roof installation a repair approach. Show where the next module could attach without leaving a dead conveyor.
- **Ships and orbital stations.** Define local up, gravity assumptions and the transition from docking to interior travel. Provide orientation cues and handholds through weightless sections, and secure loose kit. Compare full and empty load distribution. Trace how docking loads, tanks and engines meet the frame. Aim windows from actual seats. Align exterior access covers with equipment behind them.
- **Habitable volumes.** Trace the boundary around each occupied zone, including deck penetrations, glazing, hangar doors and utility runs. Plan air supply, circulation, isolation and emergency suit access where the environment calls for them. Give heat-producing machinery a plausible cooling path. Check available definitions before claiming simulated functions. A sealed-looking room, vent detail or closed-door render cannot establish pressure or cooling.
- **Failures.** Trace a blackout from a dark workstation to an exit and the restart controls. Block the main passage or lose a supply branch in a copy. If claiming redundancy, check that the alternative avoids the same failed junction, doorway or room. Identify what can shut down first, what must stay supplied and how the crew restores service. Separate design intent from configured actions and tested behaviour.

### Try the plan against a real day

For **a one-seat yard tug**, start at the coupler and work back to the pilot's eye. Keep an alignment mark visible over the load. Fit a small store against compatible ports, protect the battery behind a service cover and light the handoff. Give the pilot a grip and a place to secure the inspection kit. Test the loaded stop, the empty return and a missed charging slot. If a trim piece blocks the only way to reach the coupler, reshape it.

For **six resident miners in two crews of three**, allow six berths and lockers. Three mess seats work with staggered meals. A shared briefing over breakfast needs six places. Let the returning crew shed gear by the rover bay while the next crew collects tools. Put dispatch overlooking the apron, a washroom between changing and quarters, and the galley beside the mess. Take ore directly from the unloading face to bulk storage along the workshop wall. If the base exports ore, use the saved refinery space for staging and repairs. If it makes parts, fit the processing chain, reserve outgoing capacity and rerun the power cycle with both crews present.

For **a large orbital repair station**, follow a visitor to reception, a damaged module to inspection and a technician from spares to the far side of the occupied berth. Give dispatch sight of both traffic and the transfer floor. If the shortest repair route crosses the waiting area, move the parts store or add a service connection. Try the same job with the main lift unavailable. Review each landing separately when the route model cannot represent the transition. A second lift behind the same blocked door leaves the crew stranded.

## Choose a footprint that fits the brief

Start with the identity in the brief, including any faction, reference or established local style. If it is implicit, infer what the occupants value and what the site makes difficult. For a sparse brief, choose a plausible working premise and label it as an assumption. Translate it into decisions a player can see at a distance and touch up close. Treat this guide's examples as exercises. Derive fresh forms and motifs from the current brief instead of copying the examples into the build.

Sketch the occupied areas and the empty space between them. For a base, draw the foundation edges, outdoor work, entrances and paths between buildings. Include the site as a whole and each new structure within it. For a craft, draw the hull around the load, crew, propulsion and openings. Check the actual deck plan when a roof or common landing pad hides the layout from above.

Similar or identical footprints can be the best choice. Two ice depots might use the same unloading bay so drivers can line up from the same seat markers at either site. Keep that arrangement where it works. If one depot now sorts loads by grade, try separate docks around a central stockpile and compare the truck routes. A shorter queue might justify the extra space.

When a familiar layout comes to mind, ask which part of this brief led you there. A glance at recent designs can reveal habits such as putting every entrance in the centre or routing every job through the same hall. If convenience is driving the choice, sketch an alternative around the most demanding task. Judge it by access, fit and character. Keep the familiar solution if it works best. There is no need to change a shape or add decoration just to make it different.

## Compare shapes that fit the work

For a new design, write **one sentence a player could verify from an unpainted thumbnail**. For example, “A low customs bridge grips the lane between a tall inspection tower and a short open loading rack.” If the sentence would also describe a blank rectangle, specify the profile or the gap that identifies it.

1. **Fix the common brief.** List the payload, crew, envelope in metres and cells, facing, terrain contact, moving parts, exhaust, working doors, routes and row references that must survive. Mark the hero view and the least flattering view. Keep the same constraints for each option.
2. **Study the references at three distances.** From far away, trace the outline, largest empty shape and where the width or height changes. At mid distance, trace one structural line from support to load, its break and its end. Up close, find what the brightest mark actually tells the player. Record a transferable observation and a different way to apply it. Use original layouts. Avoid tracing another builder's placements or livery.
3. **Explore the choices that matter.** For an open brief, block out three answers. They can share a footprint while exploring different sightlines, deck arrangements or ways to carry a load. Use real catalogue keys and connected, editable plans even for roughs. For a standard build or constrained edit, preserve fixed features and focus on the decisions still open.
4. **Read the images before the numbers.** For three options, run `gridforge compare a.json b.json c.json --output local/choices.png`. Cover the two colour columns. Which way does each face? Where does the player enter? Which part carries the load? Where does daylight pass through? Read the top and side together. A fork that only works from above may look like a plank from the runway. A `same_silhouette_as` match simply means two outlines coincide in that view. Compare a parked vehicle by itself with `--root`.
5. **Choose and revise.** Name the winning feature, the trade-off and the weakest view. Improve that view within the brief. Preserve the winning feature. Inspect again with the same cameras, payload and checks. Keep the simpler version if the extra geometry disappears in normal play.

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
| [P.U.P. Scout One](https://steamcommunity.com/sharedfiles/filedetails/?id=3767882563) and [CV-11](https://steamcommunity.com/sharedfiles/filedetails/?id=3763396898) | The roof, dark windscreen and lower lamp band run across the cab. The body steps back above the wheels. | Cover the cargo area. Can you still read the face at tyre height? Look out from the seat before extending the visor. Shorten it if it hides the approach. |
| [Rebar](https://steamcommunity.com/sharedfiles/filedetails/?id=3763508197) and [TOAD](https://steamcommunity.com/sharedfiles/filedetails/?id=3651167222) | A continuous painted lip groups several smaller mechanical parts. The outer profile stays simple across a dense undercarriage. | Fit a strip above a wheel bank or landing gear. Terminate it against a brace, cut it at moving joints and inspect from below. |
| [VTOL Shuttle](https://steamcommunity.com/sharedfiles/filedetails/?id=3759515974) | Two large round openings interrupt a compact shell. The small illuminated equipment is gathered on a lower ledge. | Cut machinery into a shoulder. Leave room for thrust and service. Check whether the opening still reads at an oblique angle. |
| [Polis-1](https://steamcommunity.com/sharedfiles/filedetails/?id=3438948225), [Darkspot Hangar](https://steamcommunity.com/sharedfiles/filedetails/?id=3488585509) and [Rioku Labs](https://steamcommunity.com/sharedfiles/filedetails/?id=3824365708) | Perimeter lamps outline a working floor. Repeated ceiling frames lead to a brighter destination in the narrow aisle. | Draw a path of light on the threshold, the turn and the task. Switch the lamps off in the preview. Keep the route readable by shape and contrast alone. |

## Turn a reference into an edit

Take notes before opening the block catalogue. Pick one formal relationship and a different reference for the working interface. Describe each in the player's language. “The wing ends turn up above a flat centre” can be tested from the front. “Sleek” gives the builder no way to detect a miss. Preserve the differences between a clean passenger car and an exposed industrial machine.

1. **Draw sections through the machinery.** Write a short table of longitudinal position, half-width, floor, shoulder, roof and reserved opening in cells. For a station, take one section along the route and one across the load. Locate the biggest change in each. Move one section before adding a row of smaller blocks.
2. **Build a short sample of the hardest join.** Include a flat, a slope, its corner, the matching inverted corner and the return on the other face. Place both hands next to a real window, engine or lamp. Render an oblique view and its reverse. Save the exact kinds and pose pairs. Half slopes and full slopes can face different ways under the same pose. Occupied boxes hide that mistake.
3. **Carry a line through depth.** Let one large surface meet a setback, a reveal and a smaller facing. For example, end a roof on projecting eaves, inset the glass, then bring the sill back out to meet the pier. Continue one of those edges around the corner. Use a darker value where the surface actually recedes. Resolve both ends of a band before repeating it.
4. **Give the eye a rest.** Keep one uninterrupted field beside the busiest group. Tie the group to a task, joint, power source or moving part. A repeated detail should stop or change spacing at a structural break. Try removing every second mark. Keep the quieter version if the function survives.
5. **Run a critique after each change.** At thumbnail size, read the working end without the title. At normal distance trace the load to a support. At player height look through glass, approach a control and turn back. In a separate test scene, put two rows of contrasting posts outside the swept lane and a target beyond the stopping point. Verify you can see both edges and the target through the windscreen. An empty sky is a poor sightline test. Record the camera, observed defect, proposed edit, protected feature and result. Keep the last passing plan. A new light angle can expose a problem but cannot count as a geometry fix.

When a separate reviewer is available, show the images before the rationale. Ask them to identify the front, purpose, entry and weakest junction. If the readings differ, change a physical cue and retest. End when the previous defect is resolved in both the matched camera and a second view, clearances survive and a second detail pass adds no readable information. State unresolved observations.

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
| Wheels dwarf the cockpit or fenders look like wings | Raise the cab, recess the glazing, shorten the outermost fender strips and turn the fender into the tank supports. | Front, driver and both steering extremes under compression |
| Bridge looks like a sign on a post | Add depth along the approach with a service wing. Repeat the roof bevel at the smaller kiosk and preserve the opening between them. | End elevation, arrival and reverse route |
| Door opens onto visual clutter | Align the working face to the aperture and simplify the area around the control. | Same standing point with shut, half-open and open panels |

## Develop the chosen shape

**Ships.** Sketch widths and heights at the nose, canopy, payload, engine shoulder and stern in cells. For a sample low courier, try widths of 4, 10, 14, 26 and 18. Place the actual cockpit and largest machinery first. Trace the underside, engine exit and docking line. Carry a single bevel through adjacent sections with compatible slope, corner and transition blocks. Verify handedness in SDK images from both sides. A full flight brief also needs control authority, all required thrust directions, energy or fuel, loaded mass, landing and exhaust allowances. Keep unverified capabilities explicit.

**Vehicles.** Mark tyre envelopes at rest, steer and compression. Keep clearance through the arch and a gap to the deck. Check the driver's view over the nose and down at the near obstacle. A thin cabin roof, dark glazing band, protected lights and one strong bumper line can establish a face. Keep the load bed quieter. Compare loaded and empty profiles and trace where the cargo weight meets the frame.

**Stations and encounters.** Approach from the actual spawn vector. Give the player one landmark before arrival, one threshold on foot, then one focal object at the task. Break a long frontage with a deep working recess, a projecting occupied room or a real service court. For a checkpoint, pull a booth back one bay, span the lane with a beam above the swept envelope and put controls under the shelter. Check that the parked truck hides neither the entrance nor the alarm. On the way out, make the return landmark visible without turning around. Model guard sightlines, alternate routes and the blocked-door case separately.

**Interiors.** Start at eye height. Show the next action from the threshold. Give controls a standing space and power equipment a removal path. Repeat a bay spacing until a decision point interrupts it. Leave an uninterrupted patch behind a panel so its outline survives. Place light at the action, not in every available socket. Inspect the closed and disabled cases. A cutaway cannot tell you what the doorway hides.

## Finish the details

Build a decorative pass into the exterior and every occupied area. Give the player something specific to discover beyond the first view. Use the build's identity to decide where people spent effort, what they display, what they protect and what they leave plain.

- **On approach**, frame the arrival and give the structure a recognisable motif. Trace it around corners and resolve how it meets the ground, roof, underside or next module. Check the service side and the view on departure for unfinished expanses, exposed ends and details that no longer fit their surroundings.
- **At the threshold**, adapt that motif to a different scale or material. Look for an unexpected source in the crew's tools, trade or traditions. How might someone who works here recognise it in the joinery, the lighting or an ornament in a shared room? Keep the strongest interaction cue at the actual control.
- **Within reach**, dress each place for its particular occupants and moment. A meticulously maintained depot might have flush tool recesses with a fitted return slot for each gauge. A crew keeping an old depot alive might have a hand-built bracket holding a replacement gauge beside the outline of its predecessor. Use available pieces and label scenic substitutes. Preserve working surfaces, sightlines and maintenance clearance.

Inspect repeated bays side by side. Keep repetition that explains structure, symmetry, safety or standard equipment. Change the fittings, lighting, edges or signs of use where the job or occupants change. If a decorative assembly could move unchanged between unrelated rooms or builds, redesign it around something local. Leave quiet areas beside focal details. A minimalist finish still needs precise seams, deliberate spacing and resolved transitions.

Hide the title and inspect the weakest exterior and interior views at player height. What tells you whose place this is and what happened here? If the answer depends on the caption, paint alone or the same prop scattered everywhere, revise the geometry and dressing. Repeat the views and affected checks. Save the layout and detail choices with the sketch.

## Design the skin around the machinery

1. **Lay out the working section first.** Draw a cross-section at the narrowest passage, largest machinery bay, first deck change and docking face. Reserve the conveyor spine and an access side before drawing the envelope. Give each change of section space for a transition. A run of identical round blocks can still have a rectangular plan. Pull the ends in at different stations, rotate the shoulder down into the waist, then close the join with a corner and its inverse. Check it from above and below in clay.
2. **Separate three scales.** The silhouette carries the job at long range. At middle distance show how the shell is held together with a recessed rail, exposed truss or a band that follows the section. Close up, terminate the rail at an actual hatch, clamp, mounting pad or vent. Leave the adjacent field quiet. In the hauler the roof brow turns down around the windshield, the fenders break above the step and the paired lamps mark the limits of the cab. Remove a detail run and keep it out if both the job and the build's character read equally well.
3. **Choose surfaces by wear and use.** Compare a broad painted fairing with a dark structural setback, exposed metal at loading edges and glass with a real view behind it. If the livery uses stripes, carry them around the section and end them at a joint. Save a separate accent for an interaction or hazard. Break repetition by changing construction at the bay or load change. Check tile repeats, reflections, glow and glass from both sides with another sun angle. Record material fallbacks.
4. **Revisit the [shift plan](#plan-a-working-shift).** Check the finished skin from inside. Does a new brace block the only locker, a window frame cut across the seated view or a ceiling duct steal headroom above the stairs? Follow the route back with doors and lights in both states. Check that exterior maintenance hatches have an approach.
5. **Recheck in company.** A clear empty bay can lose its walking route when occupied. Stage the actual visitor, check the approach, stop, handoff and departure, then inspect the reverse view from the seat. A sill can hide the adapter during the last metre. Provide a visible reference or specify a spotter. Run [logistics and docking checks](engineering.md#trace-supplies-before-adding-the-shell) after every move of a hatch, floor, tank or machine.

Compare the full vehicle, `--network` and [player cameras](render.md). Replacing a real conveyor with a cosmetic pipe should leave a recognisable truck and fail the logistics check.

## What to return

Compare placed keys against the shortlist in every distinct area. Revisit any placeholder or unexplained repetition. Save the area notes with the sketch. Summarise the Workshop links and original departures, catalogue coverage, a shape or fitting decision and the armour trade-off. Identify checks still pending.

Show the alternatives, the chosen revision and the weakest view before and after. Give one visual reason for each decision, the operating cost of the change and any remaining risk. Include the editable plan, engineering report, exact cameras and SDK fallback notes. Keep the final native checklist short and specific to the design.
