# RobotDog — Claude Code project guide

## What this project is
A small quadruped robot dog that the user (Amit) is designing and building. It started from James
Bruton's open-source "You Can Build Dog" (XRobots/YouCanBuildDog, MIT), which walks with 6 servos
(4 leg lifts + a slider + a rotation between two diagonal-leg frames).
**Our design has moved on (2026-12):** each leg is the user's own 2-servo parallelogram leg (CAD V3),
so the robot has **8 × MG90S and no slider or rotation servo**.

**This is also the user's portfolio project** (2026-12-18): everything must be kept tidy, current and
presentable. Plan: `docs/PORTFOLIO_PLAN.md`.

## Source of truth
- **`RobotDog_Electronics.xlsx`**: the electronic components (qty, role, spec, price, status).
  - First sheet "מסך הזמנות" is the order screen: a status dropdown per item
    (עדיין לא הוזמן / הוזמן / יש לי) with colors. The main sheet's status column (I) links to it.
  - The user designs the mechanical parts themselves: give order-of-magnitude ranges, not exact
    dimensions. Sheet names are Hebrew.
- **Never rebuild a workbook from scratch** (Eternal Pose lost data that way). Edit with `openpyxl.load_workbook`
  and targeted cell edits; save to a temp file, then copy over. Keep formulas; blue = input, yellow =
  assumption to measure or cell for the user to fill, green = cross-sheet link. Back up before editing.
- No LibreOffice on this PC: verify formulas with the `formulas` package (`pip install formulas`).
- `docs/RobotDog_Schematic.pdf` (made by `tools/schematic.py`): the wiring. Change the script, not the PDF.

## Read first
- **`docs/WORKFLOW.md`: the agreed working method** (decide → record → update source → commit).
  When the user writes **"סגור יום"**, run its session-close checklist.
  When the user writes **"תמשוך מ-GitHub"**, run `git pull` before any other work (phone sessions push to GitHub).
- `docs/LESSONS_FROM_PAST_PROJECTS.md`: what went wrong in Inverted Pendulum and Eternal Pose, turned
  into a bring-up checklist for this robot. Read it before planning hardware, firmware or tests.
- `docs/REFERENCE_YouCanBuildDog.md`: a technical study of the upstream project (mechanism, CAD
  measurements, pin map, firmware walkthrough, known bugs). Background only: our legs differ.
- `reference/YouCanBuildDog/`: an untouched clone of the upstream repo (code + STEP CAD).
  **Read-only: never edit files in `reference/`.** Copy anything you want to adapt into our own folders.

## Folder layout
```
RobotDog/
├── CLAUDE.md                     this file
├── RobotDog_Electronics.xlsx     BOM + order screen
├── CAD/                          SOLIDWORKS models V1, V2, V3 (current); library/ = servo + insert
│                                 models (all references point inside the repo); export/V1..V3 = STEP + STL, V3/print = 3MF
├── docs/                         plan, lessons, reference study, schematic PDF, images/
├── reference/YouCanBuildDog/     upstream repo (read-only)
└── tools/                        STEP analysis scripts + schematic.py
```
Create `firmware/` when the code starts. **Never move or rename SOLIDWORKS files from outside
SOLIDWORKS** (breaks assembly references); use Pack and Go, with SOLIDWORKS closed. `~$*` files
are SOLIDWORKS lock files of open documents: leave them.
SOLIDWORKS automation: work in the user's running instance when it is open; if you start a hidden one,
always `ExitApp` at the end (a leftover instance makes the user's files open read-only). Never rename
an assembly that has virtual parts: their in-context references break. **Keep every CAD version** (V1, V2, V3,
tests): never delete or bin them (the user's choice, 2026-12-13).

## Our design decisions
One bullet per decision, with the date and a one-line reason.
- MCU: **ESP32 DevKit V1** instead of the Uno, for wireless control — 2026-10-14.
- Control: **phone only**, no buttons, LEDs or game controller on the robot — 2026-10-14.
  Proposal (not yet confirmed): a web page served by the ESP32 over Wi-Fi.
- Size: **small 9g version** — 2026-10-14.
- Fabrication: FDM only, Bambu Lab X2D (256 × 256 × 260 mm) — 2026-10-14.
- Parts: stay with parts proven in the upstream video unless there is a reason; don't add extras
  the user didn't ask for, and never change a component without asking — 2026-10-14.
- **Legs: the user's own 2-servo parallelogram leg (CAD V3)**, 8 × MG90S, no slider/rotation — 2026-12.
  Leg servo A drives the upper crank, B drives the thigh.
- Servos: **MG90S** metal gear, as in the video. The user already has them — 2026-12-09.
- Battery: **VSVAW LiPo 2S 7.4 V 1500 mAh 50C, XT60** (upstream had 1350 mAh 20C) — 2026-12-10.
  Robot side: XT60H male pigtail, 16 AWG.
- Regulator: **UBEC 7A, 5 V fixed** (replaces the Turnigy SBEC 6 A / 6 V) — 2026-12-10.
  Reason: 8 servos need ~5.6 A peak; 3 A units are too small. 5 V costs ~20 % torque but stays
  steady down to an empty battery. No reverse-polarity protection; the keyed XT60 covers it.
- Battery sense: **4 × 10 kΩ the user already has**, R1 = 3 in series (30 kΩ) to the battery,
  R2 = 10 kΩ to GND, node → GPIO34 (ADC1). Pin = Vbat/4 (8.4 V → 2.1 V); firmware multiplies by 4.
- Pin map (2026-12-11): servos on GPIO16, 17, 18, 19, 21, 22, 23, 25
  (FL-A, FL-B, FR-A, FR-B, RL-A, RL-B, RR-A, RR-B). Never GPIO 0, 2, 5, 12, 15 (boot) or 1, 3, 14.
- Charger: B3 AC 2S–3S balance charger (the user had none) — 2026-10-14.
- Circuit board (2026-12-18): **no ElectroCookie**. Test on a solderless breadboard first. Final
  board: the user's own design, a **3D-printed base with copper tape traces**, soldered (the user did
  a proof of concept earlier). Pin headers sit in the print and are soldered to the tape; **two
  layers of tape on every trace**; PLA is fine (the user's tested experience). Power traces carry
  up to ~6 A, so keep them wide.

## Working conventions
- The user communicates in **Hebrew**. Reply in Hebrew and keep code, identifiers and comments in English.
  In mixed-language text, put Hebrew and English on separate lines.
- **Short, factual answers, one small step at a time** (the user's request).
- The user is a mechanical engineering student with SOLIDWORKS on this PC and a 3D-printing workflow.
  Mechanical reasoning can be technical.
- Firmware: a **non-blocking `millis()` loop**, no `delay()` in motion code. Table-driven gaits and
  named constants. Library: ESP32Servo.
- Servo power never comes from the ESP32. Separate servo rail from the UBEC, common GND.
- Before running the CAD tools: `pip install cadquery-ocp numpy matplotlib`.
