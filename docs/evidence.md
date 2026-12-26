# Verification and limitations

## Offline checks

A private [blueprint experiment](blueprints.md) read and rewrote 22 distinct binary grid and snapshot pairs using installed libraries. Each passed a reversible paint edit offline. One legacy JSON grid also converted to binary. No new library entry, in-game paste or independent review was tested.

The standalone tests cover separate Steam libraries, catalogue invalidation, a game update during extraction, local Git fast-forwards, preserved edits, project registration and a private Windows launcher. The catalogue-only path shares the native batch's guards. These offline tests simulate extraction and do not establish a fresh in-game run.

The test suite uses synthetic data. Run the [offline checks](../CONTRIBUTING.md) to verify placement, rotations, rejection of invalid input, project setup, inspection, export and replay. Optional rendering and browser tests need their respective dependencies. A passing test run does not establish that a specific design works in game.

[Glazing inspection](render.md#check-sloped-glazing-against-the-frame) detected six separated ridge contacts in a local SDK study. Reversing the panes removed those gaps without changing the occupied cells. The check can detect separation but cannot prove airtightness or attachment.

## Walking, driving and crew

A disposable Windows retail 4.1.1.97 integration trial demonstrated supported character movement, cargo access, a worker reaching a post and returning, a physical grid split, light supply switching, and a driven rover reversing to its starting area. The empty-world trial used downward impulses to simulate suspension load. Planetary handling, combat AI and new encounters require separate trials.

## Native Threshold on Windows retail 4.1.1.97

The [native batch](native.md#run-a-native-batch-from-a-clean-checkout) extracted 361 catalogue entries and spawned a 33-block doorway fixture. The door opened under power, stayed closed during a blackout and reopened after supply returned. Both lights lost and recovered supply. A same-build reload retained the grid, paint and open door without a duplicate spawn.

The [host-supplied builder](native.md#host-supplied-builders) compiled on retail 4.1.1.97 and Playtest 4.2.0.1565. The Playtest analyzer rejected direct spawn and catalogue extraction. Keep game versions separate and repeat verification after engine updates.
