"""metro_render.py metro.blend modelo.blend salida.png [ancho alto muestras] : Weima en el anden, tren pasando con barrido y hojas volando"""
import bpy,sys,os,math; from mathutils import Vector; sys.path.insert(0,'.')
ME,MO,S=sys.argv[1:4]; W,H,mu=[int(x) for x in (sys.argv[4:7] if len(sys.argv)>6 else (1680,720,96))]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ME)); sc=bpy.context.scene
with bpy.data.libraries.load(os.path.abspath(MO)) as (a,b): b.objects=[n for n in a.objects]
for o in b.objects:
    if o and o.type=='MESH': sc.collection.objects.link(o)
    elif o: bpy.data.objects.remove(o)
import materiales; materiales.mejora()
k=bpy.data.objects.get('Capucha'); 
if k and k.data.shape_keys and 'Espalda' in k.data.shape_keys.key_blocks: k.data.shape_keys.key_blocks['Espalda'].value=0
E=lambda n,d:float(os.environ.get(n,d))
cd=bpy.data.cameras.new('Camara'); cd.lens=E('LENTE',30); cd.sensor_width=36; cam=bpy.data.objects.new('Camara',cd); sc.collection.objects.link(cam); sc.camera=cam; p=Vector((E('CX',-.3),E('CY',-4.25),E('CZ',.50))); t=Vector((E('TX',.12),0.9,E('TZ',.74))); cam.location=p; cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cd.dof.use_dof=True; cd.dof.focus_distance=(Vector((0,0,.6))-p).length; cd.dof.aperture_fstop=E('FSTOP',4.)
# luz calida de acento desde el tunel y relleno suave de frente
# luces de acento: calida desde el tunel y el tren, contra fria desde el muro, y una principal suave que baja de las lamparas sobre Weima
for loc,en,cl,sz,tg in(((.35,-.9,2.0),E('PRINC',85),(.9,.96,1),.9,(0,0,.55)),((1.5,-1.3,1.0),E('CALIDA',85),(1,.66,.36),.7,(0,0,.6)),((1.35,1.7,1.5),120,(1,.78,.5),.5,(0,0,.7)),((-1.7,1.3,1.7),70,(.75,.88,1),.6,(0,0,.7)),((-1.0,-3.6,.9),E('RELL',3.5),(.85,.92,1),2.,(0,0,.5))):
    l=bpy.data.lights.new('Acento','AREA'); l.size=sz; l.energy=en; l.color=cl; o=bpy.data.objects.new('Acento',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
tr=bpy.data.objects['Tren']; v=E('VEL',.55); sc.frame_set(1)
for f in(0,1,2): tr.location.y=E('TREN',-3.)+v*(f-1); tr.keyframe_insert('location',frame=f)
for o in bpy.data.collections['Hojas'].objects:
    if o.location.z<.08: continue
    y0,z0,r0=o.location.y,o.location.z,o.rotation_euler.copy()
    for f in(0,1,2): o.location.y=y0+.035*(f-1); o.location.z=z0+.012*(f-1); o.rotation_euler=(r0.x+.05*(f-1),r0.y+.03*(f-1),r0.z); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
for a in bpy.data.actions:
    for fc in (a.fcurves if hasattr(a,'fcurves') else []): 
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
sc.render.engine='CYCLES'; sc.cycles.samples=mu; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.volume_bounces=1; sc.cycles.volume_step_rate=2.5; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=E('OBT',.9); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=E('EXP',-.25)
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.frame_set(1); sc.render.filepath=os.path.abspath(S); bpy.ops.render.render(write_still=True)
if os.environ.get('GUARDA'): bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['GUARDA']),compress=True)
