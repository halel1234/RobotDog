# Decision log

Each entry: what was decided, the options, and why. Newest last.

---

## D1 — Start from You Can Build Dog, small 9g version
**Date:** 2026-10-14

- **Options:** large version (MG996R-class servos) / small 9g version.
- **Decision:** small 9g version.
- **Why:** cheaper, lighter, faster to print and iterate; every part fits the Bambu X2D.

## D2 — ESP32 instead of Arduino Uno
**Date:** 2026-10-14

- **Options:** Arduino Uno (as upstream) / ESP32 DevKit V1.
- **Decision:** ESP32.
- **Why:** built-in Wi-Fi and Bluetooth for phone control, 16 PWM channels, same price.
- **Consequences:** 3.3 V logic; must avoid boot-strapping pins; ADC2 is unusable while Wi-Fi runs.

## D3 — Phone-only control, no buttons or LEDs on the robot
**Date:** 2026-10-14

- **Why:** fewer parts and wires on a small body; the phone already has a screen and inputs.
- **Open:** control is planned as a web page served by the ESP32, so nothing needs installing.

## D4 — Keep parts proven in the upstream video
**Date:** 2026-10-14

- **Decision:** use the parts seen working in the upstream build (MG90S, 2S LiPo, a 6 A-class BEC),
  and add only what a change requires.
- **Why:** removes risk from part choice so the effort goes into the mechanism and firmware.

## D5 — Battery voltage sensing with a 4 × 10 kΩ divider
**Date:** 2026-10-14

- **Options:** 20k/10k (Vbat/3) / 30k/10k (Vbat/4).
- **Decision:** 30k/10k, made from four 10 kΩ resistors already on hand (3 in series + 1).
- **Why:** with Vbat/3 a full pack (8.4 V) gives 2.8 V, above the ESP32 ADC's linear range
  (0.15–2.45 V). Vbat/4 gives 2.1 V. Sensing on GPIO34 (ADC1), wired after the power switch so the
  divider does not drain the battery when off.

## D6 — Own 2-servo parallelogram leg (CAD V3), no slider or rotation
**Date:** 2026-12

- **Options:** upstream concept (1 lift servo per leg + body slider + body rotation, 6 servos) /
  2 servos per leg (8 servos).
- **Decision:** 2 servos per leg, parallelogram linkage.
- **Why:** each foot gets two degrees of freedom on its own, which allows normal quadruped gaits and
  a simpler, stiffer body with no sliding stage.
- **Consequences:** 8 servos instead of 6, so more current (~5.6 A stall peak) and shorter run time;
  the regulator choice had to be revisited (D8).

## D7 — Battery: 2S 1500 mAh 50C with XT60
**Date:** 2026-12-10

- **Options:** 2S 1350 mAh 20C (upstream) / 2S 1500 mAh 50C / 3S 2200 mAh.
- **Decision:** 2S 1500 mAh 50C, XT60.
- **Why:** same voltage as upstream, ~10 % more capacity, similar weight.
  3S was rejected: 12.6 V full would push the divider output to 3.15 V, and the pack is about
  twice as heavy for 9g servos.

## D8 — Regulator: UBEC 7 A at 5 V instead of a 6 V / 6 A SBEC
**Date:** 2026-12-10

- **Options checked:** several 3 A UBECs (rejected: 8 servos need more), Hobbywing 5 A (6 V),
  generic UBEC 7 A (5 V only).
- **Decision:** UBEC 7 A, 5 V.
- **Why:** current headroom over the ~5.6 A peak. At 5 V the MG90S loses ~20 % torque, but the
  output stays steady down to an empty pack (a 6 V output sags once the 2S pack drops below ~7 V),
  and 5 V is exactly what the ESP32 VIN expects.
- **Risk:** unbranded unit with no reverse-polarity protection; the keyed XT60 covers polarity,
  and the real current limit will be measured at bring-up.

## D9 — Servo pin map
**Date:** 2026-12-11

- **Decision:** GPIO16, 17, 18, 19, 21, 22, 23, 25 for FL-A, FL-B, FR-A, FR-B, RL-A, RL-B, RR-A, RR-B.
- **Why:** avoids boot-strapping pins (0, 2, 5, 12, 15; GPIO12 once broke flashing in an earlier
  project) and pins that output pulses at boot (1, 3, 14), so servos don't jump on power-up.

## D10 — Breadboard first, then a printed copper-tape board
**Date:** 2026-12-18

- **Options:** ElectroCookie perfboard (upstream) / breadboard, then own board.
- **Decision:** breadboard for bring-up; final board is a 3D-printed base with double-layer copper
  tape traces and soldered pin headers (technique proven in an earlier test).
- **Why:** shows a custom board design, fits the body exactly, and uses parts on hand.
- **Watch:** power traces carry up to ~6 A, so they are kept wide.

## D11 — Keep every CAD version
**Date:** 2026-12-13

- **Decision:** V1, V2, V3 and test models stay in the repository.
- **Why:** they document how the leg design evolved.

## D12 — Working method and CAD naming
**Date:** 2026-12-18

- **Decision:** decide → record here → update the source of truth → commit (see [WORKFLOW.md](WORKFLOW.md)).
  CAD files follow `V<version>_<assembly>_<part>`; V3 was renamed to match.
- **Why:** decisions kept changing faster than the documents (servo count, regulator, connector,
  board), which left the BOM and notes stale and almost led to ordering an undersized regulator.

## D13 — Self-contained CAD, public repository
**Date:** 2026-12-18

- **Decision:** purchased-part models (MG90S, mirrored MG90S, insert) copied into `CAD/library/`
  and every assembly repointed to them; STEP/STL exports for each version; repository made public.
- **Why:** anyone who clones the repo can open every assembly, or view the models in the browser
  without SOLIDWORKS.

## D14 — V3 leg is printed as designed
**Date:** 2026-12-18

- **Result:** the first V3 leg was printed and assembled with no changes to the CAD.
- **Why it worked first time:** V3 applies what V1 and V2 showed about what works and what does not.
- **Next:** print the other three legs from the same files (two use the mirrored assemblies).

## D15 — Lessons from V1 and V2 that shaped V3
**Date:** 2026-12-18 (recorded; the versions were built earlier)

- **V1:** one lift servo per leg, simple four-bar from the reference. Tight pivot bolts locked the
  joints; servo travel not fully used; unstructured CAD.
- **V2:** one lift servo, lift along a vertical axis. Structured CAD; added a printed bushing
  (`V3_leg_bushing`, was `Part1`) slightly longer than the parts on the pivot, so the bolt clamps
  the bushing and the parts turn freely. Separate spacers sit between the moving parts. Too complex: jamming, hard assembly.
- **Decision for V3:** a simpler mechanism with fewer parts, and two servos per leg so the body
  needs no slider or rotation stage.

## D16 — V3 leg: in-context references broken; PLA on all printed parts
**Date:** 2026-12-18

- **What happened:** renaming `ASSEMBLY leg` to `V3_leg` left the virtual parts tied to the old
  assembly name. References showed `->?` and new ones were refused ("conflicting contexts").
- **Decision:** break all external references in `V3_leg` only. Geometry is unchanged; sketches
  that used in-context relations can be re-defined with plain dimensions.
- **Also:** material PLA (1.24 g/cm³) added to SOLIDWORKS `Custom Materials` and set on every
  printed V3 part. CAD mass: printed parts ≈ 145 g at 100 % infill; one leg ≈ 38 g.

## D17 — One mirrored leg file; robot body fixed
**Date:** 2026-12-18

- **Decision:** mirror one leg only (`MirrorV3_leg`, opposite hand) and pattern it, instead of the two
  identical mirror assemblies made before (`V3_leg_mirror_a/_b`, removed; still in git history).
  The mirrored leg stays linked to `V3_leg`. The body is the fixed component of `V3_robot`.
- **Why:** one file per leg design means a change is made once; a fixed body gives the assembly a
  stable origin while the legs stay free to move with their references.

## D18 — Print files and export layout
**Date:** 2026-12-19

- **Decision:** `tools/export_cad.py` also writes a 3MF per leg with printed parts only (servos,
  Toolbox screws/nuts and the bought spacers are hidden). Exports live in one folder per version,
  `CAD/export/V1..V3`, with print files in `CAD/export/V3/print/`.
- **Why:** the 3MF goes straight to the slicer without deleting hardware by hand, and each version's
  files stay together.
