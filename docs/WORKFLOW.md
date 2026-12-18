# How we work on RobotDog

Agreed 2026-12-18. Goal: the project moves forward without going back, and what GitHub shows is
always the true current state.

## 1. Decide before acting

Every change (a part, a dimension, a mechanism, a pin) starts as an entry in
[`decisions.md`](decisions.md): the options, the choice, and why.
Only then update the source of truth:

| What changed | Update |
|---|---|
| A component | `RobotDog_Electronics.xlsx` (main sheet), then the schematic if wiring changes |
| Mechanics | the SOLIDWORKS model, then `tools/export_cad.py` for STEP/STL |
| Wiring or pins | `tools/schematic.py` → regenerate the PDF |

If a question is still open, the item stays **"עדיין לא הוזמן"** and nothing is ordered.

## 2. Requirements before shopping

Before searching for a part, write 3–4 must-haves in the Excel row (column "מפרט חשוב").
Example for the regulator: `≥ 5 A continuous · 2S input · 5–6 V out · switching`.
Check each listing against that line: if one item fails, skip the listing.

## 3. Close the work session

At the end of each session, write **"סגור יום"**. Claude then:

1. Checks that `CLAUDE.md`, the Excel, the README and `decisions.md` match what was decided today.
2. Commits with a clear message and pushes to GitHub.
3. Writes the next step at the top of the roadmap in the README.

## 3a. Working from the phone (computer off)

- Phone: Claude app → **Code** → repository `halel1234/RobotDog`. That session runs in the cloud
  and saves its changes to GitHub, not to OneDrive.
- Back at the computer, start with **"תמשוך מ-GitHub"**: Claude pulls those changes into the
  OneDrive folder before any other work.
- SOLIDWORKS and the local Excel file are computer-only. From the phone, record decisions and edit docs.

## 4. Excel edits

- Change only the blue input cells and the status dropdown in "מסך הזמנות".
- Anything else (rows, formulas, specs): ask Claude, who backs up the file first.

## 5. CAD file names

`V<version>_<assembly>_<part>.SLDPRT`, lowercase words with underscores.

| Today | Better |
|---|---|
| `Part1.SLDPRT` | `V3_leg_thigh.SLDPRT` |
| `whasher.SLDPRT` | `V3_leg_washer.SLDPRT` |
| `ASSEMBLY leg.SLDASM` | `V3_leg.SLDASM` |
| `all robot assembly.SLDASM` | `V3_robot.SLDASM` |

- Purchased parts (servo, insert, screws) live in `CAD/library/`.
- Rename **only inside SOLIDWORKS** (Rename in the FeatureManager tree, or Pack and Go),
  never in File Explorer, or the assembly links break.
- A new version gets a new folder (`CAD/V4/`); old versions are never deleted.
- **Renaming an assembly breaks in-context references** in its virtual parts (they remember the
  assembly name). Name assemblies correctly when they are created, or break/lock references first.
- Mirror one leg only (Mirror Components → opposite hand), then pattern it: one mirrored file
  (`MirrorV3_leg`, name kept as SOLIDWORKS made it). Mirrored parts do not inherit colours.
- Every printed part gets material **PLA** (in `Custom Materials`), so mass properties are real.

## 6. Tests before building

Keep doing what already works: a small proof of concept before committing to a design
(like the copper-tape board test). Record the result in `decisions.md`.
