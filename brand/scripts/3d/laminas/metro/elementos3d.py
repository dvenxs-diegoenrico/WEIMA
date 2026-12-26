"""elementos3d.py modo : elementos de marca modelados en 3D, con el mismo acabado de vinil que Weima.
modo `marca`: logotipo WEIMA, estrella y manchas como piezas infladas (guarda elementos-3d.blend y GLB). modo `metro`: banca, bote, columna, lampara, vagon, hojas y azulejo, tomados del anden. modo `weima`: tenis, gorro, sudadera y oreja.
Cada pieza sale en PNG con transparencia en el3d/."""
import bpy,sys,os,math,numpy as np,cv2; from mathutils import Vector; sys.path.insert(0,'.')
MODO=sys.argv[1]; os.makedirs('el3d',exist_ok=True); PX=int(os.environ.get('PX','1000')); MU=int(os.environ.get('MU','72'))
def lin(h): return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4))
def vinil(n,c,r=.42):
    m=bpy.data.materials.new('Weima '+n); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; I=p.inputs; I['Base Color'].default_value=tuple(c)+(1,); I['Subsurface Weight'].default_value=.1; I['Subsurface Radius'].default_value=(.9,.6,.45); I['Subsurface Scale'].default_value=.012; I['Coat Weight'].default_value=.14; I['Coat Roughness'].default_value=.3; I['Sheen Weight'].default_value=.12
    no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=160; no.inputs['Detail'].default_value=3; ma=nt.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; nt.links.new(no.outputs[0],ma.inputs[0]); ma.inputs[1].default_value=.12; ma.inputs[2].default_value=r-.06; nt.links.new(ma.outputs[0],I['Roughness']); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.06; bu.inputs['Distance'].default_value=.002; n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=900; nt.links.new(n2.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],I['Normal']); return m
def inflada(n,masc,ancho,mat,grosor=.05,canto=.034):
    """mascara (0/255) -> pieza inflada: contornos suaves, cuerpo extruido y canto redondo"""
    k=3; m=cv2.resize(masc,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); m=cv2.GaussianBlur(m,(0,0),2.2); m=(m>127).astype(np.uint8)*255; cs,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); s=ancho/m.shape[1]; cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for c in cs:
        if cv2.contourArea(c)<60*k*k: continue
        c=c[:,0,:].astype(np.float32); c=np.stack([np.convolve(np.r_[c[-14:,i],c[:,i],c[:14,i]],np.hanning(21)/np.hanning(21).sum(),'valid')[4:-4] for i in(0,1)],1)[::5]      # suaviza y aligera
        c=c[::2]; sp=cu.splines.new('NURBS'); sp.points.add(len(c)-1); sp.use_cyclic_u=True; sp.order_u=4      # curva suave: la pared no sale con estrias
        for p_,q in zip(sp.points,c): p_.co=((q[0]-m.shape[1]/2)*s,-(q[1]-m.shape[0]/2)*s,0,1)
    cu.extrude=grosor; cu.bevel_depth=canto; cu.bevel_resolution=10; cu.resolution_u=3; o=bpy.data.objects.new(n,cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.select_set(False); o.data.materials.append(mat); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.rotation_euler=(math.pi/2,0,0)
    w=o.modifiers.new('n','WEIGHTED_NORMAL'); w.keep_sharp=False; return o
def retrato(objs,nombre,dire=(-.45,-1,.32),lente=85,holgura=1.18,piso=False):
    """solo esas piezas, luz de estudio a su medida, fondo transparente"""
    sc=bpy.context.scene
    for o in bpy.data.objects:
        if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
    vis={o.name:o.hide_render for o in bpy.data.objects}
    for o in bpy.data.objects: o.hide_render=o not in objs
    bpy.context.view_layer.update(); P=np.array([list(o.matrix_world@Vector(c)) for o in objs for c in o.bound_box]); c0=Vector((P.min(0)+P.max(0))/2); R=float(np.linalg.norm(P.max(0)-P.min(0)))/2; d=Vector(dire).normalized(); r=Vector((-d.y,d.x,0)).normalized(); up=Vector((0,0,1))
    cd=bpy.data.cameras.new('c'); cd.lens=lente; cd.sensor_width=36; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cam.location=c0+d*(R*holgura*lente/18); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    for p,sz,en,cl in((d*1.3-r*2.1+up*1.6,1.7,60,(1,.955,.9)),(d*1.6+r*2.3+up*.25,2.4,9,(.88,.94,1)),(-d*1.6+r*1.9+up*1.3,.6,110,(1,.97,.93)),(-d*1.8-r*1.5+up*1.2,.6,55,(.9,.95,1)),(up*2.6+d*.3,1.2,6,(1,1,1))):
        l=bpy.data.lights.new('l','AREA'); l.size=sz*R*1.6; l.energy=en*(R*1.6)**2; l.color=cl; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=c0+p*R*1.6; o.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler()
    w=sc.world or bpy.data.worlds.new('e'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.96,1); w.node_tree.nodes['Background'].inputs[1].default_value=.14
    sc.render.engine='CYCLES'; sc.cycles.samples=MU; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0; sc.render.resolution_x=PX; sc.render.resolution_y=PX; sc.render.filepath=os.path.abspath(f'el3d/{nombre}.png'); bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects:
        if o.name in vis: o.hide_render=vis[o.name]
if MODO=='marca':
    bpy.ops.wm.read_factory_settings(use_empty=True); L=cv2.imread('mg/as/logo-crema.png',cv2.IMREAD_UNCHANGED); rgb=L[...,:3][...,::-1].astype(int); a=L[...,3]>128; cre=((np.abs(rgb-np.array((242,235,221))).sum(-1)<90)&a).astype(np.uint8)*255; roj=((rgb[...,0]>150)&(rgb[...,1]<90)&a).astype(np.uint8)*255; letras=cre.copy(); letras[:,1195:]=0
    CRE=vinil('Crema',lin('F2EBDD')); ROJ=vinil('Rojo Puerta',lin('C8102E'),.38); COBm=vinil('Cobalto',lin('0047BB'),.4); TINm=vinil('Tinta',lin('101820'),.45)
    nl,lab=cv2.connectedComponents(letras); ps=[]      # cada letra es su propia pieza: donde se tocan queda el surco
    for q in range(1,nl):
        mk=(lab==q).astype(np.uint8)*255
        if mk.sum()/255<400: continue
        ps.append(inflada(f'Letra {q}',mk,1.6,CRE,.05,.016))
    for o in bpy.data.objects: o.select_set(o in ps)
    bpy.context.view_layer.objects.active=ps[0]; bpy.ops.object.join(); lo=bpy.context.object; lo.name='Logotipo'; lo.select_set(False); print('letras',len(ps)); es=inflada('Estrella',roj,1.6,ROJ,.03,.011); retrato([lo,es],'logotipo-3d',(-.5,-1,.28),holgura=1.04); retrato([lo,es],'logotipo-3d-frente',(0,-1,.08),lente=110,holgura=1.02); retrato([es],'estrella-3d',(-.45,-1,.3),holgura=.9)
    import mg_compone as G
    for i,(j,mat) in enumerate(((0,CRE),(2,COBm),(6,TINm))):
        mk=np.array(G.MAN[j]); mk=cv2.resize(mk,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); mk=cv2.copyMakeBorder(mk,20,20,20,20,cv2.BORDER_CONSTANT,value=0); o=inflada(f'Mancha {j+1:02d}',mk,.9,mat,.05,.02); o.location.x=2.2+i*1.2; retrato([o],f'mancha-3d-{j+1:02d}',(-.42,-1,.3),holgura=.85)
    bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('elementos-3d.blend'),compress=True); [o.select_set(o.type=='MESH') for o in bpy.data.objects]; bpy.ops.export_scene.gltf(filepath=os.path.abspath('elementos-3d.glb'),export_format='GLB',use_selection=True); print('marca: caras',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
elif MODO=='metro':
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('metro.blend')); C=bpy.data.collections; bpy.data.objects['Neblina'].hide_render=True; nom=lambda *q:[o for o in bpy.data.objects if o.name in q]
    retrato(list(C['Banca'].objects),'banca-3d',(.9,-.75,.3)); retrato(list(C['Bote'].objects),'bote-3d',(.9,-.6,.35)); retrato(nom('Columna 2','Patin 2a','Patin 2b','Dado 2','Remaches 2'),'columna-3d',(-.7,-1,.12),holgura=1.05)
    lu=sorted([o for o in C['Techo'].objects if o.name.startswith(('Luminaria','Tubo')) and o.type=='MESH'],key=lambda o:(o.location.x,o.location.y))[:2]; retrato(lu,'lampara-3d',(.8,-.5,-.55))
    ca=bpy.data.objects['Carro 3']; tr=[o for o in C['Tren'].objects if o.type=='MESH' and abs(o.location.y-ca.location.y)<ca.scale.y/2+.02]; retrato(tr,'vagon-3d',(-1,-.7,.22),lente=60,holgura=1.02)
    hs=list(C['Hojas'].objects)[:3]
    for i,o in enumerate(hs): o.location=(i*.19-.19,i*.03,1+.05*math.sin(i*2)); o.rotation_euler=(1.1+.4*i,.3*i-.2,.5-.6*i)
    retrato(hs,'hojas-3d',(-.3,-1,.25))
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-2.2,30,1)); az=bpy.context.object; az.scale=(.06,.6,.6); az.data.materials.append(bpy.data.materials['Metro Azulejo blanco']); b=az.modifiers.new('b','BEVEL'); b.width=.008; b.segments=3
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-2.165,30,1.1)); ce=bpy.context.object; ce.scale=(.012,.6,.1); ce.data.materials.append(bpy.data.materials['Metro Cenefa']); retrato([az,ce],'azulejo-3d',(1,-.55,.25))
elif MODO=='weima':
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('f33.blend')); import materiales; materiales.mejora(); O=bpy.data.objects
    for o in O:
        if o.name.startswith('Capucha') and o.data.shape_keys and 'Espalda' in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks['Espalda'].value=0
    retrato([O['TenisI'],O['TenisD']],'tenis-3d',(-.75,-1,.35)); retrato([O['Capucha']],'gorro-3d',(-.5,-1,.15)); retrato([O['Sudadera'],O['Capucha']],'sudadera-3d',(-.35,-1,.12)); retrato([O['OrejaI']],'oreja-3d',(.9,-.5,.1))
print('listo',MODO)
