# prueba_cara.py r.blend carpeta : los gestos (parpado, ceja, boca, ojos) se mueven igual en GLB y FBX que en Blender
import bpy,sys,os,numpy as np
b,d=map(os.path.abspath,sys.argv[1:3]); FR=[0,9,30,72,112,133]
def act(a,n,f):
    ac=[x for x in bpy.data.actions if n in x.name][0]; a.animation_data_create(); a.animation_data.action=ac
    if a.animation_data.action_suitable_slots: a.animation_data.action_slot=a.animation_data.action_suitable_slots[0]
    return ac
def pts(n0=0):
    g=bpy.context.evaluated_depsgraph_get(); R={}
    for o in bpy.data.objects:
        if o.type=='MESH' and any(k in o.name.lower() for k in('cabeza','cara','parpados','ojos')) :
            e=o.evaluated_get(g); m=e.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); M=np.array(e.matrix_world); R[o.name]=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; e.to_mesh_clear()
    return R
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath=b)
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.show_viewport=False
    if o.name=='Capucha' and o.data.shape_keys: o.shape_key_clear()
fps=bpy.context.scene.render.fps; A=bpy.data.objects['Esqueleto']; act(A,'Gestos',0); ref={}
for f in FR: bpy.context.scene.frame_set(f); ref[f]=pts()
print('BLEND',{k:len(v) for k,v in ref[0].items()})
print('movimiento real por cuadro (u)',{f:{k:round(float(np.abs(ref[f][k]-ref[0][k]).max()*1302),1) for k in ref[0]} for f in FR})
for p,fn in((d+'/weima-esqueleto.glb',bpy.ops.import_scene.gltf),(d+'/fbx/weima-esqueleto.fbx',bpy.ops.import_scene.fbx)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=fps; fn(filepath=p); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    print(os.path.basename(p),[(o.name,o.data.shape_keys and len(o.data.shape_keys.key_blocks)-1) for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys],'acciones',[x.name for x in bpy.data.actions])
    ac=act(a,'Gestos',0)
    for o in bpy.data.objects:      # la accion de los gestos puede venir aparte por malla
        k=o.type=='MESH' and o.data.shape_keys
        if k:
            k.animation_data_create()
            for x in bpy.data.actions:
                if 'Gestos' in x.name and (p.endswith('glb') or any(w in x.name.lower() for w in(o.name.lower(),o.data.name.lower(),o.data.shape_keys.name.lower()))):
                    k.animation_data.action=x; s=k.animation_data.action_suitable_slots
                    if s:
                        q=[z for z in s if o.name.lower() in z.identifier.lower() or o.data.name.lower() in z.identifier.lower()]; k.animation_data.action_slot=(q or list(s))[0]; break
                    k.animation_data.action=None
    f0=int(round(ac.frame_range[0])); al=None
    for f in FR:
        bpy.context.scene.frame_set(f+f0); r=pts(); R=np.concatenate(list(r.values())); t=cKDTree(R); print(' cuadro',f,{k:round(float(t.query(v)[0].max()*1302),2) for k,v in ref[f].items()},'u de error maximo')
