# RobotDog — portfolio plan

Approved by the user on 2026-12-18.

## Why
RobotDog is also the user's showcase project. Someone who opens it should quickly see what was
built, which engineering decisions were made and why, and be able to open the files.

## Goals
- Every document matches the current design (no stale parts or numbers).
- A visitor can understand the project in two minutes from one front page.
- The history of the work is visible (versions, decisions).
- CAD can be opened without SOLIDWORKS.

## Non-goals
- No new hardware or parts beyond what the user decides.
- CAD versions are never deleted (the user keeps all of them).

## Approaches considered
1. **Public GitHub repo + English README (picked).** The standard place employers look; shows history.
2. A personal website page. Nicer looking, but more work and no history; can link to the repo later.
3. A PDF report only. Easy to send, but static and goes stale.

## Steps
- [x] 1. Bring `CLAUDE.md` and the Excel up to date (8 servos, UBEC 7A 5 V, 1500 mAh XT60) — 2026-12-18.
- [x] 2. Git repo + private GitHub repo github.com/halel1234/RobotDog (public once the README is ready) — 2026-12-18.
- [x] 3. Write `README.md` in English: photo/GIF on top, what it is, key decisions, BOM, schematic,
       challenges, credit to James Bruton (MIT).
- [x] 4. Add `docs/decisions.md`: one entry per decision with its reason (e.g. 5 V vs 6 V).
- [x] 5. Export each CAD version to STEP + STL next to the SOLIDWORKS files.
- [x] 6. CAD V1 copied into `CAD/V1` with references repointed through the SOLIDWORKS API — 2026-12-18. Originals in the root and `CAD/` still in place.

## Open questions (the user's)
- Where will the project be shown (GitHub, LinkedIn, CV)? This sets public/private and language.
