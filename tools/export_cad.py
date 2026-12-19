"""Export each CAD version's assemblies to STEP and STL through the running SOLIDWORKS (COM API).

Usage: python tools/export_cad.py [NAME ...]   (SOLIDWORKS must be open; no names = all jobs)
Output: CAD/export/<version>/<name>.step and .stl (one STL per assembly, binary, mm),
        and CAD/export/<version>/print/<name>.3mf (printed parts only, for the slicer).
Docs that were already open stay open; docs this script opens are closed again.
"""
from pathlib import Path
import re
import sys
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "CAD" / "export"

JOBS = {  # output name -> source assembly
    "V1_leg": ROOT / "CAD/V1/leg.SLDASM",
    "V2_Assem1": ROOT / "CAD/V2/Assem1.SLDASM",
    "V2_Assem2": ROOT / "CAD/V2/Assem2.SLDASM",
    "V3_leg": ROOT / "CAD/V3/V3_leg.SLDASM",
    "V3_robot": ROOT / "CAD/V3/V3_robot.SLDASM",
    "MirrorV3_leg": ROOT / "CAD/V3/MirrorV3_leg.SLDASM",
}

SW_DOC_ASSEMBLY = 2
SW_STL_ONE_FILE = 72      # swUserPreferenceToggle_e.swSTLComponentsIntoOneFile
SW_STL_BINARY = 69        # swUserPreferenceToggle_e.swSTLBinaryFormat
SAVE_SILENT_COPY = 1 | 2  # swSaveAsOptions_Silent | swSaveAsOptions_Copy


def step_to_stl(step: Path, stl: Path) -> bool:
    """Fallback mesher (pip install cadquery-ocp) for when SOLIDWORKS refuses an STL export."""
    from OCP.STEPControl import STEPControl_Reader
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    reader = STEPControl_Reader()
    reader.ReadFile(str(step))
    reader.TransferRoots()
    shape = reader.OneShape()
    BRepMesh_IncrementalMesh(shape, 0.05, False, 0.3, True)
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    return bool(writer.Write(shape, str(stl)))


def hide_purchased(doc) -> list:
    """Hide bought parts: servos (CAD/library), Toolbox screws/nuts, spacers (*washer*)."""
    hidden = []
    for comp in doc.GetComponents(False) or ():
        path = comp.GetPathName  # late binding exposes this as a property
        path = (path() if callable(path) else path or "").lower()
        bought = "\\cad\\library\\" in path or "solidworks data" in path or "washer" in path
        if bought and comp.Visible:
            comp.Visible = 0
            hidden.append(comp)
    return hidden


def main() -> int:
    # GetActiveObject is unreliable with SOLIDWORKS; Dispatch attaches to the running instance,
    # or starts a hidden one. A hidden instance is always closed at the end, so it never keeps
    # the files locked (a lock makes the user's SOLIDWORKS open them read-only).
    import subprocess
    started = "SLDWORKS.exe" not in subprocess.run(["tasklist"], capture_output=True, text=True).stdout
    sw = win32.Dispatch("SldWorks.Application")
    if started:
        sw.Visible = False
    OUT.mkdir(parents=True, exist_ok=True)
    old = {k: sw.GetUserPreferenceToggle(k) for k in (SW_STL_ONE_FILE, SW_STL_BINARY)}
    sw.SetUserPreferenceToggle(SW_STL_ONE_FILE, True)
    sw.SetUserPreferenceToggle(SW_STL_BINARY, True)
    failed = 0
    try:
        wanted = sys.argv[1:] or list(JOBS)
        for name, src in JOBS.items():
            if name not in wanted:
                continue
            if not src.exists():
                print(f"SKIP {name}: {src} not found"); failed += 1; continue
            was_open = sw.GetOpenDocumentByName(str(src)) is not None
            doc = sw.OpenDoc(str(src), SW_DOC_ASSEMBLY)
            if doc is None:
                print(f"FAIL {name}: could not open"); failed += 1; continue
            doc.ForceRebuild3(False)
            for ext in ("step", "stl", "3mf"):
                folder = OUT / re.search(r"V\d+", name).group(0)  # V1 / V2 / V3 ...
                if ext == "3mf":
                    folder = folder / "print"
                folder.mkdir(parents=True, exist_ok=True)
                target = folder / f"{name}.{ext}"
                hidden = hide_purchased(doc) if ext == "3mf" else []  # 3MF = printed parts only
                try:
                    ok = doc.SaveAs3(str(target), 0, SAVE_SILENT_COPY) == 0 and target.exists()
                except Exception as e:  # SOLIDWORKS can throw on a single export
                    print(f"     {e}")
                    ok = False
                if not ok and ext == "stl" and (folder / f"{name}.step").exists():
                    ok = step_to_stl(folder / f"{name}.step", target)
                    print(f"{'OK  ' if ok else 'FAIL'} {target.relative_to(ROOT)} (from STEP)")
                for comp in hidden:
                    comp.Visible = 1
                print(f"{'OK  ' if ok else 'FAIL'} {target.relative_to(ROOT)}")
                failed += not ok
            if not was_open:
                sw.CloseDoc(doc.GetTitle)
    finally:
        for k, v in old.items():
            sw.SetUserPreferenceToggle(k, v)
        if started:
            sw.ExitApp()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
