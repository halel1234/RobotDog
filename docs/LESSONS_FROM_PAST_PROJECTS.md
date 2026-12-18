# Lessons from past projects, applied to RobotDog

Written 2026-10-14 before RobotDog work starts. Sources:
- Inverted Pendulum: `..\Inverted Pendulum\09_Lessons\lessons_log.md` (L-001…L-039), `rev5_wishlist.md`,
  and the full cross-project doc `OneDrive\מסמכים\Claude - לקחים מפרויקטים\inverted_pendulum_lessons_for_claude.md`.
- Eternal Pose: `..\Eternal Pose\Eternal Pose\_claude\checkpoint_log*.md` (ESP32 + I2C bring-up, Aug 2026).

Read this before planning hardware, firmware or tests. Each item names the past failure it comes from.

---

## 1. Before the first gait test (bring-up checklist)

| # | Check | Why (past failure) |
|---|---|---|
| 1 | **Power path, measured.** Unplug USB: does the MCU still run? Look at the MCU board's own ON LED or measure 5 V. | Pendulum L-039: the Arduino lived on USB only for the whole project. A docs warning about the PWR jumper was false. |
| 2 | **Servo rail sized for stall.** 6 servos stalling at once draw several amps. Separate BEC/regulator, common GND, bulk capacitor (≥470 µF) on the servo rail. | A brown-out resets the MCU mid-step and looks like a firmware bug. |
| 3 | **Battery chemistry and voltage written down**, and measured at the start of each test block. | Pendulum L-001/L-034: alkaline 12.8 V fresh, then faded and faked "gain effects" for half a day. |
| 4 | **Reverse-polarity protection** on the battery input (Schottky or P-MOSFET), and a meter check before each new connection. | Pendulum L-005/L-006: reversed pack killed an L293D. |
| 5 | **Servo → leg map measured**, one servo at a time, with a test sketch. Don't trust code comments. | Upstream comments contradict each other (REFERENCE §6.1). Pendulum L-026: both pin-map docs were wrong. |
| 6 | **Per-servo limits measured on the real linkage**: stance µs, lift µs, and the mechanical end stops. Never command past an end stop. | A servo pushing an end stop stalls, heats and drags the rail down. |
| 7 | **Firmware banner** prints sketch name + version at boot. Check it in the log before analysing anything. | Pendulum §2.7: a whole block was "tested" on the old firmware. |
| 8 | **Soldered connections** for anything critical, not loose Dupont pins. | Pendulum L-004 and the loose sensor VCC (1.75 s → 5.1 s with no code change). |

## 2. If we use an ESP32

- **Never put a driver/servo input on a strapping pin** (GPIO 0, 2, 5, 12, 15). Eternal Pose 2026-08-29:
  GPIO12 pulled high at boot selected 1.8 V flash → "Failed to communicate with the flash chip", boot loop.
  Safe output pins for servos: 13, 14, 16–19, 21–23, 25–27, 32, 33.
- **Disconnect the hardware before uploading** if uploads fail (Eternal Pose 2026-08-28).
- Bluetooth needs Partition Scheme "Huge APP" and costs ~110 mA continuous.
- ESP32 servo PWM: use a dedicated library (ESP32Servo) or a PCA9685; `Servo.h` is AVR only.

## 3. If we use I2C (PCA9685, IMU)

- **When an I2C device doesn't answer, swap-test first**: put another known-good device on the same wires.
  Eternal Pose wasted many rounds on resistors and voltages; a dead MLX90393 was proven in one minute by swapping.
- Check whether the module already has pull-ups before adding resistors (Eternal Pose: it did).
- Keep sensor wires short and away from servo/motor leads; add 100 nF near noisy loads (Pendulum L-035).
- Firmware: per-axis sanity checks, reject exact-zero axes, I2C timeout + bus recovery, never put safety code behind `#if` (Pendulum L-003, L-011, L-015).
- No sensor on 5 V if the MCU is 3.3 V (Eternal Pose wiring warning).

## 4. Process

- **Start from the upstream structure and make it work first.** Add a mechanism only with a measured reason.
  Pendulum: every patch added to fix a symptom made things worse; stripping back to the textbook structure was the turning point.
- **Experiments, not simulation**, to choose values (step time, lift height, slider travel). One variable at a time, several runs per setting, a metric chosen beforehand.
- **Test in the final conditions early**: no USB cable. A cable pulls and steadies a 300 g robot (Pendulum §2.10).
- **Explain the plan before writing substantial code**; the user corrects understanding at that point.
- **Never change a component (quantity, size, material) without asking** (Eternal Pose rule).
- **Never rebuild an Excel file from scratch.** Use `load_workbook` and targeted edits, save to a temp file and then copy (Eternal Pose: rebuilding lost data).
- **Records from day one**: `CHANGELOG.md` (what + why, no code), `docs/lessons_log.md`
  (date · stage · what was seen · root cause · what we did · conclusion · files · status; never delete),
  and a next-revision wishlist.

## 5. Environment quirks

- Windows, console cp1255: reconfigure stdout to UTF-8 before printing Hebrew from Python.
- Projects live in OneDrive with no git.
- No numpy for the user's runtime tools (Pendulum console); the CAD tools in `tools/` are the exception.
- Arduino IDE doesn't reload files edited outside it: close and reopen after Claude edits a sketch (Eternal Pose).
- Opening the serial port resets an Uno (DTR): RAM-only values are lost on reconnect.
- Tk has no bidi; Hebrew UI strings need a reversal helper.
- Serial protocol: only extend lines at the end, never reorder; prefer value commands (`S1500;`) over repeated step keys.
