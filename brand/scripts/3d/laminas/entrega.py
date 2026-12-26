"""entrega.py modelo.blend carpeta : GLB, GLB web, FBX y OBJ con texturas; revisa la malla y vuelve a abrir cada archivo"""
import bpy,sys,os,bmesh,shutil,zipfile
b_,d=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); os.makedirs(d,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=b_); q=t=0
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o); continue
    b=bmesh.new(); b.from_mesh(o.data); n4=sum(len(f.verts)==4 for f in b.faces); q+=len(b.faces); t+=n4; print('PIEZA',o.name,len(b.faces),'cuadros',n4,'abiertas',sum(e.is_boundary for e in b.edges),'no-manifold',sum(len(e.link_faces)>2 for e in b.edges)); b.free()
print('TOTAL',q,'cuadros',t); f=os.path.join(d,'fbx-obj'); shutil.rmtree(f,ignore_errors=True); os.makedirs(f)
bpy.ops.export_scene.gltf(filepath=d+'/weima-modelo.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=88)
for i in bpy.data.images:
    if i.size[0]: i.filepath_raw=os.path.join(f,i.name+'.png'); i.file_format='PNG'; i.save()
    if i.size[0]>=2048:      # mapas grandes en JPG de alta calidad sin recorte de color: el zip cabe en GitHub
        from PIL import Image as Im_; p_=os.path.join(f,i.name+'.png'); j_=p_[:-3]+'jpg'; Im_.open(p_).convert('RGB').save(j_,quality=95,subsampling=0); os.remove(p_); i.filepath_raw=j_; i.file_format='JPEG'; i.unpack(method='REMOVE') if i.packed_file else None; i.source='FILE'; i.reload()
bpy.ops.export_scene.fbx(filepath=f+'/weima.fbx',path_mode='RELATIVE',axis_forward='Z',axis_up='Y',object_types={'MESH'},mesh_smooth_type='FACE')
bpy.ops.wm.obj_export(filepath=f+'/weima.obj',path_mode='RELATIVE',forward_axis='Z',up_axis='Y')
for i in bpy.data.images:
    if i.size[0]>512: i.scale(i.size[0]//2,i.size[1]//2)
bpy.ops.export_scene.gltf(filepath=d+'/weima-modelo-web.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=86)
for p,fn in ((d+'/weima-modelo.glb',bpy.ops.import_scene.gltf),(d+'/weima-modelo-web.glb',bpy.ops.import_scene.gltf),(f+'/weima.fbx',bpy.ops.import_scene.fbx),(f+'/weima.obj',bpy.ops.wm.obj_import)):
    bpy.ops.wm.read_factory_settings(use_empty=True); fn(filepath=p); m=[o for o in bpy.data.objects if o.type=='MESH']; print('REABRE',os.path.basename(p),len(m),'piezas',sum(len(o.data.polygons) for o in m),'caras',round(os.path.getsize(p)/1e6,2),'MB alto',round(max((o.matrix_world@v.co).z for o in m for v in o.data.vertices)-min((o.matrix_world@v.co).z for o in m for v in o.data.vertices),3),'imagenes',len([i for i in bpy.data.images if i.size[0]]))
