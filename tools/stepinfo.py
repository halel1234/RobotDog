import sys
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_ChildIterator, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopLoc import TopLoc_Location

doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True)
r.ReadFile(sys.argv[1]); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

def name(l):
    a = TDataStd_Name()
    if l.FindAttribute(TDataStd_Name.GetID_s(), a): return a.Get().ToExtString()
    return "?"
def info(shape):
    b = Bnd_Box(); BRepBndLib.Add_s(shape, b, True)
    mn=b.CornerMin(); mx=b.CornerMax(); x0,y0,z0,x1,y1,z1 = mn.X(),mn.Y(),mn.Z(),mx.X(),mx.Y(),mx.Z()
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(shape, p)
    return (x0,y0,z0,x1,y1,z1), p.Mass()
def walk(l, loc, depth):
    from OCP.TopLoc import TopLoc_Location
    ref = l
    if st.IsReference_s(l):
        from OCP.TDF import TDF_Label
        ref = TDF_Label(); st.GetReferredShape_s(l, ref)
        loc = loc.Multiplied(st.GetLocation_s(l))
    nm = name(l) if st.IsReference_s(l) else name(ref)
    if st.IsAssembly_s(ref):
        print("  "*depth + f"[ASM] {nm}")
        it = TDF_ChildIterator(ref, False)
        while it.More():
            c = it.Value()
            if st.IsComponent_s(c): walk(c, loc, depth+1)
            it.Next()
    else:
        s = st.GetShape_s(ref).Moved(loc)
        (x0,y0,z0,x1,y1,z1), v = info(s)
        print("  "*depth + f"{nm}: size {x1-x0:.1f} x {y1-y0:.1f} x {z1-z0:.1f} mm | min({x0:.0f},{y0:.0f},{z0:.0f}) max({x1:.0f},{y1:.0f},{z1:.0f}) | vol {v/1000:.2f} cm3")
it = TDF_ChildIterator(st.Label(), False)
while it.More():
    l = it.Value(); it.Next()
    if not st.IsFree_s(l) or not st.IsAssembly_s(l): continue
    walk(l, TopLoc_Location(), 0)
    (x0,y0,z0,x1,y1,z1), v = info(st.GetShape_s(l))
    print(f"OVERALL: {x1-x0:.1f} x {y1-y0:.1f} x {z1-z0:.1f} mm")
