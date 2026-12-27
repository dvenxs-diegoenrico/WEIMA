"""choca.py q_a.npz pieza_a q_b.npz pieza_b : caras de dos piezas finales que se atraviesan"""
import bpy,sys,numpy as np; from mathutils.bvhtree import BVHTree; from pule import pule,acomoda
def M(f,k):
    q=np.load(f); V=q['v'] if 'v' in q else q[k+'_v']; F=q['f'] if 'f' in q else q[k+'_t']; V=acomoda(k,V); V=pule(k,V,F) if F.shape[1]==4 else V; return V,[tuple(int(i) for i in r if i>=0) for r in F]
(a,fa),(b,fb)=M(sys.argv[1],sys.argv[2]),M(sys.argv[3],sys.argv[4]); o=BVHTree.FromPolygons(a.tolist(),fa).overlap(BVHTree.FromPolygons(b.tolist(),fb)); c=np.array([a[list(fa[i])].mean(0) for i,_ in o]) if o else np.zeros((0,3))
print(sys.argv[2],'x',sys.argv[4],'pares',len(o),'zona',c.min(0).round() if len(c) else '',c.max(0).round() if len(c) else '')
