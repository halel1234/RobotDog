# RobotDog

A small 3D-printed quadruped robot with my own two-servo parallelogram legs, an ESP32 and phone control.

![RobotDog full assembly (SOLIDWORKS)](docs/images/robot_iso.png)

> **Status: in progress.** Leg design V3 done in CAD, first leg printed and assembled, electronics ordered, firmware not started yet.

## What it is

RobotDog started from James Bruton's open-source
[You Can Build Dog](https://github.com/XRobots/YouCanBuildDog) (MIT), which walks with
6 servos: 4 leg lifts plus a slider and a rotation servo that move two body frames.
I studied that design in depth ([notes](docs/REFERENCE_YouCanBuildDog.md)) and then took my own route:

- **My own leg mechanism.** Each leg is a parallelogram linkage driven by two side-by-side MG90S servos,
  so the foot can move in two directions. 4 legs × 2 = **8 servos**, and the slider/rotation stage is gone.
- **ESP32 instead of an Arduino Uno**, so the robot can be driven from a phone over Wi-Fi.
- **No buttons or LEDs on the robot**: all control comes from the phone.
- **Everything is FDM-printed** (Bambu Lab X2D).

![Side view of the legs](docs/images/robot_side.png)

## Leg mechanism

<img src="docs/images/leg_v3_photo.png" alt="First printed and assembled V3 leg" width="320">

*The first V3 leg, printed and assembled.*

| Part | Role |
|---|---|
| Servo A + upper crank (yellow) | Drives the red triangle link through a short coupler |
| Servo B + thigh (green) | Swings the thigh about the servo axis |
| Red triangle + blue link | Close the parallelogram with the purple shin |
| Purple shin | Keeps its orientation while the parallelogram moves; foot at the lower end |

The two servos sit side by side in one printed bracket. Pivots are M3 bolts with washers.

**Open the CAD without SOLIDWORKS:** GitHub shows STL files in a 3D viewer in the browser.

| Version | STL (view in browser) | STEP (any CAD) |
|---|---|---|
| V3 full robot | [V3_robot.stl](CAD/export/V3/V3_robot.stl) | [V3_robot.step](CAD/export/V3/V3_robot.step) |
| V3 leg | [V3_leg.stl](CAD/export/V3/V3_leg.stl) | [V3_leg.step](CAD/export/V3/V3_leg.step) |
| V3 leg, mirrored | [MirrorV3_leg.stl](CAD/export/V3/MirrorV3_leg.stl) | [MirrorV3_leg.step](CAD/export/V3/MirrorV3_leg.step) |
| V2 | [V2_Assem1.stl](CAD/export/V2/V2_Assem1.stl) | [V2_Assem1.step](CAD/export/V2/V2_Assem1.step) |
| V1 first leg | [V1_leg.stl](CAD/export/V1/V1_leg.stl) | [V1_leg.step](CAD/export/V1/V1_leg.step) |

Print files (printed parts only, no servos or screws): [V3_leg.3mf](CAD/export/V3/print/V3_leg.3mf), [MirrorV3_leg.3mf](CAD/export/V3/print/MirrorV3_leg.3mf).

Exported with [`tools/export_cad.py`](tools/export_cad.py) through the SOLIDWORKS API.
The SOLIDWORKS files open on their own after cloning: every referenced part is inside `CAD/`
(screws and nuts come from the standard SOLIDWORKS Toolbox).

## Design evolution: V1 → V2 → V3

| | V1 | V2 | V3 (current) |
|---|---|---|---|
| **Concept** | One servo per leg (lift only); the body moves the legs forward/back. Simple four-bar copied from the reference | One servo per leg (lift only), lifting along an axis vertical to the floor; the body still moves the legs | Two servos per leg, parallelogram linkage: the leg itself moves up/down **and** forward/back |
| **What went wrong** | Tightening the pivot bolts locked the joints. The servo's full travel was not used. Unstructured CAD | Too complex for what it had to do: joints jammed and assembly was hard | Assembled first time with no CAD changes |
| **What I learned** | Pivots need a way to clamp the bolt without clamping the parts. Plan the CAD properly | Simpler is better: fewer parts, fewer jams | — |
| **Fix carried forward** | — | Structured top-down CAD. A printed **bushing** on each pivot, slightly longer than the parts on it: the bolt clamps the bushing, so the parts turn freely (thin washers separate each moving part). It can be printed alone to test the fit | Kept the bushing. Fewer parts. A second servo in each leg removes the slider and rotation stage from the body |

<p>
<img src="docs/images/leg_v2_photo.png" alt="Printed V2 leg" width="260">
<img src="docs/images/leg_v3_photo.png" alt="Printed V3 leg" width="260">
</p>

*Left: V2 (one servo, vertical lift). Right: V3 (two servos, parallelogram).*

Each version's model and exports are kept in [`CAD/`](CAD) ([decision D14](docs/decisions.md)).

## Electronics

![Wiring schematic](docs/images/RobotDog_Schematic.png)

Full schematic: [PDF](docs/RobotDog_Schematic.pdf) (drawn by [`tools/schematic.py`](tools/schematic.py)).

| Part | Qty | Why this one |
|---|---|---|
| MG90S metal-gear servo | 8 | Proven in the upstream build; metal gears survive falls |
| ESP32 DevKit V1 (30-pin) | 1 | Wi-Fi + Bluetooth, 16 PWM channels |
| LiPo 2S 7.4 V 1500 mAh 50C, XT60 | 1 | Light; ~6 A peak needed, the pack gives far more |
| UBEC 7 A, 5 V | 1 | 8 stalled servos draw ~5.6 A; 3 A regulators are too small |
| Toggle switch ≥ 6 A, XT60H pigtail | 1 each | Main power; the keyed connector prevents reverse polarity |
| 4 × 10 kΩ resistors | 4 | Battery-voltage divider (Vbat/4) into GPIO34 |
| B3 2S–3S balance charger | 1 | Charging |

Full list with specs, prices and an order tracker: [`RobotDog_Electronics.xlsx`](RobotDog_Electronics.xlsx).

## Key design decisions

All decisions with options and reasons: [docs/decisions.md](docs/decisions.md). How the work is run: [docs/WORKFLOW.md](docs/WORKFLOW.md).

| Decision | Reason |
|---|---|
| 5 V servo rail instead of 6 V | ~20 % less torque, but the output stays steady down to an empty battery and the 7 A regulator fits the 8-servo peak |
| Battery sense on GPIO34 (ADC1) | ADC2 stops working while Wi-Fi is on; Vbat/4 keeps the pin in the ADC's linear range (8.4 V → 2.1 V) |
| Servo pins GPIO16–19, 21–23, 25 | Avoids the ESP32 boot-strapping pins (0, 2, 5, 12, 15) and pins that pulse at boot (1, 3, 14) |
| Breadboard first, then my own board | Final board: a 3D-printed base with double-layer copper tape traces and soldered headers |

Lessons from my earlier projects (an inverted pendulum and an ESP32 device) are turned into a
bring-up checklist: [LESSONS_FROM_PAST_PROJECTS.md](docs/LESSONS_FROM_PAST_PROJECTS.md).

## Repository layout

```
CAD/                       SOLIDWORKS models: V1 (first leg), V2, V3 (current)
  library/                 shared purchased-part models (MG90S servo, insert)
  export/V1, V2, V3/       STEP + STL per version; V3/print/ = 3MF print files
docs/                      schematic, design notes, upstream study, images
tools/                     Python scripts: CAD export, STEP analysis, schematic drawing
reference/YouCanBuildDog/  upstream project (git submodule, MIT)
RobotDog_Electronics.xlsx  parts list and order tracker
```

## Roadmap

**Next step:** print the other three legs from `CAD/export/V3/print/` (one `V3_leg`, two `MirrorV3_leg`); when the electronics arrive, breadboard bring-up: one servo on GPIO16, then all 8, then battery sense on GPIO34.

- [x] Study the upstream design
- [x] Own 2-servo leg (CAD V3) and full-body assembly
- [x] Electronics chosen, schematic drawn, parts ordered
- [x] First V3 leg printed and assembled
- [ ] Breadboard bring-up: one servo, then all 8, battery sense
- [ ] Firmware: non-blocking gait engine + phone web page
- [ ] Printed copper-tape circuit board
- [ ] First walk (video)

## Credits

Based on [You Can Build Dog](https://github.com/XRobots/YouCanBuildDog) by James Bruton (XRobots),
MIT licence. The leg mechanism, body, electronics and firmware here are my own work.
