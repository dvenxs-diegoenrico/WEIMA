"""metro_clase.py metro.blend salida.blend : acabado de render del anden encima de la escena hecha por metro.py.
Piso pulido y humedo (refleja tren y lamparas), charco con ondas y causticas, oclusion ambiental en juntas, esmalte con capa en acero pintado y madera,
borde fresnel en el acero del tren, y un foco con sombra suave que cruza el charco."""
import bpy,sys,os,math,bmesh,numpy as np; from mathutils import Vector,noise
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); sc=bpy.context.scene; O=bpy.data.objects; MA=bpy.data.materials
def P(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mult(nt,sock,f):      # multiplica lo que entra a un socket
    N,L=nt.nodes,nt.links; x=N.new('ShaderNodeMath'); x.operation='MULTIPLY'; x.inputs[1].default_value=f
    if sock.links: L.new(sock.links[0].from_socket,x.inputs[0])
    else: x.inputs[0].default_value=sock.default_value
    L.new(x.outputs[0],sock)
def oclusion(m,fu=.6,dist=.12):
    nt=m.node_tree; N,L=nt.nodes,nt.links; bc=P(m).inputs['Base Color']; ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=dist; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=fu
    if bc.links: s=bc.links[0].from_socket; L.new(s,mx.inputs[6]); L.new(s,ao.inputs['Color'])
    else: mx.inputs[6].default_value=bc.default_value
    L.new(ao.outputs['AO'],mx.inputs[7]); L.new(mx.outputs[2],bc)
def fresnel(m,fu=.3,col=(.8,.9,1,1)):
    nt=m.node_tree; N,L=nt.nodes,nt.links; I=P(m).inputs; lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.2; pw=N.new('ShaderNodeMath'); pw.operation='POWER'; L.new(lw.outputs['Facing'],pw.inputs[0]); pw.inputs[1].default_value=3; fz=N.new('ShaderNodeMath'); fz.operation='MULTIPLY'; L.new(pw.outputs[0],fz.inputs[0]); fz.inputs[1].default_value=fu
    if not I['Emission Strength'].links and I['Emission Strength'].default_value==0: L.new(fz.outputs[0],I['Emission Strength']); I['Emission Color'].default_value=col
hechos=[]
for m in MA:
    if not m.use_nodes or not m.name.startswith('Metro ') or m.get('clase') or m.name in('Metro Neblina','Metro Tubo'): continue
    n=m.name[6:]; I=P(m).inputs
    if I['Emission Strength'].default_value>0 or I['Emission Strength'].links: continue
    oclusion(m,.65 if 'zulejo' in n or n in('Piso','Techo') else .5)
    if n=='Piso': mult(m.node_tree,I['Roughness'],.55); I['Coat Weight'].default_value=.55; I['Coat Roughness'].default_value=.06; I['Coat IOR'].default_value=1.4      # piso recien trapeado: refleja tren y lamparas
    elif 'cero rojo' in n or n in('Amarillo','Bote','Negro'): I['Coat Weight'].default_value=.35; I['Coat Roughness'].default_value=.18      # esmalte
    elif 'adera' in n: I['Coat Weight'].default_value=.25; I['Coat Roughness'].default_value=.25      # barniz
    if 'nox' in n or 'cero liso' in n or 'del tren' in n: fresnel(m,.35)
    m['clase']=1; hechos.append(n)
print('materiales:',hechos)
# --- charco con ondas de verdad (las causticas de Cycles piden geometria, no relieve pintado)
cx,cy,rx,ry=.62,-1.55,.62,.95; nseg=120; bm=bmesh.new(); g=bmesh.ops.create_grid(bm,x_segments=nseg,y_segments=nseg,size=1)
for v in bm.verts:
    x,y=v.co.x,v.co.y; a=math.atan2(y,x); r=math.hypot(x,y); borde=.78+.16*noise.noise(Vector((math.cos(a)*1.3,math.sin(a)*1.3,3.1)))+.05*math.sin(a*5); t=max(0,1-r/borde)
    v.co.z=(.002+.00035*noise.noise(Vector((x*5,y*5,.5)))+.00018*math.sin(r*24))*min(1,t*9) if t>0 else -1
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<0],context='VERTS')      # una sola cara de agua sobre el piso: con espesor se veia como gel
me=bpy.data.meshes.new('Charco'); bm.to_mesh(me); bm.free(); ch=bpy.data.objects.new('Charco',me); bpy.data.collections['Anden'].objects.link(ch); ch.location=(cx,cy,.0008); ch.scale=(rx,ry,1); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
ag=bpy.data.materials.new('Metro Agua'); ag.use_nodes=True; I=P(ag).inputs; I['Base Color'].default_value=(.92,.96,.97,1); I['Roughness'].default_value=.0; I['Transmission Weight'].default_value=1; I['IOR'].default_value=1.333; ag['clase']=1; me.materials.append(ag)
# el agua no le hace sombra al piso: para los rayos de sombra es transparente (si no, el charco sale como mancha oscura)
nt=ag.node_tree; so=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); lp=nt.nodes.new('ShaderNodeLightPath'); mxs=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Shadow Ray'],mxs.inputs[0]); nt.links.new(P(ag).outputs[0],mxs.inputs[1]); nt.links.new(tr.outputs[0],mxs.inputs[2]); nt.links.new(mxs.outputs[0],so.inputs['Surface'])
ch.cycles.is_caustics_caster=True
for o in bpy.data.collections['Anden'].objects:
    if o.name.startswith('Piso'): o.cycles.is_caustics_receiver=True
# --- foco del techo: sombra suave con direccion y la luz que hace las causticas
l=bpy.data.lights.new('Foco','SPOT'); l.energy=260; l.color=(1,.95,.86); l.spot_size=math.radians(54); l.spot_blend=.5; l.shadow_soft_size=.05; l.cycles.is_caustics_light=True
f=bpy.data.objects.new('Foco del charco',l); bpy.data.collections['Techo'].objects.link(f); p=Vector((cx-.55,cy+.5,1.42)); f.location=p; f.rotation_euler=(Vector((cx+.1,cy-.05,0))-p).to_track_quat('-Z','Y').to_euler()
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]),compress=True); print('charco',len(me.polygons),'caras')
