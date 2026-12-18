import sys, numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.BRep import BRep_Tool
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
r=STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); shape=r.OneShape()
BRepMesh_IncrementalMesh(shape,0.8,False,0.5,True)
solids=[]; ex=TopExp_Explorer(shape,TopAbs_SOLID)
while ex.More(): solids.append(ex.Current()); ex.Next()
cols=plt.cm.tab20(np.linspace(0,1,max(len(solids),1)))
polys=[]
for si,so in enumerate(solids):
  fe=TopExp_Explorer(so,TopAbs_FACE)
  while fe.More():
    f=TopoDS.Face(fe.Current()); loc=TopLoc_Location()
    tri=BRep_Tool.Triangulation_s(f,loc)
    if tri:
      tr=loc.Transformation()
      pts=[tri.Node(i).Transformed(tr) for i in range(1,tri.NbNodes()+1)]
      P=np.array([[p.X(),p.Y(),p.Z()] for p in pts])
      for i in range(1,tri.NbTriangles()+1):
        a,b,c=tri.Triangle(i).Get(); polys.append((P[[a-1,b-1,c-1]],si))
    fe.Next()
allp=np.vstack([p for p,_ in polys]); mn,mx=allp.min(0),allp.max(0); ctr=(mn+mx)/2; R=(mx-mn).max()/2
views=[(20,-60,'iso'),(0,-90,'front (-Y)'),(0,0,'side (+X)'),(90,-90,'top')]
fig=plt.figure(figsize=(16,13))
for k,(el,az,t) in enumerate(views):
  ax=fig.add_subplot(2,2,k+1,projection='3d')
  pc=Poly3DCollection([p for p,_ in polys],facecolors=[cols[s] for _,s in polys],edgecolor='none',linewidth=0,alpha=1)
  ax.add_collection3d(pc)
  for i,a in enumerate('xyz'): getattr(ax,f'set_{a}lim')(ctr[i]-R,ctr[i]+R)
  ax.set_box_aspect((1,1,1)); ax.view_init(el,az); ax.set_title(t); ax.set_xlabel('X');ax.set_ylabel('Y');ax.set_zlabel('Z')
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=70)
print(len(solids),'solids')
