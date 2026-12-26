"""hunde.py q_a.npz a q_b.npz b : que tanto se mete la pieza a dentro de la b (profundidad por punto, por franjas de altura)"""
import bpy,sys,numpy as np,mathutils; from mathutils.bvhtree import BVHTree; from pule import pule,acomoda
def M(f,k):
    q=np.load(f); V=q['v'] if 'v' in q else q[k+'_v']; F=q['f'] if 'f' in q else q[k+'_t']; V=acomoda(k,V); V=pule(k,V,F) if F.shape[1]==4 else V; return V,[tuple(int(i) for i in r if i>=0) for r in F]
(a,fa),(b,fb)=M(sys.argv[1],sys.argv[2]),M(sys.argv[3],sys.argv[4]); T=BVHTree.FromPolygons(b.tolist(),fb); d=np.zeros(len(a))
for i,p in enumerate(a):
    v=mathutils.Vector(p); n=0; o=v; dr=mathutils.Vector((.577,.577,.577))
    while True:
        h=T.ray_cast(o,dr)
        if h[0] is None: break
        n+=1; o=h[0]+dr*1e-3
    if n%2: d[i]=T.find_nearest(v)[3]
for z in range(170,600,40):
    m=(a[:,2]>=z)&(a[:,2]<z+40); print(z,'dentro',int((d[m]>0).sum()),'de',int(m.sum()),'max',round(float(d[m].max(initial=0)),1), 'D',a[m][d[m]>0][:,1].min(initial=0).round(),a[m][d[m]>0][:,1].max(initial=0).round())
np.save('_hunde.npy',d)
