"""giro.py modelo.blend carpeta k0 k1 [px] [muestras] : giro de 60 vistas (una cada 6 grados) con luz de estudio y fondo transparente, para la hoja de cuadros del sitio.
La camara y las luces giran juntas alrededor de la figura, asi la luz queda fija en pantalla."""
import bpy,sys,math,mathutils,os; sys.path.insert(0,'.'); import espalda,materiales
B,D_,k0,k1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); px=int(sys.argv[5]) if len(sys.argv)>5 else 660; mu=int(sys.argv[6]) if len(sys.argv)>6 else 72; cz,an=662,1407
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(B)); sc=bpy.context.scene; os.makedirs(D_,exist_ok=True); materiales.mejora()
w=bpy.data.worlds.new('e'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.96,1); w.node_tree.nodes['Background'].inputs[1].default_value=.16
sc.render.engine='CYCLES'; sc.cycles.samples=mu; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.film_transparent=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.05; sc.render.image_settings.color_mode='RGBA'; sc.render.resolution_x=px; sc.render.resolution_y=int(px*600/440)
up=mathutils.Vector((0,0,1)); m0=mathutils.Vector((0,0,.55))
for k in range(k0,k1):
    a=6*k
    for o in list(bpy.data.objects):
        if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
    espalda.pon(a%360); t,e=math.radians(a),math.radians(4); d=mathutils.Vector((-math.sin(t)*math.cos(e),-math.cos(t)*math.cos(e),math.sin(e))); r=mathutils.Vector((math.cos(t),-math.sin(t),0)); c=mathutils.Vector((0,0,1-(cz-40)/1302))
    cd=bpy.data.cameras.new('c'); cd.lens=110; cd.sensor_height=36; cd.sensor_fit='VERTICAL'; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cam.location=c+d*(an/1302*110/36); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    for p,s,en,cl in((d*1.3-r*2.1+up*1.6,1.7,60,(1,.955,.9)),(d*1.6+r*2.3+up*.25,2.4,11,(.88,.94,1)),(-d*1.6+r*1.9+up*1.3,.6,120,(1,.97,.93)),(-d*1.8-r*1.5+up*1.2,.6,55,(.9,.95,1)),(up*2.6+d*.3,1.2,6,(1,1,1))):
        l=bpy.data.lights.new('l','AREA'); l.size=s; l.energy=en; l.color=cl; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=m0+p; o.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.abspath(f'{D_}/g_{k:02d}.png'); bpy.ops.render.render(write_still=True)
print('FIN',k0,k1)
