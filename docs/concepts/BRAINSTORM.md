# M-Bot body design brainstorm

Goal: a robot that children aged 8–14 find **nice-looking and interesting**, on the same hardware:
- 2 TT motors driving the front wheels, with a rear caster.
- Ultrasonic "eyes" at the front and line sensors under the nose.
- The PCB at the rear, with the LED light pipe, piezo and button on top.
- A 4×AA box behind a screwed door.

Sketches: [sheet 1](all-concepts.png) (ideas 1–6) and [sheet 2](sheet2/all-concepts.png) (ideas 7–12). These are pictures only, not 3D models.

## 1. Design rules that make kids like a robot
| Rule | How to apply it on M-Bot |
|---|---|
| **A face first.** Kids bond with anything that has eyes. | The ultrasonic transducers are the eyes; frame them with printed eye rings. Add optional clip-on **eyebrows/eyelids** to give it a mood (happy, angry, sleepy). |
| **"Baby" proportions** (big head, big eyes, short body, big wheels) | Shorten the body: the current 179 mm is long and boxy. Make the face about ⅓ of the length, and keep the wheels visually large. |
| **The LED is a feature, not a status light** | Put the light pipe somewhere meaningful: a nose, an antenna tip, a siren, a heart, a snail's stalk. Programs that "make it blink" become far more fun. |
| **Sound has a home** | Shape the piezo holes as a mouth grille or a speaker on a radio, so the robot "talks". |
| **Round, chunky, friendly** | Fillets ≥ 3 mm everywhere and no sharp corners. Thick, simple silhouettes read better than fine detail and are also safer. |
| **2–3 bold colours per robot** | Print parts in different colours (shell, face, wheels) instead of multi-material printing. Offer a few colour sets. |
| **Ownership** | A name-plate slot, a sticker sheet, a number for each robot in a class set. The app can show the same name. |
| **Two "tones" for the age range** | Cute (animals) for 8–10, cool (rover, monster truck, construction) for 11–14. Same chassis, different shells. |
| **Show the inside (sometimes)** | A clear PETG window or shell lets kids see the PCB they learned about in Level 1. |
| **Design for touch** | A handle or ladder to carry it, and a skirt or fenders over the wheels so fingers stay out (also a safety win). |

## 2. Body ideas
**Machines and vehicles**
1. *Hood-door tractor* (current direction): the battery sits under the engine hood.
2. *Dump truck*: the tipping bed is the battery door, and kids can haul cargo in challenges.
3. *Crawler / bulldozer*: a track-look skirt over the real wheels, plus a blade.
4. *Fire truck* (sheet 2): the light pipe becomes a blue/red siren with piezo sound, and the ladder doubles as a carry handle.
5. *Mars rover* (sheet 2): a solar-panel battery lid and an LED antenna beacon. Suits the "cool" 11–14 age group and space missions.
6. *Ice-cream / food truck*: a serving hatch and a menu sticker. "Deliver an order" line-following challenges.
7. *Submarine on wheels*: porthole eyes, and a periscope as the light pipe.
8. *Monster truck*: oversized 80 mm printed wheels and a chunky body (needs faster motors or a lower gear ratio for speed).
9. *School bus* for class sets: numbered buses, and windows that show the PCB.

**Animals and characters**
10. *Ladybug / beetle*: a one-part dome with the wheels hidden.
11. *Snail* (sheet 2): a spiral shell lifts off to reach the AA box, and the LED sits on a stalk.
12. *Robo-pup* (sheet 2): TPU ears, an LED nose and a name-tag collar. Kids "teach tricks": follow, sit (stop), fetch.
13. *Drawing turtle* (sheet 2): a felt pen at the turning axis draws shapes, which turns geometry into code (see §3).
14. *Frog*: a wide mouth grille for the piezo and big eye domes around the transducers.
15. *Hedgehog*: short, rounded spike texture on top (keep the tips blunt).
16. *Dragon / dino*: snap-on back spines and tail, with an LED "fire" in the mouth.
17. *Owl*: a tall, round, egg-shaped body with big eye rings (keep the centre of gravity low: batteries at the bottom).

**Platform ideas** (they work with any of the bodies above)
18. *One chassis + swappable skins*: a flat base with 4 snap clips. Skins are cheap and can be printed later.
19. *Brick-top builder* (sheet 2): a stud plate on the roof that fits common building bricks. Describe it as "compatible with popular building bricks" and don't use any brand name.
20. *Open-frame "see-inside"*: flat decks and posts with the PCB visible. It needs a clear cover over the PCB.
21. *Accessory mount* at the front and rear: blade, snow plough, pen holder, trailer hitch, flag holder, extra-sensor bracket. One standard dovetail slot.
22. *Trailers* the robot tows in challenges, which also teaches turning radius.
23. *Customisation extras*: glow-in-the-dark trim, a clear "x-ray" shell, a sticker sheet, printable name plates.

## 3. Ideas that also improve the lessons
- **Drawing turtle / pen module:** "draw a square / star / spiral" teaches angles, loops and debugging (Logo-style), and the result is something kids take home. The pen must sit **at the midpoint between the drive wheels** for clean turns. The empty 22.5 mm channel between the motors is there already.
- **Mood face:** eyebrow clips plus LED colour plus a piezo melody give "emotions" that kids program: happy when the path is clear, scared when an obstacle is close.
- **Siren / beacon programs:** the first "real" program is a light and sound pattern that every child understands.
- **Cargo challenges** (dump truck, bed, trailer): carry a load without dropping it, which teaches smooth acceleration.

## 4. Recommendation
1. **Make a platform, not one body:** a shorter standard chassis, with a skin interface (4 clips) and one front accessory slot.
2. **Ship 2 launch characters** so both age groups are covered: one *cute* (robo-pup or snail) and one *cool* (Mars rover or the current tractor), plus the **pen module** as the first accessory.
3. **Sell or share more skins** as cheap STL downloads or add-ons. Running a "design a skin" contest is also a CAD lesson.
4. **Next step:** test 3–4 sketches with real kids before modelling. Ask them to pick and say why. Then model the winners in OpenSCAD on the shared chassis.
