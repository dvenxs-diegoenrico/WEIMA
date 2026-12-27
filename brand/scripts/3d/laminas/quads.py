"""quad.py malla.npz pieza n_caras : remalla en cuadros"""
import os; SEM=int(os.environ.get("SEM","0"))
import bpy,sys,numpy as np,time
M=np.load(sys.argv[1]); k=sys.argv[2]; n=int(sys.argv[3]); V,T=M[k+'_v'],M[k+'_t']; bpy.ops.wm.read_factory_settings(use_empty=True); t0=time.time()
me=bpy.data.meshes.new(k); me.from_pydata((V/100).tolist(),[],T.tolist()); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4)
islas=[]; vis=set()
b.verts.ensure_lookup_table()
for v in b.verts:
    if v.index in vis: continue
    p=[v]; vis.add(v.index); c=[]
    while p:
        q=p.pop(); c.append(q)
        for e in q.link_edges:
            w=e.other_vert(q)
            if w.index not in vis: vis.add(w.index); p.append(w)
    islas.append(c)
mx=max(map(len,islas)); bmesh.ops.delete(b,geom=[v for c in islas if len(c)<mx*.05 for v in c],context='VERTS'); b.to_mesh(me); b.free()
d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,n*5/len(me.polygons)); bpy.ops.object.modifier_apply(modifier='d')
try: r=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=n,use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,seed=SEM)
except Exception as e: r=str(e)[:80]
if 'FINISHED' not in str(r):      # superficie que se toca a si misma: se rehace en voxel y se intenta de nuevo
    o.data.remesh_voxel_size=.018; bpy.ops.object.voxel_remesh(); r=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=n,use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,seed=SEM)
me=o.data; P=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)*100
# regresa los vertices a la superficie original
from mathutils.bvhtree import BVHTree; B=BVHTree.FromPolygons((V).tolist(),T.tolist()); 
import mathutils; P=np.array([B.find_nearest(mathutils.Vector(p))[0] for p in P])
Fc=[tuple(p.vertices) for p in me.polygons]; q4=sum(len(f)==4 for f in Fc); np.savez(f'q_{k}'+(sys.argv[4] if len(sys.argv)>4 else '')+'.npz',v=P,f=np.array([f if len(f)==4 else f+(-1,) for f in Fc]))
print('QUAD',k,r,len(Fc),'cuadros',round(100*q4/max(len(Fc),1)),'%',round(time.time()-t0),'s')
B2=BVHTree.FromPolygons(P.tolist(),Fc); d=np.array([B2.find_nearest(mathutils.Vector(p))[3] for p in V[::7]]); print('DESVIO',k,n,'max',round(d.max(),2),'p99.9',round(float(np.percentile(d,99.9)),2),'en',V[::7][d.argmax()].round())
