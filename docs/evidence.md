# Verification and limitations

## Offline checks

The [blueprint bridge](blueprints.md) imported 22 distinct binary pairs and one legacy JSON grid across retail 4.1.1.97 and Playtest 4.2.0.1565. It rendered four views of each with local SDK meshes. These 59 grids contained 112,171 blocks across all 24 cardinal poses and 32 packed colours. The Playtest preview used retail catalogue bounds. Review of the overview and selected views found matching major features and paint regions on a fighter. A geometry-only conversion of that fighter passed placement but reported unserved conveyor equipment. No live transfer was tested.

An offline cross-check applied the source quaternion directly to eight catalogue corners and the forward and up vectors for 112,142 placements. All three comparisons agreed with the imported pose and minimum cell. Maximum corner-derived minimum error was below 0.000005 cell. This uses the same catalogue bounds and cannot establish their physical accuracy.

Five absent composite IDs affected 27 placements. Two legacy seats had fractional cell pivots. Six incomplete blocks were drawn with finished meshes. A paint edit on a design with an unidentified cockpit retained its geometry and identifier on reread. A fresh two-block grid with a rotated slope passed binary reread, reimport and visual inspection. No library entry, in-game paste or independent review was tested.

The standalone tests cover separate Steam libraries, catalogue invalidation, a game update during extraction, local Git fast-forwards, preserved edits, project registration and a private Windows launcher. The catalogue-only path shares the native batch's guards. These offline tests simulate extraction and do not establish a fresh in-game run.

The test suite uses synthetic data. Run the [offline checks](../CONTRIBUTING.md) to verify placement, rotations, rejection of invalid input, project setup, inspection, export and replay. Optional rendering and browser tests need their respective dependencies. A passing test run does not establish that a specific design works in game.

[Glazing inspection](render.md#check-sloped-glazing-against-the-frame) detected six separated ridge contacts in a local SDK study. Reversing the panes removed those gaps without changing the occupied cells. The check can detect separation but cannot prove airtightness or attachment.

## Walking, driving and crew

A disposable Windows retail 4.1.1.97 integration trial demonstrated supported character movement, cargo access, a worker reaching a post and returning, a physical grid split, light supply switching, and a driven rover reversing to its starting area. The empty-world trial used downward impulses to simulate suspension load. Planetary handling, combat AI and new encounters require separate trials.

## Native Threshold on Windows retail 4.1.1.97

The [native batch](native.md#run-a-native-batch-from-a-clean-checkout) extracted 361 catalogue entries and spawned a 33-block doorway fixture. The door opened under power, stayed closed during a blackout and reopened after supply returned. Both lights lost and recovered supply. A same-build reload retained the grid, paint and open door without a duplicate spawn.

The [host-supplied builder](native.md#host-supplied-builders) compiled on retail 4.1.1.97 and Playtest 4.2.0.1565. The Playtest analyzer rejected direct spawn and catalogue extraction. Keep game versions separate and repeat verification after engine updates.
