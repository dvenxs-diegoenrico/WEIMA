"""imprime.py modelo.blend carpeta [alto_mm] : figura unida en un solo solido cerrado y piezas sueltas en STL (milimetros)"""
import bpy,sys,os,numpy as np,bmesh
b,d=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); mm=float(sys.argv[3]) if len(sys.argv)>3 else 200.; os.makedirs(d,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=b); sc=bpy.context.scene
M=[o for o in bpy.data.objects if o.type=='MESH']
def sel(L):
    for o in bpy.data.objects: o.select_set(o in L)
    bpy.context.view_layer.objects.active=L[0]
def stl(L,n): sel(L); bpy.ops.wm.stl_export(filepath=f'{d}/{n}.stl',export_selected_objects=True,global_scale=mm,forward_axis='NEGATIVE_Y',up_axis='Z')
def revisa(o):
    q=bmesh.new(); q.from_mesh(o.data); r=(len(q.faces),sum(e.is_boundary for e in q.edges),sum(len(e.link_faces)>2 for e in q.edges),q.calc_volume()*mm**3/1000); q.free(); return r
for o in M: stl([o],'pieza-'+o.name.lower())
C=[]
for o in M: c=o.copy(); c.data=o.data.copy(); c.shape_key_clear() if c.data.shape_keys else None; sc.collection.objects.link(c); C.append(c)
for o in C: [o.modifiers.remove(x) for x in list(o.modifiers) if x.type=='SUBSURF']      # el suavizado del render, puesto sobre el solido de 2 millones de puntos, agotaba la memoria y el STL salia vacio
sel(C); bpy.ops.object.join(); u=bpy.context.view_layer.objects.active; u.name='Solido'; u.data.remesh_voxel_size=.25/mm; u.data.remesh_voxel_adaptivity=0; bpy.ops.object.voxel_remesh()
# solo el cuerpo exterior: fuera burbujas internas
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); P=sorted(bpy.context.selected_objects,key=lambda o:-len(o.data.vertices)); u=P[0]; print('islas',[len(o.data.vertices) for o in P[:8]])
sel([u]); m=u.modifiers.new('d','DECIMATE'); m.ratio=min(1,500000/max(1,sum(len(p.vertices)-2 for p in u.data.polygons))); bpy.ops.object.modifier_apply(modifier='d'); print('caras, abiertas, no-manifold, cm3:',revisa(u)); stl([u],f'weima-solido-{int(mm)}mm')
for f in sorted(os.listdir(d)): print(f,round(os.path.getsize(f'{d}/{f}')/1e6,1),'MB')
import struct
for f in os.listdir(d):
    if f.endswith('.stl'): n=open(f'{d}/{f}','rb').read(84); assert len(n)==84 and struct.unpack('<I',n[80:])[0]*50+84==os.path.getsize(f'{d}/{f}')>84,'STL vacio o cortado: '+f
print('STL completos')
