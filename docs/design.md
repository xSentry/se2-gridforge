# Design a grid that reads from a distance

Start with what the player does. Write down where they arrive, what they must recognise, where they work, what needs servicing and how they leave. Give each of those places a physical space before adding a shell. Save the original, the alternatives and the revised winner.

## Spend the first pass on shape

For a new design, write **one sentence a player could verify from an unpainted thumbnail**. For example, “A low customs bridge grips the lane between a tall inspection tower and a short open loading rack.” If the sentence would also describe a blank rectangle, specify the profile or the gap that identifies it.

1. **Fix the common brief.** List the payload, crew, envelope in metres and cells, facing, terrain contact, moving parts, exhaust, working doors, routes and row references that must survive. Mark the hero view and the least flattering view. Keep the same constraints for each option.
2. **Study the references at three distances.** From far away, trace the outline, largest empty shape and where the width or height changes. At mid distance, trace one structural line from support to load, its break and its end. Up close, find what the brightest mark actually tells the player. Record a transferable observation and a different way to apply it. Use original layouts. Avoid tracing another builder's placements or livery.
3. **Block out three different answers.** Try a different arrangement of the large masses in each. Move the load above the drive, between two drives, then behind a narrow cab. Keep the required equipment. Use real catalogue keys and connected, editable plans even for roughs. For a constrained edit, compare the original with the smallest meaningful revision. Preserve locked features.
4. **Read the images before the numbers.** Run `gridforge compare a.json b.json c.json --output local/choices.png`. Cover the two colour columns. Which way does each face? Where does the player enter? Which part carries the load? Where does daylight pass through? Read the top and side together. A fork that only works from above may look like a plank from the runway. When all three outlines match, change the massing or explain the fixed envelope. Compare a parked vehicle by itself with `--root`.
5. **Choose and revise.** Name the winning feature, the trade-off and the weakest view. Change one large decision to improve that view. Preserve the winning feature. Inspect again with the same cameras, payload and checks. Keep the simpler version if the extra geometry disappears in normal play.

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

**Finish.** Give the hull a broad quiet field, recesses a darker value and the accent a job. Follow the seam around a corner and end at a joint. Group vents, fasteners, status lights and warning marks at a functional interface. Change surface depth before adding another paint. Look at the back, belly, roof, supports and hand-off between modules. Remove a detail cluster. If orientation and function read as well without it, keep that space calm. A clean civilian vehicle and a battered refinery should have different levels of exposed machinery.

## Run the studies

With the catalogue configured, use a fresh directory per run. In a managed project, use `.gridforge/venv/Scripts/python.exe` and `.gridforge/examples/` for the generators, passing `--catalog <file>` explicitly. Use the wrapper for GridForge commands. Keep generated images local.

```powershell
python examples/dart.py local/dart.json
python examples/marmot.py local/trucks
python examples/beacon.py local/stations
gridforge render local/dart.json --look -0.5 6 6 -0.5 4 -20 --output local/pilot
gridforge render local/trucks/Marmot.json --steer 20 --compression 1 --output local/turn
gridforge render local/stations/Meridian.json --look 1 6 0 20 5 0 --door-open 1 --output local/kiosk
```

- **Dart** carries nine jets, three batteries, a cockpit, gyros and a belly locker. The first wing looked clean from above but the cheek had steps. In [the generator](../examples/dart.py), each two-cell rise or outward step moves the cheek two cells aft along `z = x + y - 3`. Opposite corners close the return. Wing stripes broke up at the diagonal, so red moved to the fin caps, roots and spine. Check the lateral plume slots from below before widening a fin.
- **Marmot** compares a vertical tank, a raised cab and a low saddle in `tenders.png`. [The final tender](../examples/marmot.py) keeps the raised seat, binds the tank with two hoops and runs a real trunk under the raised tank with a branch to the ice converter. The wider step reached a tyre at 20° steering and one cell of compression. The revised step gives up tread area to keep both locks clear. Inspect `wheel_contacts` and the rear coupling.
- **Meridian** develops the off-centre Boom in `beacons.png`. The bridge left a good front opening but almost vanished from the side. [The revised exchange](../examples/beacon.py) puts utility rooms along the crossing and a small roof over the public stop. The price is extra depth. Try `--look 0 6 -58 12 9 -3` on arrival. Close the kiosk in both the image and a copy of the route scenario. The public task should fail while the battery stays accessible. The gallery needs a separate crew access design.

Use the final Marmot for service checks. Its three earlier proportions are silhouette exercises without complete networks. The courier studies use two connected holds with a battery underneath. Run [mobility checks and negative cases](mobility.md) for Dart and Marmot. Inspect [render states](render.md) and [route checks](engineering.md) separately. Keep the exact mass, speed, lighting and poses with the review.

## Worked review

With the catalogue configured, run `python examples/courier.py local/studies` in the checkout. Open `couriers.png`. All four plans keep the same cockpit, battery, aft cargo target and suit clearances.

| Row | Decision |
| --- | --- |
| 01 Sleeve | Repeated section and a stripe. The profile gives little clue about the work end. Keep as the control. |
| 02 Stack | The tall stern leaves a narrow beam. Attractive for tight berths, expensive in vertical clearance. |
| 03 Yoke | Twin drives bracket the work end. The gap reads best from above. The side stays flat. |
| 04 Swift | Keep the fork. Drop the keel, slope the nose and lift the fins so the side points forwards. Check whether the extra height and length fit the berth. Look for an uninterrupted cargo approach from aft. |

Use the [SDK renderer](render.md) to compare Yoke and Swift at the same angles. The cockpit profile, bevels and hatch only become evident with the meshes. Inspect the winner with `--mounts` and an appropriate cut. Add a temporary obstruction inside the approach and confirm the clearance check catches it. The example is a shape study for an EVA loader. It has no demonstrated flight, braking, docking, power budget or native interaction.

## Design the skin around the machinery

1. **Lay out the working section first.** Draw a cross-section at the narrowest passage, largest machinery bay, first deck change and docking face. Reserve the conveyor spine and an access side before drawing the envelope. Give each change of section space for a transition. A run of identical round blocks can still have a rectangular plan. Pull the ends in at different stations, rotate the shoulder down into the waist, then close the join with a corner and its inverse. Check it from above and below in clay.
2. **Separate three scales.** The silhouette carries the job at long range. At middle distance show how the shell is held together with a recessed rail, exposed truss or a band that follows the section. Close up, terminate the rail at an actual hatch, clamp, mounting pad or vent. Leave the adjacent field quiet. In the hauler the roof brow turns down around the windshield, the fenders break above the step and the paired lamps mark the limits of the cab. Remove one detail run and keep it out if the job is equally legible.
3. **Choose surfaces by wear and use.** Compare a broad painted fairing with a dark structural setback, exposed metal at loading edges and glass with a real view behind it. Carry one stripe around the section and end it at a joint. Save a separate accent for an interaction or hazard. Break repetition by changing construction at the bay or load change. Check tile repeats, reflections, glow and glass from both sides with another sun angle. Record material fallbacks.
4. **Furnish an actual shift.** Walk from a lit entrance to a control or counter, then from stock to the bench, rest area and exit. Give each room a working face, task light, reachable stores and somewhere to put something down. Offset the chairs from the aisle. Turn a bunk away from the work light. Give the galley a counter and a window seat. Use overhead services to lead to the next room. Distinguish dressings from usable terminals. A rear maintenance hatch needs its own approach. Check the floor, sightline and return journey with doors and lights in both states.
5. **Recheck in company.** A clear empty bay can lose its walking route when occupied. Stage the actual visitor, check the approach, stop, handoff and departure, then inspect the reverse view from the seat. A sill can hide the adapter during the last metre. Provide a visible reference or specify a spotter. Run [logistics and docking checks](engineering.md#trace-supplies-before-adding-the-shell) after every move of a hatch, floor, tank or machine.

Use [Brindle](../examples/brindle.py) with and without `--rack` to practise a complete handoff. Compare the full vehicle, `--network` and [player cameras](render.md). Replacing a real conveyor with a cosmetic pipe should leave a recognisable truck and fail the logistics check.

## What to return

Show the alternatives, the chosen revision and the weakest view before and after. Give one visual reason for each decision, the operating cost of the change and any remaining risk. Include the editable plan, engineering report, exact cameras and SDK fallback notes. Keep the final native checklist short and specific to the design.
