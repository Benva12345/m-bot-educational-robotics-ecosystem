# Content status
- DONE: curriculum.json (5 levels, 28 activities, 18 achievements, 1090 XP), validate.py (passes), CURRICULUM.md. Plus optional `ARM` add-on track (5 activities, 230 XP, 2 achievements).
- Schema notes (SPEC 6 extension, app must handle):
  - Activity `type` is one of lesson|challenge|quiz|program. Pure-quiz activities use `quiz`; drive/sensor tasks and finals use `challenge`. Extra field `final: true` marks each level's final challenge.
  - Level unlock: xpToUnlock plus previous level's final challenge complete (first activity of each level requires previous final).
  - Achievement rules: `activity {activity}`, `level {level}`, `xp {min}`, `count {of:"activities", activityType?, completionKind?, min}`.
- CRITERIA (keys the app must evaluate):
  - drive.check: `motorsRunMs` (total ms motors on), `distanceBelowMm`/`distanceAboveMm` (latest telemetry dist, 0 = no echo, not valid), `stopped` (motors off), `turns`, `straightRuns`, `leftAndRight`, `ledColours` (distinct colours sent), `beeps`, `trimSet` (C trimL/trimR sent), `slowMs` (<40% power), `fastMs` (>80%).
  - sensor.goal: `{show, below|betweenMm|connected, sides}`.
  - program.goal: `usesBlocks`, `maxBlocks`, `minTurns`, `ledColours`, `beepPitches`, `stopsBeforeMm`, `minStopMm`, `tests`, `runSeconds`, `minDistanceMm`, `followLineMs`, `startsOnButton`, `ranWithoutError`. Only keys present are checked. `lineLengthCm`, `maxCollisions` in step goals are informational text hints.
- Open: image steps not used yet (no assets); content is English only.

## Arm add-on
- Blocks: `mbot_arm_set` (pos 0-100), `mbot_arm_grab`, `mbot_arm_drop`, `mbot_arm_position` (value). pos 0 = down/open, 100 = up/closed.
- Keys (drive.check and program.goal): `armGrabbed: true` (arm reached >= 90 at least once); `armDelivered: {"driveMsMin": N}` (grab, drive >= N ms with arm up, then drop). The arm has no grip sensor, so these check commands, not whether the object moved.
- Level flag `optional: true` (ARM, order 6, xpToUnlock 440, first activity requires L4-A6).
- TODO outside content/: (1) app `levels.ts` and SQL `compute_level`/`complete_activity` unlock levels consecutively, so ARM stays "level locked" until L5 is done; they must gate optional levels on xpToUnlock + requires only and exclude them from the child's level number (needs an `optional` column/import). (2) Implement the new blocks and keys (app and arm command in BLE protocol/firmware); the app currently never blocks on unknown keys. (3) Re-run the DB seed.
