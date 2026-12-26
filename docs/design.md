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

## Develop the chosen shape

**Ships.** Sketch widths and heights at the nose, canopy, payload, engine shoulder and stern in cells. For a sample low courier, try widths of 4, 10, 14, 26 and 18. Place the actual cockpit and largest machinery first. Trace the underside, engine exit and docking line. Carry a single bevel through adjacent sections with compatible slope, corner and transition blocks. Verify handedness in SDK images from both sides. A full flight brief also needs control authority, all required thrust directions, energy or fuel, loaded mass, landing and exhaust allowances. Keep unverified capabilities explicit.

**Vehicles.** Mark tyre envelopes at rest, steer and compression. Keep clearance through the arch and a gap to the deck. Check the driver's view over the nose and down at the near obstacle. A thin cabin roof, dark glazing band, protected lights and one strong bumper line can establish a face. Keep the load bed quieter. Compare loaded and empty profiles and trace where the cargo weight meets the frame.

**Stations and encounters.** Approach from the actual spawn vector. Give the player one landmark before arrival, one threshold on foot, then one focal object at the task. Break a long frontage with a deep working recess, a projecting occupied room or a real service court. For a checkpoint, pull a booth back one bay, span the lane with a beam above the swept envelope and put controls under the shelter. Check that the parked truck hides neither the entrance nor the alarm. On the way out, make the return landmark visible without turning around. Model guard sightlines, alternate routes and the blocked-door case separately.

**Interiors.** Start at eye height. Show the next action from the threshold. Give controls a standing space and power equipment a removal path. Repeat a bay spacing until a decision point interrupts it. Leave an uninterrupted patch behind a panel so its outline survives. Place light at the action, not in every available socket. Inspect the closed and disabled cases. A cutaway cannot tell you what the doorway hides.

**Finish.** Give the hull a broad quiet field, recesses a darker value and the accent a job. Follow the seam around a corner and end at a joint. Group vents, fasteners, status lights and warning marks at a functional interface. Change surface depth before adding another paint. Look at the back, belly, roof, supports and hand-off between modules. Remove a detail cluster. If orientation and function read as well without it, keep that space calm. A clean civilian vehicle and a battered refinery should have different levels of exposed machinery.

## Worked review

With the catalogue configured, run `python examples/courier.py local/studies` in the checkout. Open `couriers.png`. All four plans keep the same cockpit, battery, aft cargo target and suit clearances.

| Row | Decision |
| --- | --- |
| 01 Sleeve | Repeated section and a stripe. The profile gives little clue about the work end. Keep as the control. |
| 02 Stack | The tall stern leaves a narrow beam. Attractive for tight berths, expensive in vertical clearance. |
| 03 Yoke | Twin drives bracket the work end. The gap reads best from above. The side stays flat. |
| 04 Swift | Keep the fork. Drop the keel, slope the nose and lift the fins so the side points forwards. Check whether the extra height and length fit the berth. Look for an uninterrupted cargo approach from aft. |

Use the [SDK renderer](render.md) to compare Yoke and Swift at the same angles. The cockpit profile, bevels and hatch only become evident with the meshes. Inspect the winner with `--mounts` and an appropriate cut. Add a temporary obstruction inside the approach and confirm the clearance check catches it. The example is a shape study for an EVA loader. It has no demonstrated flight, braking, docking, power budget or native interaction.

## What to return

Show the alternatives, the chosen revision and the weakest view before and after. Give one visual reason for each decision, the operating cost of the change and any remaining risk. Include the editable plan, engineering report, exact cameras and SDK fallback notes. Keep the final native checklist short and specific to the design.
