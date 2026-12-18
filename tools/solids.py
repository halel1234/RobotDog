import sys
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
r=STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); s=r.OneShape()
ex=TopExp_Explorer(s,TopAbs_SOLID); rows=[]
while ex.More():
  so=ex.Current(); b=Bnd_Box(); BRepBndLib.Add_s(so,b,True); mn,mx=b.CornerMin(),b.CornerMax()
  p=GProp_GProps(); BRepGProp.VolumeProperties_s(so,p); c=p.CentreOfMass()
  d=sorted([mx.X()-mn.X(),mx.Y()-mn.Y(),mx.Z()-mn.Z()],reverse=True)
  rows.append((round(d[0],1),round(d[1],1),round(d[2],1),round(p.Mass()/1000,2),round(c.X()),round(c.Y()),round(c.Z())))
  ex.Next()
from collections import Counter
for k,v in sorted(Counter((r[:4]) for r in rows).items(), key=lambda kv:-kv[0][3]):
  print(f"{v}x  dims(sorted) {k[0]}x{k[1]}x{k[2]} mm  vol {k[3]} cm3")
