"""entrega_esq.py esqueleto.blend carpeta : GLB y FBX con huesos y animaciones; los reabre y compara la pose deformada"""
import bpy,sys,os,shutil,bmesh,numpy as np
b_,d=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); shutil.rmtree(d,ignore_errors=True); os.makedirs(d); bpy.ops.wm.open_mainfile(filepath=b_); O=bpy.data.objects; q=0
for o in list(O):
    if o.type not in('MESH','ARMATURE'): O.remove(o); continue
    if o.type=='MESH':
        if o.data.shape_keys and o.name=='Capucha': o.shape_key_clear()
        b=bmesh.new(); b.from_mesh(o.data); q+=len(b.faces); print('PIEZA',o.name,len(b.faces),'abiertas',sum(e.is_boundary for e in b.edges),'no-manifold',sum(len(e.link_faces)>2 for e in b.edges),'influencias max',max(len(v.groups) for v in o.data.vertices)); b.free()
print('TOTAL',q)
def mide(arm,ac,f):
    arm.animation_data_create(); arm.animation_data.action=ac
    if hasattr(arm.animation_data,'action_suitable_slots') and ac and arm.animation_data.action_suitable_slots: arm.animation_data.action_slot=arm.animation_data.action_suitable_slots[0]
    bpy.context.scene.frame_set(f); g=bpy.context.evaluated_depsgraph_get(); R={}
    for o in bpy.data.objects:
        if o.type=='MESH' and o.find_armature():
            e=o.evaluated_get(g); c=np.empty(len(e.data.vertices)*3); e.data.vertices.foreach_get('co',c); c=c.reshape(-1,3)@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3]; R[o.name.split('.')[0]]=(c.min(0),c.max(0))
    return R
A=O['Esqueleto']; ref=mide(A,bpy.data.actions['Camina'],6); fps=bpy.context.scene.render.fps
for p in A.pose.bones: p.matrix_basis.identity()
A.animation_data.action=None
bpy.ops.export_scene.gltf(filepath=d+'/weima-esqueleto.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=88,export_animation_mode='ACTIONS',export_influence_nb=4,export_skins=True)
f=d+'/fbx'; os.makedirs(f)
for i in bpy.data.images:
    if i.size[0]: i.filepath_raw=os.path.join(f,i.name+'.png'); i.file_format='PNG'; i.save()
    if i.size[0]>=2048:      # mapas grandes en JPG de alta calidad sin recorte de color: el zip cabe en GitHub
        from PIL import Image as Im_; p_=os.path.join(f,i.name+'.png'); j_=p_[:-3]+'jpg'; Im_.open(p_).convert('RGB').save(j_,quality=95,subsampling=0); os.remove(p_); i.filepath_raw=j_; i.file_format='JPEG'; i.unpack(method='REMOVE') if i.packed_file else None; i.source='FILE'; i.reload()
for o in O:      # con el suavizado puesto, el FBX pierde los gestos
    for m in [m for m in o.modifiers if m.type=='SUBSURF']: o.modifiers.remove(m)
bpy.ops.export_scene.fbx(bake_anim_simplify_factor=0,filepath=f+'/weima-esqueleto.fbx',path_mode='RELATIVE',object_types={'MESH','ARMATURE'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,mesh_smooth_type='FACE')
for p,fn in((d+'/weima-esqueleto.glb',bpy.ops.import_scene.gltf),(f+'/weima-esqueleto.fbx',bpy.ops.import_scene.fbx)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=fps; fn(filepath=p); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ac=[x for x in bpy.data.actions if 'Camina' in x.name][0]; f0=int(round(ac.frame_range[0])); r=mide(a,ac,6+f0); e={k:round(float(max(np.abs(r[k][0]-ref[k][0]).max(),np.abs(r[k][1]-ref[k][1]).max()))*100,2) for k in ref if k in r}
    print('REABRE',os.path.basename(p),round(os.path.getsize(p)/1e6,1),'MB huesos',len(a.data.bones),'piezas',len(r),'animaciones',[x.name for x in bpy.data.actions],'diferencia de pose en % de la altura',e)
