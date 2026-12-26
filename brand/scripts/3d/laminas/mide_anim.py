"""mide_anim.py x.blend : patinaje de pies, altura de suela, saltos entre cuadros y cierre del ciclo, sobre la malla real"""
import bpy,sys,os,numpy as np
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); sc=bpy.context.scene; O=bpy.data.objects; A=O['Esqueleto']
for o in O:
    for m in getattr(o,'modifiers',[]):
        if m.type=='SUBSURF': m.show_viewport=False
    if o.type=='MESH' and o.name not in('TenisD','TenisI','Cabeza','OrejaI','OrejaD','Capucha'): o.hide_viewport=True
def co(n):
    e=O[n].evaluated_get(bpy.context.evaluated_depsgraph_get()); c=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',c); return c.reshape(-1,3)*1302
for n in sys.argv[2:] or ('Camina','Reposo','Gestos'):
    A.animation_data.action=bpy.data.actions[n]; T=int(A.animation_data.action.frame_range[1]); R={}
    for f in range(T+1):
        sc.frame_set(f)
        for q in('TenisD','TenisI','OrejaI','OrejaD','Cabeza'): c=co(q); R.setdefault(q,[]).append(c[::7])
    R={k:np.array(v) for k,v in R.items()}; print(n,T,'cierre',{k:round(float(np.abs(v[0]-v[-1]).max()),2) for k,v in R.items()})
    for q in('TenisD','TenisI'):
        P=R[q]; z=P[...,2].min(1); su=P[0,:,2]<P[0,:,2].min()+6; toca=(P[:-1,:,2]<2.5)&(P[1:,:,2]<2.5)&su; d=P[1:]-P[:-1]
        if n=='Camina': vy=2*50/.62/28; d=d-np.array([0,vy,0])      # al caminar en su lugar el piso corre hacia atras
        s=np.linalg.norm(d[...,:2],axis=-1); print('  ',q,'suela min',round(float(z.min()),1),'max',round(float(z.max()),1),'| patina: tipico',round(float(np.median(s[toca])),2),'max',round(float(np.percentile(s[toca],99)),2),'u/cuadro; cuadros sin contacto',int((~toca.any(1)).sum()))
    for q in('OrejaI','Cabeza'): v=np.diff(R[q],axis=0); a=np.diff(np.r_[v,v[:2]],axis=0); print('  ',q,'vel max',round(float(np.linalg.norm(v,axis=-1).max()),1),'acel max',round(float(np.linalg.norm(a,axis=-1).max()),1))
