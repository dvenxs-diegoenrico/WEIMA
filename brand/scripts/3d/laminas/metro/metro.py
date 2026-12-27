"""metro.py salida.blend [modelo.blend] : anden del metro como la escena aprobada, sin logos ni banderas.
Muro de azulejo blanco con cenefa, columnas rojas remachadas, banca de madera, bote, franja amarilla podotactil, tren plateado que pasa, lamparas fluorescentes y hojas de papel volando.
Unidades: 1 = alto de Weima (aprox. 1.5 m). Weima va en el origen viendo a -Y; el anden corre a lo largo de Y, el muro queda a su derecha de camara izquierda (X negativo) y la via en X positivo."""
import bpy,bmesh,math,sys,os,numpy as np
from mathutils import Vector,Matrix,Euler
M=1/1.5      # un metro en unidades
def lin(h): return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4))
def nuevo(n,c=(.5,.5,.5),r=.5,met=0.):
    m=bpy.data.materials.new('Metro '+n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=tuple(c)+(1,); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=met; return m
def azulejo(n,c,junta,tam,r=.25,desfase=0.,alto=None,var=.05,relieve=.35,plano='XY'):
    """azulejo con junta: color, rugosidad y relieve salen del mismo patron"""
    m=nuevo(n,c,r); nt=m.node_tree; N=nt.nodes; L=nt.links; p=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); b=N.new('ShaderNodeTexBrick'); b.offset=desfase; b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=tam; b.inputs['Row Height'].default_value=alto or tam; b.inputs['Mortar Size'].default_value=tam*.035; b.inputs['Mortar Smooth'].default_value=.4; b.inputs['Bias'].default_value=0
    b.inputs['Color1'].default_value=tuple(c)+(1,); b.inputs['Color2'].default_value=tuple(x*(1-var*2) for x in c)+(1,); b.inputs['Mortar'].default_value=tuple(junta)+(1,); ge=N.new('ShaderNodeNewGeometry'); se=N.new('ShaderNodeSeparateXYZ'); co=N.new('ShaderNodeCombineXYZ'); L.new(ge.outputs['Position'],se.inputs[0]); [L.new(se.outputs[q],co.inputs[i]) for i,q in enumerate(plano)]; L.new(co.outputs[0],b.inputs['Vector']); L.new(b.outputs['Color'],p.inputs['Base Color'])      # patron en medidas del mundo, no de la pieza
    rr=N.new('ShaderNodeMath'); rr.operation='MULTIPLY_ADD'; L.new(b.outputs['Fac'],rr.inputs[0]); rr.inputs[1].default_value=.55; rr.inputs[2].default_value=r; L.new(rr.outputs[0],p.inputs['Roughness']); bu=N.new('ShaderNodeBump'); bu.invert=True; bu.inputs['Strength'].default_value=relieve; bu.inputs['Distance'].default_value=.004; L.new(b.outputs['Fac'],bu.inputs['Height']); L.new(bu.outputs[0],p.inputs['Normal']); return m,tc
def ensucia(m,amp=.5,esc=2.2,tinte=(.035,.03,.026),abajo=.0,alto=.5,chorro=0.,brillo=0.,oxido=0.):
    """desgaste sobre cualquier material: mugre por manchas grandes y finas, mas cargada cerca del piso, escurridos verticales, charcos de brillo y oxido que asoma. Todo en medidas del mundo"""
    nt=m.node_tree; N=nt.nodes; L=nt.links; p=N['Principled BSDF']; ge=N.new('ShaderNodeNewGeometry'); se=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'],se.inputs[0])
    def ruido(e,d=5,est=(1,1,1),r=.55):
        mp=N.new('ShaderNodeMapping'); mp.vector_type='POINT'; mp.inputs['Scale'].default_value=est; L.new(ge.outputs['Position'],mp.inputs[0]); q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=e; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=r; L.new(mp.outputs[0],q.inputs['Vector']); return q.outputs['Fac']
    def op(o,a_,b_=None,c_=None,cl=False):
        x=N.new('ShaderNodeMath'); x.operation=o; x.use_clamp=cl
        for i,v in enumerate((a_,b_,c_)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    rampa=lambda v,a_,b_:op('MULTIPLY_ADD',v,1/(b_-a_),-a_/(b_-a_),cl=True)
    f=op('MULTIPLY',rampa(ruido(esc,6),.42,.72),amp,cl=True); f=op('MAXIMUM',f,op('MULTIPLY',rampa(ruido(esc*9,4),.55,.8),amp*.6))
    if abajo: f=op('MAXIMUM',f,op('MULTIPLY',op('MULTIPLY',rampa(se.outputs['Z'],alto,0.),rampa(ruido(esc*2.5,5),.2,.75)),abajo))
    if chorro: f=op('MAXIMUM',f,op('MULTIPLY',op('MULTIPLY',rampa(ruido(7,5,(1,1,.07)),.55,.8),rampa(ruido(1.3,3),.35,.7)),chorro))
    f=op('MINIMUM',f,1.); src=p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None; mx=N.new('ShaderNodeMixRGB'); mx.blend_type='MIX'; L.new(f,mx.inputs[0]); mx.inputs[2].default_value=tuple(tinte)+(1,)
    if src: L.new(src,mx.inputs[1])
    else: mx.inputs[1].default_value=p.inputs['Base Color'].default_value
    col=mx.outputs[0]
    if oxido:
        ox=op('MULTIPLY',rampa(ruido(26,8,r=.7),.60,.68),oxido,cl=True); m2=N.new('ShaderNodeMixRGB'); L.new(ox,m2.inputs[0]); L.new(col,m2.inputs[1]); m2.inputs[2].default_value=(.085,.03,.012,1); col=m2.outputs[0]
    L.new(col,p.inputs['Base Color']); rs=p.inputs['Roughness'].links[0].from_socket if p.inputs['Roughness'].links else p.inputs['Roughness'].default_value; r2=op('ADD',rs,op('MULTIPLY',f,.35))
    if brillo: r2=op('SUBTRACT',r2,op('MULTIPLY',rampa(ruido(1.1,3),.5,.68),brillo))
    L.new(op('MAXIMUM',r2,.03),p.inputs['Roughness']); return m
def caja(n,c,s,m,col,bisel=0.,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m)
    if rot: o.rotation_euler=rot
    if bisel: b=o.modifiers.new('b','BEVEL'); b.width=bisel; b.segments=3
    for q in list(o.users_collection): q.objects.unlink(o)
    col.objects.link(o); return o
def cil(n,c,r,h,m,col,rot=(0,0,0),v=32,bisel=0.):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=v,location=c,rotation=rot); o=bpy.context.object; o.name=n; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[len(f.vertices)==4 for f in o.data.polygons])
    if bisel: b=o.modifiers.new('b','BEVEL'); b.width=bisel; b.segments=3
    for q in list(o.users_collection): q.objects.unlink(o)
    col.objects.link(o); return o
def col_(n,padre=None):
    c=bpy.data.collections.new(n); (padre or bpy.context.scene.collection).children.link(c); return c
def hoja(n,c,rot,m,col,curva=(.5,.2),seed=0):
    """hoja carta doblada por el aire: plano subdividido con comba en dos direcciones"""
    w,h=.216*M,.279*M; b=bmesh.new(); nx,ny=14,18; V=[]; rs=np.random.default_rng(seed); uv=b.loops.layers.uv.new('UVMap'); a1,a2=curva; f1=rs.uniform(0,6.28)
    for i in range(nx+1):
        for j in range(ny+1):
            u,v=i/nx-.5,j/ny-.5; z=a1*h*(v*v-.08)*math.cos(u*1.3+f1)+a2*w*(u*u)*1.6+.012*math.sin(v*7+f1)*u; V.append((b.verts.new((u*w,v*h,z)),i/nx,j/ny))
    for i in range(nx):
        for j in range(ny):
            q=[V[i*(ny+1)+j],V[(i+1)*(ny+1)+j],V[(i+1)*(ny+1)+j+1],V[i*(ny+1)+j+1]]; f=b.faces.new([a[0] for a in q]); f.smooth=True
            for l,a in zip(f.loops,q): l[uv].uv=(a[1],a[2])
    me=bpy.data.meshes.new(n); b.normal_update(); b.to_mesh(me); b.free(); o=bpy.data.objects.new(n,me); col.objects.link(o); me.materials.append(m); o.location=c; o.rotation_euler=rot; s=o.modifiers.new('g','SOLIDIFY'); s.thickness=.0006; o.modifiers.new('s','SUBSURF').render_levels=1; return o
def crea():
    S=bpy.context.scene; R=col_('Metro'); C={k:col_(k,R) for k in('Anden','Muro','Columnas','Banca','Bote','Techo','Via','Tren','Hojas')}
    XM=-2.15; XB=1.55; Y0,Y1=-9.,16.; ZT=2.25      # muro, borde del anden, largo, techo
    # --- piso
    piso,_=azulejo('Piso',lin('5E5A54'),lin('2A2826'),.45*M,r=.3,desfase=.5,var=.09,relieve=.3); ensucia(piso,amp=.55,esc=1.6,tinte=(.02,.018,.016),brillo=.2); caja('Piso',((XM+XB)/2,(Y0+Y1)/2,-.05),(XB-XM,Y1-Y0,.1),piso,C['Anden'])
    am=nuevo('Franja amarilla',lin('E0A91B'),.55); nt=am.node_tree; N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=1/(.06*M); vo.inputs['Randomness'].default_value=0; L.new(tc.outputs['Object'],vo.inputs['Vector']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.006; L.new(vo.outputs['Distance'],bu.inputs['Height']); L.new(bu.outputs[0],N['Principled BSDF'].inputs['Normal'])
    ensucia(am,amp=.6,esc=5,tinte=(.05,.04,.02)); caja('Franja podotactil',(XB-.3*M-.02,(Y0+Y1)/2,.004),(.4*M,Y1-Y0,.012),am,C['Anden'],.003); caja('Borde del anden',(XB-.03,(Y0+Y1)/2,-.03),(.07,Y1-Y0,.09),nuevo('Borde',lin('8A867F'),.6),C['Anden'],.006)
    # --- muro de azulejo con cenefa, zoclo y tablero vacio
    mu,_=azulejo('Azulejo blanco',lin('E6E0D2'),lin('5E574C'),.15*M,r=.12,var=.11,relieve=.7,plano='YZ'); ensucia(mu,amp=.38,esc=1.4,tinte=(.10,.085,.06),abajo=.75,alto=.6,chorro=.5); caja('Muro',(XM-.05,(Y0+Y1)/2,ZT/2),(.1,Y1-Y0,ZT),mu,C['Muro'])
    ce,_=azulejo('Cenefa',lin('A8571A'),lin('5A3C22'),.15*M,r=.2,var=.1,plano='YZ'); ensucia(ce,amp=.4,esc=3,tinte=(.06,.04,.025)); caja('Cenefa',(XM+.003,(Y0+Y1)/2,2.72*M),(.012,Y1-Y0,.15*M),ce,C['Muro']); caja('Zoclo',(XM+.006,(Y0+Y1)/2,.09*M),(.02,Y1-Y0,.18*M),nuevo('Zoclo',lin('4A4744'),.5),C['Muro'],.003)
    caja('Tablero',(XM+.03,.35,1.78*M),(.05,1.9*M,.62*M),nuevo('Tablero',lin('14171A'),.35),C['Muro'],.006); caja('Marco del tablero',(XM+.02,.35,1.78*M),(.04,1.98*M,.70*M),nuevo('Marco',lin('2A2D30'),.4,.8),C['Muro'],.006)
    # --- columnas de acero remachadas sobre dado de concreto
    rojo=nuevo('Acero rojo',lin('6E2A22'),.48,.25); nt=rojo.node_tree; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; no.inputs['Detail'].default_value=6; mp=nt.nodes.new('ShaderNodeMath'); mp.operation='MULTIPLY_ADD'; nt.links.new(no.outputs[0],mp.inputs[0]); mp.inputs[1].default_value=.3; mp.inputs[2].default_value=.32; nt.links.new(mp.outputs[0],nt.nodes['Principled BSDF'].inputs['Roughness'])
    ensucia(rojo,amp=.5,esc=3.5,tinte=(.03,.018,.014),abajo=.8,alto=.7,chorro=.4,oxido=.9); conc=nuevo('Concreto',lin('7C7A74'),.85); ensucia(conc,amp=.6,esc=4,tinte=(.04,.036,.03),abajo=.7,alto=.3); a=.36*M
    for i,(x,y) in enumerate(((-1.22,-2.35),(1.02,3.6),(1.02,8.8),(-1.25,5.6),(1.02,-6.5),(1.02,14.))):
        caja(f'Columna {i+1}',(x,y,ZT/2+.1),(a,a,ZT-.2),rojo,C['Columnas'],.004); caja(f'Patin {i+1}a',(x,y-a/2-.012,ZT/2+.1),(a*1.45,.024,ZT-.2),rojo,C['Columnas'],.003); caja(f'Patin {i+1}b',(x,y+a/2+.012,ZT/2+.1),(a*1.45,.024,ZT-.2),rojo,C['Columnas'],.003); caja(f'Dado {i+1}',(x,y,.16),(a*1.75,a*1.75,.32),conc,C['Columnas'],.012)
        b=bmesh.new()
        for z in np.arange(.42,ZT-.1,.085):
            for sy in(-1,1):
                for sx in(-.55,.55): bmesh.ops.create_uvsphere(b,u_segments=8,v_segments=5,radius=.011,matrix=Matrix.Translation((x+sx*a,y+sy*(a/2+.026),z))@Matrix.Scale(.55,4,(0,1,0)))
        me=bpy.data.meshes.new('Remaches'); b.to_mesh(me); b.free(); o=bpy.data.objects.new(f'Remaches {i+1}',me); C['Columnas'].objects.link(o); me.materials.append(rojo); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    # --- banca de madera con patas de acero
    mad=nuevo('Madera',lin('7A4A24'),.5); nt=mad.node_tree; N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); mp_=N.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value=(18,1.2,18); L.new(tc.outputs['Object'],mp_.inputs[0]); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=6; no.inputs['Detail'].default_value=8; L.new(mp_.outputs[0],no.inputs['Vector']); cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=lin('5A3418')+(1,); cr.color_ramp.elements[1].color=lin('9A6534')+(1,); L.new(no.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],N['Principled BSDF'].inputs['Base Color']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],N['Principled BSDF'].inputs['Normal'])
    ensucia(mad,amp=.45,esc=6,tinte=(.05,.03,.018)); ace=nuevo('Acero oscuro',lin('3A3D40'),.42,.9); ensucia(ace,amp=.4,esc=8,tinte=(.03,.025,.02),oxido=.5); yb=2.0; lb=1.9*M; xb=XM+.42*M
    for k in range(4): caja(f'Tabla asiento {k+1}',(XM+.16*M+k*.115*M,yb,.45*M),(.1*M,lb,.035*M),mad,C['Banca'],.004)
    for k in range(3): caja(f'Tabla respaldo {k+1}',(XM+.075*M,yb,.60*M+k*.125*M),(.03*M,lb,.105*M),mad,C['Banca'],.004,rot=(0,math.radians(-9),0))
    for sy in(-.78,.78):
        caja('Pata',(XM+.30*M,yb+sy*lb/2,.215*M),(.42*M,.04*M,.05*M),ace,C['Banca'],.003).location.z=.02*M; caja('Pata vertical',(XM+.47*M,yb+sy*lb/2,.22*M),(.045*M,.04*M,.44*M),ace,C['Banca'],.003); caja('Soporte',(XM+.09*M,yb+sy*lb/2,.48*M),(.045*M,.04*M,.92*M),ace,C['Banca'],.003,rot=(0,math.radians(-7),0)); caja('Travesano',(XM+.29*M,yb+sy*lb/2,.42*M),(.42*M,.04*M,.04*M),ace,C['Banca'],.003)
    # --- bote de basura de lamina con ranuras
    bo=nuevo('Lamina',lin('5E6062'),.45,.85); nt=bo.node_tree; N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); wv=N.new('ShaderNodeTexWave'); wv.bands_direction='Z'; wv.inputs['Scale'].default_value=34; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.004; L.new(tc.outputs['Object'],wv.inputs['Vector']); L.new(wv.outputs['Fac'],bu.inputs['Height']); L.new(bu.outputs[0],N['Principled BSDF'].inputs['Normal'])
    ensucia(bo,amp=.55,esc=5,tinte=(.03,.026,.02),abajo=.6,alto=.3,chorro=.5,oxido=.4); cil('Bote',(XM+.34*M,.02,.44*M),.2*M,.84*M,bo,C['Bote'],bisel=.006); cil('Aro del bote',(XM+.34*M,.02,.87*M),.215*M,.05*M,ace,C['Bote'],bisel=.004); cil('Boca del bote',(XM+.34*M,.02,.886*M),.17*M,.02*M,nuevo('Hueco',(.004,.004,.004),.9),C['Bote'])
    # --- techo, trabes y lamparas fluorescentes
    te=nuevo('Techo',lin('1E1F21'),.8); caja('Techo',((XM+4.2)/2,(Y0+Y1)/2,ZT+.06),(4.2-XM+1,Y1-Y0,.12),te,C['Techo']); luz=nuevo('Tubo',(1,1,1),.3); luz.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.86,.95,1,1); luz.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=22; cha=nuevo('Luminaria',lin('B9BCBE'),.4,.6)
    for y in np.arange(Y0+1.2,Y1,2.6): caja('Trabe',((XM+XB)/2,y,ZT-.11),(XB-XM+.6,.2,.22),nuevo('Trabe',lin('2A2B2D'),.6,.3) if y==Y0+1.2 else bpy.data.materials['Metro Trabe'],C['Techo'],.006)
    for x in(-1.55,.15):
        for y in np.arange(Y0+2.5,Y1,2.6):
            caja('Luminaria',(x,y,ZT-.045),(.2*M,1.3*M,.06),cha,C['Techo'],.004); caja('Tubo',(x,y,ZT-.082),(.07*M,1.22*M,.02),luz,C['Techo'],.006)
            l=bpy.data.lights.new('Fluorescente','AREA'); l.shape='RECTANGLE'; l.size=.16; l.size_y=1.22*M; l.energy=30; l.color=(.84,.95,1); o=bpy.data.objects.new('Luz fluorescente',l); C['Techo'].objects.link(o); o.location=(x,y,ZT-.10)
    tub=nuevo('Tuberia',lin('4A4B4D'),.5,.8); ensucia(tub,amp=.5,esc=6,tinte=(.03,.026,.02),oxido=.5)
    for x,r in((XM+.12,.03),(XM+.21,.018),(XB-.2,.024)): cil('Tuberia',(x,(Y0+Y1)/2,ZT-.30+r),r,Y1-Y0,tub,C['Techo'],rot=(math.pi/2,0,0),v=16)
    for y in(-4.6,5.2): caja('Cartelera',(XM+.02,y,1.55*M),(.035,1.1*M,1.5*M),nuevo('Cartelera',lin('1B1E21'),.3) if y==-4.6 else bpy.data.materials['Metro Cartelera'],C['Muro'],.006)
    bpy.ops.mesh.primitive_cube_add(size=1,location=((XM+XB+3)/2,(Y0+Y1)/2,ZT/2-.3)); ne=bpy.context.object; ne.name='Neblina'; ne.scale=(XB-XM+3.2,Y1-Y0,ZT+.9); ne.display_type='WIRE'; mv=bpy.data.materials.new('Metro Neblina'); mv.use_nodes=True; nt=mv.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type!='OUTPUT_MATERIAL']; vs=nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value=float(os.environ.get('NIEBLA','.006')); vs.inputs['Anisotropy'].default_value=.35; vs.inputs['Color'].default_value=(.9,.92,1,1); nt.links.new(vs.outputs[0],nt.nodes['Material Output'].inputs['Volume']); ne.data.materials.append(mv)
    for q in list(ne.users_collection): q.objects.unlink(ne)
    R.objects.link(ne)
    # --- via y tren plateado (sin logos); el tren corre por Y
    caja('Fondo de via',(XB+1.5,(Y0+Y1)/2,-.75),(3.,Y1-Y0,.1),nuevo('Balasto',lin('2B2A28'),.9),C['Via']); caja('Pared de anden',(XB+.01,(Y0+Y1)/2,-.4),(.04,Y1-Y0,.8),conc,C['Via']); caja('Muro de via',(XB+3.,(Y0+Y1)/2,ZT/2-.3),(.1,Y1-Y0,ZT+.9),nuevo('Tunel',lin('3A3936'),.85),C['Via'])
    for x in(XB+.62,XB+1.58): caja('Riel',(x,(Y0+Y1)/2,-.64),(.05,Y1-Y0,.1),nuevo('Riel',lin('6A6660'),.35,1.) if x==XB+.62 else bpy.data.materials['Metro Riel'],C['Via'],.004)
    inox=nuevo('Acero del tren',lin('B9BCBF'),.3,1.); nt=inox.node_tree; N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); wv=N.new('ShaderNodeTexWave'); wv.bands_direction='Z'; wv.inputs['Scale'].default_value=22; wv.inputs['Distortion'].default_value=0; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.01; L.new(tc.outputs['Object'],wv.inputs['Vector']); L.new(wv.outputs['Fac'],bu.inputs['Height']); L.new(bu.outputs[0],N['Principled BSDF'].inputs['Normal'])
    ensucia(inox,amp=.35,esc=2,tinte=(.06,.055,.05),abajo=.5,alto=.2,chorro=.6); liso=nuevo('Acero liso',lin('C6C9CC'),.26,1.); ensucia(liso,amp=.3,esc=2.5,tinte=(.06,.055,.05),chorro=.5); vid=nuevo('Vidrio del tren',lin('1B2226'),.08); vid.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.86,.62,1); vid.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.12; gom=nuevo('Hule',lin('17181A'),.7)
    tren=bpy.data.objects.new('Tren',None); C['Tren'].objects.link(tren); xt=XB+1.12; an=2.5*M*.82; lc=17*M*.5; z0=-.52; alt=3.5*M*.8
    for k in range(5):
        y=Y0+lc/2+k*(lc+.12); P=[caja(f'Carro {k+1}',(xt,y,z0+alt/2+.25),(an,lc,alt-.3),inox,C['Tren'],.05), caja(f'Faldon {k+1}',(xt,y,z0+.2),(an*.96,lc*.97,.3),nuevo('Bajos',lin('2A2B2D'),.7) if k==0 else bpy.data.materials['Metro Bajos'],C['Tren'],.02), caja(f'Techo del carro {k+1}',(xt,y,z0+alt+.13),(an*.9,lc*.98,.12),liso,C['Tren'],.05)]
        for j in range(5):
            yy=y-lc/2+lc*(j+.5)/5; puerta=j in(1,3)
            if puerta:
                for d in(-.5,.5): P.append(caja('Hoja de puerta',(xt-an/2-.008,yy+d*.31*M*1.3,z0+alt*.5+.1),(.012,.6*M,alt*.74),liso,C['Tren'],.004)); P.append(caja('Ventana de puerta',(xt-an/2-.016,yy+d*.31*M*1.3,z0+alt*.66),(.01,.36*M,alt*.3),vid,C['Tren'],.01))
                P.append(caja('Junta de puerta',(xt-an/2-.016,yy,z0+alt*.5+.1),(.008,.02,alt*.74),gom,C['Tren']))
            else: P.append(caja('Ventana',(xt-an/2-.012,yy,z0+alt*.66),(.01,lc/5*.74,alt*.26),vid,C['Tren'],.012)); P.append(caja('Marco de ventana',(xt-an/2-.008,yy,z0+alt*.66),(.008,lc/5*.8,alt*.30),gom,C['Tren'],.012))
        for q in P: q.parent=tren
    # --- hojas de papel: blancas con renglones que no se leen
    pa=nuevo('Papel',lin('ECE9E1'),.7); nt=pa.node_tree; N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); mp_=N.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value=(1,34,1); L.new(tc.outputs['UV'],mp_.inputs[0]); br=N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.33; br.inputs['Row Height'].default_value=1; br.inputs['Mortar Size'].default_value=.33; br.inputs['Mortar Smooth'].default_value=0; br.inputs['Color1'].default_value=(.2,.2,.2,1); br.inputs['Color2'].default_value=(.9,.9,.9,1); br.inputs['Mortar'].default_value=(1,1,1,1); L.new(mp_.outputs[0],br.inputs['Vector'])
    g=N.new('ShaderNodeTexGradient'); L.new(tc.outputs['UV'],g.inputs[0]); mx=N.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.5; mx.inputs[1].default_value=lin('ECE9E1')+(1,); L.new(br.outputs['Color'],mx.inputs[2]); L.new(mx.outputs[0],N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Subsurface Weight'].default_value=.3; N['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.02,.02,.02)
    HO=[((-.62,-.9,.26),(1.2,.3,.5),(.5,.25)),((-.15,.4,1.42),(.5,-.6,1.9),(.7,.3)),((.72,-.5,.82),(-.9,.4,.3),(.4,.5)),((.95,.6,1.12),(.3,1.1,-.6),(.6,.2)),((-.78,.9,1.58),(-.4,.2,1.2),(.8,.35)),((.38,-1.6,.045),(0,.03,.7),(.12,.05)),((-.2,1.7,.9),(1.4,-.3,2.2),(.5,.4)),((1.25,-1.2,.5),(.8,.9,.2),(.6,.3))]
    for i,(c,r,cu) in enumerate(HO): hoja(f'Hoja {i+1}',c,r,pa,C['Hojas'],cu,i)
    w=bpy.data.worlds.new('Metro'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.022,.025,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.
    return R,tren
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); R,tren=crea(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1])); print('metro: objetos',len(bpy.data.objects),'materiales',len(bpy.data.materials))
