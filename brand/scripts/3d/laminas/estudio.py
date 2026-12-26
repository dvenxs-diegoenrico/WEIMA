# estudio.py modelo.blend salida.png vista(a,el,cx,cz,an) ancho alto [muestras] : luz de estudio con tres luces suaves y piso, fondo cobalto o gris
import bpy,sys,math,mathutils,os; sys.path.insert(0,'.'); import espalda
B,S,v,W,H=sys.argv[1:6]; n=int(sys.argv[6]) if len(sys.argv)>6 else 48; fondo=sys.argv[7] if len(sys.argv)>7 else 'gris'; a,el,cx,cz,an=map(float,v.split(',')); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(B)); sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
espalda.pon(a)
if os.environ.get('LUZ','2')=='2': import materiales; materiales.mejora()
col={'gris':(.62,.585,.555,1),'cobalto':(0,.063,.497,1)}[fondo]
w=bpy.data.worlds.new('e'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.96,1); w.node_tree.nodes['Background'].inputs[1].default_value=.22
sc.render.engine='CYCLES'; sc.cycles.samples=n; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.view_settings.view_transform='AgX' if fondo=='gris' else 'Standard'; sc.view_settings.look='AgX - Medium High Contrast' if fondo=='gris' else 'None'
t,e=math.radians(a),math.radians(el); d=mathutils.Vector((-math.sin(t)*math.cos(e),-math.cos(t)*math.cos(e),math.sin(e))); r=mathutils.Vector((math.cos(t),-math.sin(t),0)); c=mathutils.Vector((0,0,1-(cz-40)/1302))+r*cx/1302
cd=bpy.data.cameras.new('c'); cd.lens=110; cd.sensor_width=36; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; L=an/1302*110/36*(1 if W>=H else 1); cam.location=c+d*L*(1 if int(W)>=int(H) else int(H)/int(W)*int(W)/int(H)); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cd.sensor_fit='HORIZONTAL'
up=mathutils.Vector((0,0,1)); m0=mathutils.Vector((0,0,.55))
LUCES=((d*1.6-r*1.7+up*1.5,1.5,34,(1,1,1)),(d*1.5+r*2.2+up*.5,1.8,9,(1,1,1)),(-d*1.8+r*.9+up*1.7,1.0,34,(1,1,1)),(-d*1.6-r*1.5+up*.9,.8,16,(1,1,1))) if os.environ.get('LUZ','2')!='2' else (
    (d*1.3-r*2.1+up*1.6,1.7,60,(1,.955,.9)),      # principal: caja suave grande, calida, arriba a la izquierda
    (d*1.6+r*2.3+up*.25,2.4,3.2,(.88,.94,1)),      # relleno frio y bajo: deja sombra con forma
    (-d*1.6+r*1.9+up*1.3,.6,120,(1,.97,.93)),      # contra por la derecha: recorta gorro y oreja
    (-d*1.8-r*1.5+up*1.2,.6,55,(.9,.95,1)),      # contra por la izquierda
    (up*2.6+d*.3,1.2,6,(1,1,1)))      # cenital suave para la coronilla
for p,s,en,cl in LUCES:
    l=bpy.data.lights.new('l','AREA'); l.size=s; l.energy=en; l.color=cl; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=m0+p; o.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler()
if os.environ.get('LUZ','2')=='2':
    w.node_tree.nodes['Background'].inputs[1].default_value=.05; sc.cycles.max_bounces=6; sc.view_settings.exposure=-.32; cd.dof.use_dof=True; cd.dof.focus_distance=(cam.location-(c-d*0+d*.16)).length; cd.dof.aperture_fstop=float(os.environ.get('FSTOP','9'))
# ciclorama
import numpy as np
N=24; P=[(-6+0*k,0) for k in range(0)]; pr=[(-8.,0.)]+[(2.6+1.2*math.sin(x),1.2-1.2*math.cos(x)) for x in np.linspace(0,math.pi/2,N)]+[(3.8,8.)]; V=[]; F=[]; f2=-mathutils.Vector((d.x,d.y,0)).normalized(); r2=r
for q,z in pr:
    for s in(-9,9): V.append(tuple(f2*q+r2*s+up*z))
for i in range(len(pr)-1): F.append((2*i,2*i+1,2*i+3,2*i+2))
z0=min((o.matrix_world@mathutils.Vector(b)).z for o in bpy.data.objects if o.type=='MESH' for b in o.bound_box); me=bpy.data.meshes.new('p'); me.from_pydata([(x,y,z+z0) for x,y,z in V],[],F); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o); m=bpy.data.materials.new('p'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=col; m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; me.materials.append(m)
sc.render.resolution_x=int(W); sc.render.resolution_y=int(H); sc.render.filepath=os.path.abspath(S); bpy.ops.render.render(write_still=True)
