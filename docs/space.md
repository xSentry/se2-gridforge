# Design the space people experience

Use this wherever someone approaches, moves through or works around a build. A small object can change the character and usability of the space beside it.

## Design the empty volume

Sketch the space a person experiences as if it were the solid object. What narrows, what opens, and where does the eye come to rest? A high opening can mark a shared destination. A lower edge can make a nearby working position feel sheltered. A long view through a gap can connect two areas even when the route between them turns. Keep the actual body, equipment and traffic clearances in the sketch.

Think of a route as a sequence of discoveries. A confined approach can make the space beyond it feel expansive. A partial glimpse can give someone a reason to turn. A direct, evenly lit route may serve repetitive work better. Let the desired experience determine the contrast. Reserve [working space](design.md#plan-a-working-shift) while shaping the outside.

## Help people build a mental map

A path tells people where movement is easy. An edge tells them where an area ends. A district has an identity people can recognize on returning. A node is a place where routes meet and a decision is needed. A landmark lets someone orient themselves from elsewhere. These are ways to understand a place, never a list of things to add.

At an uncertain turn, put the camera just before the decision. Can the player already see the opening, the activity beyond it or a landmark that gives a bearing? A beautifully framed destination revealed only after the turn comes too late. Check the return view. A landmark hidden behind the player may need a second glimpse from a different side. Recheck with the usual people or equipment in the way.

## Build rhythm into the grid

Think of a module as an agreement about where adjacent pieces meet. Keep that agreement stable and let the visible geometry vary. Decide which lines must continue through the joint, which surfaces sit back and which spaces must remain empty. A level walking surface might carry through a deep change of wall thickness. A small removable cover might share its neighbors' mounting plane while standing proud of their skin.

### Set the interval from use

Choose the repeating distance from the activity and the real dimensions of the parts. Look for useful multiples. A narrow service panel might fit twice into one structural span. A larger opening might occupy the space of two spans. Keep a common reference edge so changing the infill leaves the supports in predictable places. Reserve the depth behind the visible face for backs, movement and access.

The most useful early experiment is often an awkward connection. Try an ordinary section beside its neighbor, turn a corner, then return to the original line. A straight run can hide a projecting lip, double thickness at corners or a mismatch between the inside and outside edges. A rotated asymmetric piece can put its usable face on the wrong side. Check native mounts and the player route independently. A clean seam proves neither.

### Work through a junction

Imagine a row of bays on an eight-cell pitch. Each bay owns its starting post and shares the next bay's post. Four bays start at cells 0, 8, 16 and 24. A separate end piece closes the run at 32. Putting a full post at both ends of every copy would duplicate the shared support. These are illustrative grid lines, not prefab sizes. Allow for the real post thickness when checking the clear width.

Two routes meet at the third bay. Recess its infill, continue the upper beam and turn the floor edge into the opening. The recess gives people somewhere to wait and creates a shadow that marks the turn. If that still feels like a corridor with a missing panel, let the space beyond cross the original rhythm. A glimpse of a perpendicular run can announce the intersection before the player reaches it.

On a compact object the same relationship might be a run of framed panels interrupted by a recessed working face. The interval establishes a family. The exception tells the player where to act.

### Decide where repetition should break

Repetition can make weight, span and scale legible. If every bay is equally distinctive, people lose the ability to count or orient themselves. If the run feels endless, vary the larger grouping first. Combine neighboring spans, change the depth of a whole section or introduce a view beyond. Preserve the recurring edge that makes the change intelligible. Small alternating paint patches rarely change the experience of walking through identical spaces.

Read the pattern from a distance, then travel beside it in both directions. What stays constant? Where does the visitor recognize a change before making a decision? If the distinguishing feature is hidden on return, adjust the spatial opening or sightline before multiplying signs.

## Light the activity

A bright point attracts the eye. A lit surface tells the player what is there. Decide which should be visible from the approach and which should emerge only when someone is close enough to act. A broad glow can establish a destination while a smaller pool reveals the work. Save the strongest local contrast for what deserves attention from that position.

### Give light a direction and a reason

Start with the available sun or ambient light. Notice which faces point toward it and where the form disappears against its background. A light across a face makes small changes in depth legible. Frontal light can make tasks easy to read while flattening the relief. Light from behind can separate a silhouette but leave the controls on its near face unreadable. Choose the direction for the problem at hand.

A visible lamp, aperture or nearby illuminated surface can explain where the light comes from. Follow the apparent beam. Does it land on the action, the user's eyes or a blank panel? When glare competes with the target, move the source out of the sightline or turn it toward the receiving surface. Brightening everything removes useful separation. Preserve shadow where it describes depth and lift it where it conceals a hazard or action.

### Work through a failed approach

Suppose an opening is easy to spot from far away, yet a visitor walks past its control. A luminous strip across the top dominates the view. Stand at the last point where the visitor could turn. If the control is hidden by the jamb, change the geometry. If it is visible but lost against the back wall, try a darker surround or illuminate a narrow patch beside it. Recheck from an angle where the bright background is gone. A new light that works only against that background may overwhelm the near view.

Continue through the opening and look back. A bright exterior can turn the exit into a featureless shape. Let a side face catch enough light to explain its depth. In a long sequence of spaces, change the extent and spacing of lit areas as the activity changes. Continuous even light can help sustained precision work. Separated pools can distinguish destinations. Color temperature can suggest a change of atmosphere, but the path should still make sense if the colors merge.

### Separate the causes in GridForge

Use the [same player camera](render.md#inspect-a-change-of-state) and pose. Change only the sun angle to see whether a feature depends on a convenient highlight. Restore the original sun and compare with `--lamps-off` to isolate the contribution of recognized fixtures. Check `render.json` for lighting coverage before interpreting the result. If the unlit view loses the only cue, decide whether the task needs a passive cue or an independently powered fallback.

The studio preview retains fill, sun and other emissive surfaces. It approximates up to 32 recognized lights, without local shadows or exposure adaptation. A glow through solid geometry can mislead. Switching off preview lamps cannot prove power loss, and a bright lens cannot prove illumination at the target. Leave uncertain behavior for [native verification](render.md#fidelity-and-failure-modes).

## Show traces of use

Use a familiar object or a person-sized opening to judge scale from within. Look for traces that suggest what happens here. A clear path through tightly packed equipment, a protected place to set something down and an unobstructed view of the next task can convey more about the occupants than scattered props. Let the player infer a routine from related evidence.

### Further reading

[The Level Design Book on massing](https://book.leveldesignbook.com/process/blockout/massing) and [wayfinding](https://book.leveldesignbook.com/process/blockout/wayfinding) explain spatial organization. [Miriam Bellard](https://www.miriambellard.com/design-principles) discusses how movement shapes a view. [Modular kit design](https://book.leveldesignbook.com/process/blockout/metrics/modular) illustrates repeatable footprints and stress tests. [Bethesda's modular design retrospective](https://www.gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design) covers repetition and variation. [Smith and Worch](https://www.worch.com/2010/03/11/gdc-2010/) explore environmental storytelling. [Lighting](https://book.leveldesignbook.com/process/lighting) shows how light divides space.
