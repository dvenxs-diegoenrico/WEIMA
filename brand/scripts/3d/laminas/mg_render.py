"""mg_render.py x.blend carpeta accion angulo f0 f1 paso px muestras [cx,cz,an] : cuadros con luz de estudio y fondo transparente, para componer motion graphics"""
import bpy,sys,math,mathutils,os; sys.path.insert(0,'.'); import espalda
B,D_,AN,a,f0,f1,pa,px,mu=sys.argv[1:10]; a,f0,f1,pa,px,mu=[int(x) for x in (a,f0,f1,pa,px,mu)]; cx,cz,an=[float(x) for x in (sys.argv[10] if len(sys.argv)>10 else '0,690,1500').split(',')]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(B)); sc=bpy.context.scene; os.makedirs(D_,exist_ok=True)
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
A=bpy.data.objects['Esqueleto']; A.hide_render=True; ac=bpy.data.actions[AN]; A.animation_data_create(); A.animation_data.action=ac; A.animation_data.action_slot=ac.slots[0]; espalda.pon(a)
if 'Patineta' in bpy.data.collections: [setattr(o,'hide_render',AN not in('Patina','Pose Patineta')) for o in bpy.data.collections['Patineta'].objects]
w=bpy.data.worlds.new('e'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.96,1); w.node_tree.nodes['Background'].inputs[1].default_value=.30
sc.render.engine='CYCLES'; sc.cycles.samples=mu; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.film_transparent=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.color_mode='RGBA'
t,e=math.radians(a),math.radians(4); d=mathutils.Vector((-math.sin(t)*math.cos(e),-math.cos(t)*math.cos(e),math.sin(e))); r=mathutils.Vector((math.cos(t),-math.sin(t),0)); up=mathutils.Vector((0,0,1)); c=mathutils.Vector((0,0,1-(cz-40)/1302))+r*cx/1302
cd=bpy.data.cameras.new('c'); cd.lens=110; cd.sensor_height=36; cd.sensor_fit='VERTICAL'; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cam.location=c+d*(an/1302*110/36); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
m0=mathutils.Vector((0,0,.55))
import materiales; materiales.mejora(); w.node_tree.nodes['Background'].inputs[1].default_value=.16; sc.cycles.max_bounces=5; sc.view_settings.exposure=.05
for p,s,en,cl in((d*1.3-r*2.1+up*1.6,1.7,60,(1,.955,.9)),(d*1.6+r*2.3+up*.25,2.4,11,(.88,.94,1)),(-d*1.6+r*1.9+up*1.3,.6,120,(1,.97,.93)),(-d*1.8-r*1.5+up*1.2,.6,55,(.9,.95,1)),(up*2.6+d*.3,1.2,6,(1,1,1))):
    l=bpy.data.lights.new('l','AREA'); l.size=s; l.energy=en; l.color=cl; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=m0+p; o.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=px; sc.render.resolution_y=int(px*1.25)
for f in range(f0,f1,pa):
    sc.frame_set(f); sc.render.filepath=os.path.abspath(f'{D_}/{AN}_{f:03d}.png'); bpy.ops.render.render(write_still=True)
