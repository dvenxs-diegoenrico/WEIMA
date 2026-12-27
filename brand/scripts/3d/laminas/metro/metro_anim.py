"""metro_anim.py capa [f0 f1] : capas de la toma animada del metro. capas: fondoA (luz base), fondoB (solo la luz del tren), columna (primer plano), tren (12 cuadros en ciclo), weima (72 en ciclo, con sombra), hojas (72 en ciclo).
ESCALA=.5 para pruebas. La camara es fija; el empuje de camara y el paralaje se hacen al componer (metro_compone.py)."""
import bpy,sys,os,math,numpy as np; from mathutils import Vector,Euler; sys.path.insert(0,'.')
CAPA=sys.argv[1]; F0=int(sys.argv[2]) if len(sys.argv)>2 else 0; F1=int(sys.argv[3]) if len(sys.argv)>3 else None; ESC=float(os.environ.get('ESCALA','1')); D='an'; os.makedirs(D,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('metro.blend')); sc=bpy.context.scene; O=bpy.data.objects
def trae(arch,solo=None,menos=()):
    with bpy.data.libraries.load(os.path.abspath(arch)) as (a,b): b.objects=[n for n in a.objects if (solo is None or n in solo) and n not in menos]
    r=[]
    for o in b.objects:
        if o and o.type=='MESH': sc.collection.objects.link(o); r.append(o)
        elif o: bpy.data.objects.remove(o)
    return r
RIG=CAPA in('baile','bref')
if RIG:
    with bpy.data.libraries.load(os.path.abspath('r9.blend')) as (a_,b_): b_.objects=[n for n in a_.objects]; b_.actions=[n for n in a_.actions if n in('Ritmo','Patina')]
    W=[]
    for o in b_.objects:
        if not o: continue
        sc.collection.objects.link(o)
        if o.type=='MESH' and o.parent_bone!='patineta': W.append(o)
        elif o.type=='MESH': o.hide_render=True
    ARM=next(o for o in b_.objects if o and o.type=='ARMATURE'); ARM.hide_render=True; ac=bpy.data.actions['Ritmo']; ARM.animation_data_create(); ARM.animation_data.action=ac; ARM.animation_data.action_slot=ac.slots[0]
else: W=trae('f33.blend',menos=('Cabeza','Cara'))+trae('g7.blend',solo=('Cabeza','Cara','Parpados'))
import materiales; materiales.mejora()
for o in W:
    if o.name.startswith('Capucha') and o.data.shape_keys and 'Espalda' in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks['Espalda'].value=0
CARA=[] if RIG else [o for o in W if o.data.shape_keys and 'Parpadeo.I' in o.data.shape_keys.key_blocks]; OREJAS=[] if RIG else [o for o in W if o.name.startswith('Oreja')]; TELA=[]
for o in ([] if RIG else [x for x in W if x.name.startswith(('Sudadera','Capucha'))]):      # rafaga en cordones y orilla del gorro
    if 'id' not in o.data.attributes: continue
    i=np.empty(len(o.data.vertices),np.float32); o.data.attributes['id'].data.foreach_get('value',i); i=np.round(i).astype(int); c=np.array([list(v.co) for v in o.data.vertices]); d=np.zeros_like(c)
    if o.name.startswith('Sudadera'):
        m=np.isin(i,(11,12))
        if m.any(): t=np.clip((c[m,2].max()-c[m,2])/(c[m,2].max()-c[m,2].min()+1e-6),0,1); d[m,1]=.030*t**1.6; d[m,0]=-.016*t**1.6
    else:
        m=(i==6); fr=np.clip((-c[:,1]-(-c[m,1]).max()+.13)/.13,0,1)*np.clip((.86-c[:,2])/.25,0,1)*m; d[:,1]=.012*fr; d[:,0]=-.006*fr*np.sign(c[:,0])
    if np.abs(d).max()<1e-5: continue
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k=o.shape_key_add(name='Viento'); k.data.foreach_set('co',(c+d).ravel()); TELA.append(o)
for o in OREJAS:      # rafaga: la oreja se va hacia atras y afuera, mas en la punta
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k=o.shape_key_add(name='Viento'); c=np.array([list(v.co) for v in o.data.vertices]); t=np.clip((c[:,2].max()-c[:,2])/(c[:,2].max()-c[:,2].min()),0,1); s=1 if c[:,0].mean()>0 else -1
    c[:,1]+=.05*t**1.8; c[:,0]+=s*.016*t**2; c[:,2]+=.012*t**2; k.data.foreach_set('co',c.ravel())
E=lambda n,d:float(os.environ.get(n,d))
cd=bpy.data.cameras.new('Camara'); cd.lens=30; cd.sensor_width=36; cam=O.new('Camara',cd); sc.collection.objects.link(cam); sc.camera=cam; p=Vector((-.3,-4.25,.50)); t=Vector((.12,.9,.74)); cam.location=p; cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cd.dof.use_dof=True; cd.dof.focus_distance=(Vector((0,0,.6))-p).length; cd.dof.aperture_fstop=3.4
def luz(n,loc,en,cl,sz,tg,sy=None):
    l=bpy.data.lights.new(n,'AREA'); l.size=sz; l.energy=en; l.color=cl
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=O.new(n,l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
BASE=[luz('Principal',(.42,-.95,2.05),62,(.9,.96,1),.42,(0,0,.5)),luz('Calida',(1.5,-1.3,1.0),60,(1,.66,.36),.7,(0,0,.6)),luz('Contra calida',(1.35,1.7,1.5),130,(1,.78,.5),.45,(0,0,.7)),luz('Contra fria',(-1.7,1.3,1.7),80,(.75,.88,1),.5,(0,0,.7)),luz('Relleno',(-1.0,-3.6,.9),3.,(.85,.92,1),2.,(0,0,.5))]+[o for o in O if o.type=='LIGHT' and o.name.startswith('Luz fluorescente')]
TREN=[luz('Luz del tren',(1.95,y,.92),95,(1,.74,.42),.5,(-.6,y,.55),1.5) for y in(-3.4,-1.2,1.0,3.2,5.4)]      # ventanas encendidas que barren el anden
E0={o.name:o.data.energy for o in BASE+TREN}
def parpadeo_tren(f):      # el hueco entre vagones apaga la luz una vez por ciclo de 12; las ventanas la hacen temblar
    q=f%12; return max(0,1-.78*math.exp(-((q-6)/1.25)**2))*(.88+.12*math.sin(2*math.pi*f/2.4))
MET=[o for o in bpy.data.collections['Metro'].all_objects]; COL1=[o for o in MET if o.name in('Columna 1','Patin 1a','Patin 1b','Dado 1','Remaches 1')]; TR=[o for o in bpy.data.collections['Tren'].all_objects]; HO=[o for o in bpy.data.collections['Hojas'].objects]; PISO=[o for o in MET if o.name in('Piso','Franja podotactil','Borde del anden')]; NE=O['Neblina']
def ver(objs,cam=None,rend=None,hold=None,sombra=None):
    for o in objs:
        if rend is not None: o.hide_render=not rend
        if cam is not None: o.visible_camera=cam
        if hold is not None: o.is_holdout=hold
        if sombra is not None: o.is_shadow_catcher=sombra
sc.render.engine='CYCLES'; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.volume_bounces=1; sc.cycles.volume_step_rate=2.5; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-.25; sc.render.resolution_x=int(1920*ESC); sc.render.resolution_y=int(816*ESC); sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'
PASO=float(np.diff(sorted({round(o.location.y,3) for o in TR if o.name.startswith('Carro')}))[0]); tren=O['Tren']
def hoja_pose(o,i,f):      # vuelo en ciclo de 72: avanza hacia la camara, sube y baja, y da vueltas completas
    rs=np.random.default_rng(100+i); x0=rs.uniform(-1.5,1.25); z0=rs.uniform(.35,1.7); fa=rs.uniform(0,1); u=((f/72+fa)%1.); y=5.5-9.6*u; k=rs.integers(1,3,3)*rs.choice((-1,1),3); r0=rs.uniform(0,6.28,3)
    o.location=(x0+.28*math.sin(2*math.pi*(f/72+fa*3))-.25*u, y, z0+.22*math.sin(2*math.pi*(2*f/72+fa))+.12*math.sin(2*math.pi*(5*f/72+fa))); o.rotation_euler=Euler(tuple(r0[j]+2*math.pi*k[j]*f/72 for j in range(3))); s=min(1,u/.04,(1-u)/.04); o.scale=(s,s,s)
def cuadro(f,sub=True):
    for i,o in enumerate(HO):
        for g in(f-1,f,f+1): hoja_pose(o,i,g); o.keyframe_insert('location',frame=g); o.keyframe_insert('rotation_euler',frame=g); o.keyframe_insert('scale',frame=g)
    for g in(f-1,f,f+1): tren.location.y=-3.+PASO*(g%12)/12+(PASO if g%12==0 and g==f+1 else 0)*0; tren.keyframe_insert('location',frame=g)
    for a in bpy.data.actions:
        for fc in (a.fcurves if hasattr(a,'fcurves') else []):
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    for o in OREJAS: o.data.shape_keys.key_blocks['Viento'].value=max(0,.45+.34*math.sin(2*math.pi*f/24+(0 if o.name.endswith('I') else 1.9))+.2*math.sin(2*math.pi*f/12+(.7 if o.name.endswith('I') else 2.4)))
    for j,o in enumerate(TELA): o.data.shape_keys.key_blocks['Viento'].value=max(0,.5+.4*math.sin(2*math.pi*f/12+1.3*j)+.25*math.sin(2*math.pi*f/8+.6+j))
    b=(lambda q:max(0,1-abs(q-34)/4.5))(f%72); b=b*b*(3-2*b)
    for o in CARA:
        for n in('Parpadeo.I','Parpadeo.D'): o.data.shape_keys.key_blocks[n].value=max(b,.12)
    sc.frame_set(f)
def rinde(n): sc.render.filepath=os.path.abspath(f'{D}/{n}.png'); bpy.ops.render.render(write_still=True)
tubo=bpy.data.materials['Metro Tubo'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; mundo=sc.world.node_tree.nodes['Background'].inputs[1]
if CAPA in('fondoA','fondoB'):
    ver(W+TR+HO+COL1,rend=False); sc.render.film_transparent=False; sc.render.use_motion_blur=False; sc.cycles.samples=int(E('MU',256 if CAPA=='fondoA' else 160))
    if CAPA=='fondoA': [setattr(o.data,'energy',0) for o in TREN]
    else: [setattr(o.data,'energy',0) for o in BASE]; tubo.default_value=0; mundo.default_value=0; sc.view_settings.exposure=-.25
    cuadro(0); rinde(CAPA)
elif CAPA=='columna':
    ver(W+TR+HO,rend=False); NE.hide_render=True; ver([o for o in MET if o not in COL1],cam=False); sc.render.film_transparent=True; sc.cycles.samples=int(E('MU',128)); [setattr(o.data,'energy',E0[o.name]*.75) for o in TREN]; cuadro(0); rinde('columna')
elif CAPA=='reflejo':      # reflejo del tren en el piso humedo: se rinde el piso con el tren oculto a la camara y se le resta el mismo piso sin tren
    ver(W+HO+COL1,rend=False); NE.hide_render=True; sc.render.film_transparent=False; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.9; sc.cycles.samples=int(E('MU',64)); [setattr(o.data,'energy',0) for o in TREN]
    sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x=0; sc.render.border_max_x=1; sc.render.border_min_y=0; sc.render.border_max_y=.52
    if not (F0 and os.path.exists(f'{D}/reflejo_base.png')): ver(TR,rend=False); cuadro(0); rinde('reflejo_base')      # al retomar no se repite la base
    ver(TR,rend=True,cam=False)
    for f in range(F0,F1 or 12): cuadro(f); rinde(f'reflejo_{f:02d}')
elif CAPA=='tren':
    ver(W+HO+COL1,rend=False); NE.hide_render=True; ver([o for o in MET if o not in TR],hold=True); sc.render.film_transparent=True; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.9; sc.cycles.samples=int(E('MU',64))
    for f in range(F0,F1 or 12): cuadro(f); rinde(f'tren_{f:02d}')
elif CAPA in('weima','baile'):
    ver(TR+HO+COL1,rend=False); NE.hide_render=True; ver(MET,cam=False); sc.render.film_transparent=True; sc.render.use_motion_blur=RIG; sc.render.motion_blur_shutter=.4; sc.cycles.samples=int(E('MU',56)); sc.view_settings.exposure=E('EXPW',-1.05)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.3,.0015)); pl=bpy.context.object; pl.name='Recibe sombra'; pl.scale=(2.6,3.4,1); pl.is_shadow_catcher=True
    if E('MOJADO',0):      # el plano que recoge la sombra tambien es piso mojado: devuelve el reflejo de Weima
        pm=bpy.data.materials.new('Recibe'); pm.use_nodes=True; pi=pm.node_tree.nodes['Principled BSDF'].inputs; pi['Base Color'].default_value=(.13,.125,.12,1); pi['Roughness'].default_value=.2; pi['Coat Weight'].default_value=.55; pi['Coat Roughness'].default_value=.06; pl.data.materials.append(pm)      # plano liso: solo recoge la sombra de Weima
    sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x=.33 if RIG else .36; sc.render.border_max_x=.67 if RIG else .64; sc.render.border_min_y=.05; sc.render.border_max_y=.76
    O['Principal'].data.energy=E0['Principal']*1.5; O['Principal'].data.size=.3; O['Relleno'].data.energy=E0['Relleno']*.5; [setattr(o.data,'energy',E0[o.name]*.45) for o in BASE if o.name.startswith('Luz fluorescente')]      # una luz manda: sombra con forma
    for f in range(F0,F1 or (48 if RIG else 72)):
        k=parpadeo_tren(f); [setattr(o.data,'energy',E0[o.name]*k*.8) for o in TREN]; cuadro(f); rinde(('b_' if RIG else 'w_')+f'{f:03d}')
elif CAPA in('wref','bref'):      # reflejo de Weima en el piso humedo: un plano que solo refleja, con Weima oculto a la camara; se le resta el mismo plano sin Weima
    ver(TR+HO+COL1,rend=False); NE.hide_render=True; ver(MET,cam=False); sc.render.film_transparent=False; sc.render.use_motion_blur=False; sc.cycles.samples=int(E('MU',40)); sc.view_settings.exposure=E('EXPW',-1.05)
    PR='br' if RIG else 'wr'
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.3,.0015)); pl=bpy.context.object; pl.name='Espejo'; pl.scale=(2.6,3.4,1); pm=bpy.data.materials.new('Espejo'); pm.use_nodes=True; pi=pm.node_tree.nodes['Principled BSDF'].inputs; pi['Base Color'].default_value=(0,0,0,1); pi['Roughness'].default_value=.16; pi['Coat Weight'].default_value=.55; pi['Coat Roughness'].default_value=.06; pl.data.materials.append(pm)
    sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x=.30; sc.render.border_max_x=.70; sc.render.border_min_y=0; sc.render.border_max_y=.42
    O['Principal'].data.energy=E0['Principal']*1.5; O['Principal'].data.size=.3; O['Relleno'].data.energy=E0['Relleno']*.5; [setattr(o.data,'energy',E0[o.name]*.45) for o in BASE if o.name.startswith('Luz fluorescente')]; [setattr(o.data,'energy',E0[o.name]*.5) for o in TREN]
    if not (F0 and os.path.exists(f'{D}/{PR}_base.png')): ver(W,rend=False); cuadro(0); rinde(PR+'_base')
    ver(W,rend=True,cam=False)
    for f in range(F0,F1 or (48 if RIG else 72)): cuadro(f); rinde(f'{PR}_{f:03d}')
elif CAPA=='hojas':
    ver(TR+COL1,rend=False); NE.hide_render=True; ver(MET,cam=False); ver(HO,cam=True); ver(W,hold=True); sc.render.film_transparent=True; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.6; sc.cycles.samples=int(E('MU',40)); [setattr(o.data,'energy',E0[o.name]*.7) for o in TREN]
    for f in range(F0,F1 or 72): cuadro(f); rinde(f'h_{f:03d}')
print('listo',CAPA)
