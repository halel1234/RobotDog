"""Export each CAD version's assemblies to STEP and STL through the running SOLIDWORKS (COM API).

Usage: python tools/export_cad.py            (SOLIDWORKS must be open)
Output: CAD/export/<name>.step and <name>.stl (one STL per assembly, binary, mm).
Docs that were already open stay open; docs this script opens are closed again.
"""
from pathlib import Path
import sys
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "CAD" / "export"

JOBS = {  # output name -> source assembly
    "V1_leg": ROOT / "CAD/V1/leg.SLDASM",
    "V2_Assem1": ROOT / "CAD/V2/Assem1.SLDASM",
    "V2_Assem2": ROOT / "CAD/V2/Assem2.SLDASM",
    "V3_leg": ROOT / "CAD/V3/ASSEMBLY leg.SLDASM",
    "V3_robot": ROOT / "CAD/V3/all robot assembly.SLDASM",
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


def main() -> int:
    sw = win32.GetActiveObject("SldWorks.Application")
    OUT.mkdir(parents=True, exist_ok=True)
    old = {k: sw.GetUserPreferenceToggle(k) for k in (SW_STL_ONE_FILE, SW_STL_BINARY)}
    sw.SetUserPreferenceToggle(SW_STL_ONE_FILE, True)
    sw.SetUserPreferenceToggle(SW_STL_BINARY, True)
    failed = 0
    try:
        for name, src in JOBS.items():
            if not src.exists():
                print(f"SKIP {name}: {src} not found"); failed += 1; continue
            was_open = sw.GetOpenDocumentByName(str(src)) is not None
            doc = sw.OpenDoc(str(src), SW_DOC_ASSEMBLY)
            if doc is None:
                print(f"FAIL {name}: could not open"); failed += 1; continue
            doc.ForceRebuild3(False)
            for ext in ("step", "stl"):
                target = OUT / f"{name}.{ext}"
                try:
                    ok = doc.SaveAs3(str(target), 0, SAVE_SILENT_COPY) == 0 and target.exists()
                except Exception as e:  # SOLIDWORKS can throw on a single export
                    print(f"     {e}")
                    ok = False
                if not ok and ext == "stl" and (OUT / f"{name}.step").exists():
                    ok = step_to_stl(OUT / f"{name}.step", target)
                    print(f"{'OK  ' if ok else 'FAIL'} {target.relative_to(ROOT)} (from STEP)")
                print(f"{'OK  ' if ok else 'FAIL'} {target.relative_to(ROOT)}")
                failed += not ok
            if not was_open:
                sw.CloseDoc(doc.GetTitle)
    finally:
        for k, v in old.items():
            sw.SetUserPreferenceToggle(k, v)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
