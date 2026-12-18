# Reference: James Bruton's "You Can Build Dog" (XRobots/YouCanBuildDog)

This is a study of the upstream project that inspires this project. Claude Code should treat it as
**background knowledge**, not as the spec of our robot. Our own requirements live in `CLAUDE.md`
and get added there as decisions are made.

- Source: https://github.com/XRobots/YouCanBuildDog (commit `5e7fe90`, 2026-04-20), MIT license, © 2026 James Bruton
- Video (main documentation upstream): https://www.youtube.com/watch?v=2eKb_2N0SBI
- Local copy: `reference/YouCanBuildDog/`
- Write-up: Hackster.io, "James Bruton designed his newest robot dog for you to build"

Facts are tagged by where they come from:
**[code]** read from `DogCode.ino` · **[CAD]** measured from the STEP files with `tools/*.py` ·
**[article]** from the Hackster write-up · **[inferred]** my interpretation, verify before relying on it.

---

## 1. What the upstream repo contains

```
reference/YouCanBuildDog/
├── README.md              one line + video link
├── LICENSE                MIT
├── DogCode/DogCode.ino    ~630 lines, Arduino sketch, single file, only <Servo.h>
└── CAD/
    ├── dog02_9g.stp       small version, 9g micro servos      (~1.3 MB, 51 solids)
    └── dog02_large.stp    large version, bigger servos        (~1.4 MB, 45 solids)
```

The repo has no BOM, wiring diagram, print settings or assembly guide. Per the article, the video
covers the CAD, printing and assembly, and Patreon supporters get "enhanced downloads". **[article]**

---

## 2. Concept: minimal-actuation quadruped (6 servos)

The key idea: the body is split into **two interleaved frames**. Each frame carries one **diagonal
pair** of legs. **[CAD]** **[article]**

| Actuator | Count | Job |
|---|---|---|
| Leg ("knee") servo | 4 | Only **lifts or lowers** its own leg through a linkage. It doesn't swing the leg forward. |
| Slider servo | 1 | Translates frame A relative to frame B, front to back. This makes the stride. |
| Rotation servo | 1 | Rotates frame A relative to frame B around the vertical axis. This makes the turn. |

So a leg never "steps" by itself. The gait works like this:

1. Lift diagonal pair A. The robot now stands on pair B, which is a stable diagonal stance. The low,
   wide body keeps the CoM over the support line.
2. The slider moves frame A (in the air) relative to frame B (on the ground).
3. Lower pair A.
4. Lift pair B, slide the other way, lower pair B.

Net effect: the body crawls forward. The article calls the gait "very stable" compared with other
minimal builds. A stride is limited by the slider travel, and turning works by rotating the lifted
frame. **[article]** **[code]**

Design implications if we copy the idea:
- Only 2 DOF are "real locomotion" DOF. The legs need just a binary up/down motion, so cheap servos
  and simple linkages are enough.
- No IK, no IMU, no balance control is needed. It's a purely kinematic, statically stable gait.
- Weak points: low speed, can't handle rough terrain, the stride is fixed by the slider range, and
  pure diagonal support can tip if the CoM drifts. Keep the battery low and central.

---

## 3. Mechanical design (from the STEP files)

Renders: `docs/images/render_9g.png`, `docs/images/render_large.png` (iso, front, side and top views,
one color per solid).

### 3.1 Assembly tree — small version `dog02_9g` **[CAD]**

```
dog02_9g
├── stub                65 × 55 × 10 mm          central hub / pivot between the frames [inferred]
├── slider1  (frame A)  body plate 135 × 90 × 5 mm + 2 legs on one diagonal  (-X,-Y) and (+X,+Y)
├── slider2  (frame B)  body plate 135 × 90 × 5 mm + 2 legs on the other diagonal (+X,-Y) and (-X,+Y)
├── battery v1          41 × 80 × 32 mm          slung under the body, centred
└── (unnamed top assy)  ~81 × 103 × 70 mm        top mount: electronics/controller and head [inferred]
```

- Overall size: about **133 × 173 × 168 mm** (W × L × H, including the top mount). Leg feet sit around
  Z = -88 mm and the body plates at about Z = 0, so leg height is roughly 90 mm.
- Leg footprint: feet at about X = ±50…66 and Y = -68…+105, so the track is about 100–130 mm and the
  wheelbase about 150 mm.
- **Nearly all structural parts are 5.0 mm-thick flat plates.** That means the design is
  laser-cut / 2.5D-friendly, or printed flat. The commercial sibling **B.E.R.D** (Cool Components,
  designed by Bruton) is described as 5 mm acrylic with 6 micro servos, 4 for the legs and 2 sliding
  the central chassis. This is very likely the same mechanism family. **[inferred]**
- Each leg is a planar **linkage** built from stacked 5 mm plates. Each leg has an upper link pair
  (`Uleg01`/`Uleg03`, 48 × 44 × 5 and 43 × 34 × 5) and a lower leg/foot (`Lleg`, 57 × 56 × 31 overall).
  There are small 48 × 8 × 3 links and 10 × 10 × 5/6 spacers. The servo sits in a vertical
  "hip" housing and drives the knee linkage, which raises the foot. The foot stays roughly flat.
- Per-solid size listing: run `python3 -I tools/solids.py reference/YouCanBuildDog/CAD/dog02_9g.stp`.

### 3.2 Large version `dog02_large` **[CAD]**

- Same topology: `stub`, `slider1`, `slider2`, `battery`, and a top assembly.
- Overall about **239 × 312 × 234 mm**. Frame plates 243 × 162 × 9.4 mm. Leg plates are **9 mm**
  thick. Each leg is modelled as one solid of about 58 × 122 × 148 mm.
- Battery envelope 77 × 90 × 36 mm. Hub (`stub`) 117 × 99 × 18 mm.
- Meant for standard-size servos (the name contrasts it with "9g"). The exact servo model isn't
  stated. **[inferred]**

### 3.3 CAD tooling in this folder

- `tools/stepinfo.py <file.stp>`: assembly tree with part names, bounding boxes and volumes.
- `tools/solids.py <file.stp>`: every solid grouped by size, useful for a cut/print list.
- `tools/render.py <file.stp> out.png`: four-view matplotlib render.
- Dependencies: `pip install cadquery-ocp numpy matplotlib`. The OCP API quirks are already handled:
  use `TopoDS.Face(...)` (not `Face_s`) and `Bnd_Box.CornerMin()/CornerMax()` (not `Get()`).
- The STEP files open directly in SOLIDWORKS / Fusion / FreeCAD. SOLIDWORKS is installed on the
  user's PC.

---

## 4. Electronics **[code]** **[article]**

- Controller: **Arduino UNO Rev3**. **[article]**
- Power: a hobby lithium battery pack plus a small power-distribution board on prototyping PCB.
  **[article]** Servos must be powered from the battery/BEC rail, **not** the Uno's 5 V pin. Six
  servos stalling can draw several amps. Share GND with the Uno. **[inferred]**

### Pin map **[code]**

| Pin | Direction | Function |
|---|---|---|
| D2 | servo1 | leg, comment says **front-left** |
| D3 | servo2 | leg, comment says **back-right** |
| D4 | servo3 | leg, comment says **front-right** |
| D5 | servo4 | leg, comment says **back-left** |
| D6 | servo5 | **slider** |
| D7 | servo6 | **rotation** |
| A0–A3 | input, `INPUT_PULLUP`, active LOW | buttons 1–4 = motion commands |
| A4 | input pullup | button 5 = start programming, then start playback |
| A5 | input pullup | button 6 = reset program |
| D8 | output | LED "programming" |
| D9 | output | LED "program complete" |
| D10 | output | LED "playing back" |
| USB Serial | 115200 baud | debug prints only (`motionN is: X`) |

So servo1+servo2 = one diagonal (FL+BR) and servo3+servo4 = the other diagonal (FR+BL). That matches
the CAD, where each slider frame holds one diagonal.

---

## 5. Firmware: how `DogCode.ino` works **[code]**

### 5.1 Structure
- A single non-blocking loop: everything runs inside `if (millis() - previousMillis >= 10)`, so it
  ticks at **100 Hz**. There is no `delay()`.
- Each tick: read the 6 buttons → mode logic → playback sequencer → walk state machine → filter →
  `writeMicroseconds` to all 6 servos.

### 5.2 Modes (`mode`)
| mode | Meaning | Enter | LED |
|---|---|---|---|
| 0 | idle | power-up or button 6 | none |
| 1 | programming | button 5 while idle | D8 |
| (1, `programCount == 8`) | program full | 8th motion recorded | D9 |
| 2 | playback | button 5 while `programCount == 8` | D10 |

- **Programming:** records exactly **8** motions into `motion1..motion8` (values 1–4). A motion is
  recorded **on release**: while a button is held, `motionN` = its number; once all buttons are up
  and `motionN != 0`, `programCount++`.
- **Playback:** steps through `motion1..8`. It starts the next motion when ≥ 500 ms have passed since
  the previous one started **and** `inMotionFlag == 0`. In practice the next motion starts as soon as
  the current one finishes. Pressing button 5 again replays from the start. Button 6 clears everything.

### 5.3 Motion state machine
`walkAction` (1 = forward, 2 = backward, 3 = turn left, 4 = turn right) and `walkCount` (step 0–6).
Steps advance every `stepTime = 200 ms`, so **one motion ≈ 1.2 s**.

Servo targets (µs). "Down/stance" vs "up/lifted":

| Servo | Stance | Lifted | Note |
|---|---|---|---|
| servo1, servo3 (front legs) | 1800 | 1000 | lower value lifts |
| servo2, servo4 (back legs) | 1200 | 2000 | higher value lifts (mirrored mounting) |
| servo5 slider | 1500 centre | 1000 / 2000 | ±500 µs travel |
| servo6 rotation | 1500 centre | 800 | only one direction is used |

Sequences:

| Step | Forward (1) | Backward (2) | Turn L (3) | Turn R (4) |
|---|---|---|---|---|
| 0 | lift s1+s2 | lift s1+s2 | lift s1+s2 | lift s3+s4 |
| 1 | slider → 1000 | slider → 2000 | slider 1500, rot → 800 | slider 1500, rot → 800 |
| 2 | lower s1+s2 | lower s1+s2 | lower s1+s2 | lower s3+s4 |
| 3 | lift s3+s4 | lift s3+s4 | lift s3+s4 | lift s1+s2 |
| 4 | slider → 2000 | slider → 1000 | rot → 1500 | rot → 1500 |
| 5 | lower s3+s4 | lower s3+s4 | lower s3+s4 | lower s1+s2 |
| 6 | done (`inMotionFlag = 0`) | ← | ← | ← |

Left vs right turn use the **same rotation command**. The direction comes from *which diagonal is in
the air* while the rotation servo moves.

### 5.4 Motion smoothing
```cpp
float filter(float target, float current, int k) { return (target + current*k) / (k+1); }  // k = filterVal = 5
```
This is a first-order exponential low-pass: each 10 ms tick moves 1/6 of the remaining distance.
The time constant is about 55 ms, and after one 200 ms step the servo reaches about 97 % of target.
It gives soft starts and stops without a trajectory planner. Note the parameter names in the source
are swapped (`prevValue` is actually the target), but the call order makes it correct.

### 5.5 Calibration
`servoNOffset` (µs) is added at output. All are 0 except `servo6Offset = 100`. Calibrate per build by
setting each servo to 1500 µs and adjusting the offset until the joint is at its mechanical neutral.

---

## 6. Issues and weaknesses found in the upstream code

1. **Contradictory leg comments.** `attach()` says servo1 = FL and servo3 = FR, but the walk code says
   "pick up FR and BL" for servo1/2, and the offset block labels servo3 = "back left" and
   servo4 = "front right". The `attach()` comments match the CAD diagonals. **Verify on hardware.**
2. **No button debounce.** Recording on release at 100 Hz polling means contact bounce can register
   one press as two motions. Add a 20–30 ms debounce or a library.
3. **Massive duplication.** 8 near-identical blocks for recording and 8 for playback. Use an array
   `uint8_t program[8]` and an index. The 4 motion blocks could become a data table of
   `{servo targets per step}`.
4. **Fixed program length of 8.** You can't play fewer than 8 motions, and there's no storage.
   Nothing is saved to EEPROM, so the program is lost on power-off.
5. **Hard-coded magic numbers.** Stance, lift and travel values are scattered as literals. Put them
   in named constants or a config struct.
6. **Rotation servo is used one-sidedly** (1500 → 800 → 1500). Using ±travel could give larger or
   faster turns.
7. **No power-up soft-start.** `setup()` writes positions instantly, so servos jump at boot. Also, `long`
   timers should be `unsigned long`.
8. **Reset doesn't stop a motion in progress.** `walkAction` keeps running to the end.
9. **No real-time control.** The article mentions USB/serial control and future remote control, but
   this sketch has none.
10. **`walkAction` is never cleared.** After step 6 the same block runs again every tick: it sets
    `inMotionFlag = 1` at the top and back to 0 every 200 ms. Playback still works only because the
    playback check runs *before* the walk block in `loop()`, so it sees the one tick where the flag is 0.
    Reordering the code would break playback. Use an explicit "motion done" state instead. **[code]**

---

## 7. Ideas for our own version (starting points, not decisions)

- Keep the 2-frame + diagonal-pair mechanism. It's the clever, cheap part.
- Firmware architecture: a table-driven gait (`struct Step { int16_t target[6]; uint16_t dur_ms; }`),
  a scheduler, and a mode FSM, plus a serial command protocol (e.g. `F`, `B`, `L`, `R`, `S`) for
  PC/phone control.
- Possible upgrades: ESP32 (Bluetooth/Wi-Fi app control), PCA9685 servo driver, battery voltage
  monitor, EEPROM-saved programs, variable step time / stride, an IMU to detect tipping.
- The mechanical design could be re-done in SOLIDWORKS from the STEP as a base. Laser-cut 5 mm
  acrylic or 3D-printed flat plates both work.
