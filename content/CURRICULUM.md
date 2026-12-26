# M-Bot Curriculum Overview (for teachers and parents)

Ages 8-14. Core: 5 levels, 28 activities, 18 achievements, 1090 XP. Optional arm add-on: 5 activities, 2 achievements, 230 XP. Source of truth: `curriculum.json` (check with `python3 validate.py`).
Each level ends with a **final challenge** (marked `final: true`). A child unlocks the next level by earning its XP threshold and finishing the previous final challenge.

## Levels

| Level | Unlock XP | Learning goals | Concepts |
|---|---|---|---|
| L1 Getting Started (5 act., ~40 min) | 0 | Know the robot parts, charge safely with an adult, connect via Bluetooth, first drive | Electronics: battery, motor, sensors. Safety |
| L2 Understanding Movement (6, ~60 min) | 90 | Differential drive, speed x time = distance, trim, slow vs fast | Robotics: kinematics, calibration |
| L3 Sensors (6, ~60 min) | 250 | Ultrasonic distance, echo, line sensors, sensor noise | Electronics and robotics: sensing, units (mm) |
| L4 Programming with Blocks (6, ~75 min) | 440 | Sequences, loops, if/else, while-until, testing | Programming |
| L5 Autonomous Robotics (5, ~75 min) | 670 | Sense-think-act, obstacle avoidance, line following, button start, rescue mission | Robotics and programming combined |

Typical time: lessons/quizzes 5-10 min, drive/sensor tasks 10 min, program tasks 10-15 min, final challenges 15-20 min.

## Activities
- L1: Meet M-Bot (quiz, 5 min), Charge and power on safely (quiz, 5), Connect your phone (sensor, 5), First drive (10), Challenge: Name and Light Show (10)
- L2: Two wheels one robot (quiz, 5), Drive a square (15), Speed time and distance (quiz, 5), Trim your robot (10), Slow and careful (10), Challenge: Figure Eight (15)
- L3: The robot's eyes (quiz, 5), Measure the world (10), Stop before the wall (10), Floor sensors (10), Sensors in real life (quiz, 5), Challenge: Park at 10 cm (15)
- L4: What is a program (quiz, 5), First block program (10), Loops (10), Light and sound show (10), Decisions with if (15), Challenge: Wall Stopper (20)
- L5: What is autonomy (quiz, 5), Bump and turn (15), Follow the line (20), Button controls (10), Final Challenge: Rescue Mission (25)

## Optional add-on: Mars Arm (needs the servo arm module)
Unlocks at 440 XP after the L4 final challenge. Never required for L1-L5. About 60-75 min. Fits the Mars rover body.
Goals: one servo giving two motions (cam and spring), sequencing actions, combining sensing with acting.
- One motor two motions (quiz, 5 min), Grab and drop (10), Grab drive drop (15), Look stop grab (15), Challenge: Sample collector (20)
- Picks up a 40 mm ping-pong ball or a printed Mars rock. Arm position 0 = down and open, 100 = up and closed.

## Automatic completion checks
The app can verify every activity without a teacher:
- **quiz**: `minCorrect` answers right.
- **drive**: derived from commands sent and telemetry, e.g. `distanceBelowMm`/`distanceAboveMm` + `stopped` (latest `T` distance), `motorsRunMs`, `turns`, `ledColours`, `beeps`.
- **sensor**: live telemetry goal, e.g. distance in a range, line value below 1000, battery connected.
- **program**: result of a program run: `usesBlocks` (static check), `stopsBeforeMm`/`minStopMm` (final distance telemetry), `runSeconds`, `startsOnButton`, `ranWithoutError`. Block ids: `mbot_*` plus standard Blockly controls.
The exact interpretation of these keys is defined in `CRITERIA` in STATUS.md (the app must implement them).

## Safety built in
Charging only with an adult; motors lock while USB is connected; fingers away from wheels; low speed near people; safestop below 80 mm; fingers out of the claw; attach the arm only with the robot switched off.

## v1 versus future
- **v1**: all of the above; XP, achievements, resume where you stopped.
- **Future**: teacher-assigned challenges and class view; Python level (L6, text coding on the same blocks); competitions and leaderboards (line-follow time trials, sumo); more tracks and printable mats; localisation.
