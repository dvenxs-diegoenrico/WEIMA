"""patineta.py : la tabla de Weima, como en las escenas aprobadas. Base azul desgastada con WEIMA y estrellas rojas, lija Tinta, canto de madera, ruedas Crema, ejes de metal.
Va en su coleccion (oculta al renderizar salvo que se pida) y sigue al hueso `patineta`. `python3 patineta.py salida.blend` la guarda sola."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix
U=lambda x,d,z:(x/1302,(450-d)/1302,1-(z-40)/1302); PISO=1342
def lin(h): return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4))
def grafico(w=2048,h=520):
    """base de la tabla: cobalto gastado a crema por parches, WEIMA en tinta y estrellas rojas. Devuelve imagen de Blender"""
    import cv2; from PIL import Image,ImageDraw
    rs=np.random.default_rng(7); n=sum(cv2.resize(rs.normal(0,1,(h//s,w//s)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*a for s,a in((120,1.),(48,.55),(16,.3),(5,.16))); n/=n.std()
    yy,xx=np.mgrid[0:h,0:w]; cen=np.exp(-((xx-w*.5)/(w*.33))**2-((yy-h*.5)/(h*.42))**2)      # mas gastado al centro, donde resbala
    m=np.clip((n+2.3*cen-1.25)*2.6,0,1); a=np.array((0,71,187),float); c=np.array((240,234,222),float); im=a+(c-a)*m[...,None]; im*=(1+.05*cv2.GaussianBlur(rs.normal(0,1,(h,w)).astype(np.float32),(0,0),1.2))[...,None]
    I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); L=Image.open('mg/as/logo-crema.png').convert('RGBA'); LA=np.array(L); cre=(np.abs(LA[...,:3].astype(int)-np.array((242,235,221))).sum(-1)<90)&(LA[...,3]>128)
    P=Image.fromarray(np.dstack([np.full(LA.shape[:2]+(3,),(16,24,32),np.uint8),np.where(cre,255,0).astype(np.uint8)]),'RGBA').crop((0,0,1195,278)); hw=int(w*.50); P=P.resize((hw,int(hw*278/1195)),Image.LANCZOS)
    r=(rs.uniform(0,1,P.size[::-1])>.06)&(cv2.resize(rs.normal(0,1,(P.size[1]//9,P.size[0]//9)).astype(np.float32),P.size,interpolation=cv2.INTER_CUBIC)>-1.25); P.putalpha(Image.fromarray((np.array(P.getchannel('A'))*r).astype(np.uint8))); I.paste(P,((w-hw)//2,(h-P.size[1])//2),P)
    d=ImageDraw.Draw(I)
    def estrella(cx,cy,R_,g):
        pts=[(cx+(R_ if i%2==0 else R_*.42)*math.cos(math.radians(g+i*36-90)),cy+(R_ if i%2==0 else R_*.42)*math.sin(math.radians(g+i*36-90))) for i in range(10)]; d.polygon(pts,fill=(200,16,46))
    estrella(w*.115,h*.36,62,12); estrella(w*.875,h*.62,52,-18); estrella(w*.80,h*.24,30,8)
    q=np.array(I).astype(np.float32)/255; ray=cv2.GaussianBlur((rs.uniform(0,1,(h,w))>.9985).astype(np.float32),(0,0),(.6))[...,None]; ray=cv2.blur(ray,(90,2))[...,None]*26; q=np.clip(q*(1-np.clip(ray,0,.5))+np.clip(ray,0,.5)*.82,0,1)      # rayones a lo largo
    b=bpy.data.images.new('Patineta_color',w,h); b.pixels.foreach_set(np.dstack([q[::-1],np.ones((h,w,1),np.float32)]).ravel()); b.pack(); return b
def mat(n,c,r,met=0):
    m=bpy.data.materials.new('Weima '+n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=tuple(c)+(1,); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=met; return m
def crea(A=None,largo=930,ancho=236,alto=78,D0=400):
    col=bpy.data.collections.new('Patineta'); bpy.context.scene.collection.children.link(col); M=dict(lija=mat('Lija',lin('101820'),.97),base=mat('Tabla',lin('0047BB'),.5),canto=mat('Madera',lin('C9A26E'),.6),rueda=mat('Rueda',lin('EFE7D6'),.38),eje=mat('Eje',lin('C9C5BF'),.32,1.))
    nt=M['base'].node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=grafico(); nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.25
    nl=M['lija'].node_tree; no=nl.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2600; bu=nl.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.0006; nl.links.new(no.outputs[0],bu.inputs['Height']); nl.links.new(bu.outputs[0],nl.nodes['Principled BSDF'].inputs['Normal'])
    # madera con veta en el canto, uretano con algo de luz adentro y mugre en las ruedas, metal cepillado
    nc=M['canto'].node_tree; tc=nc.nodes.new('ShaderNodeTexCoord'); mp=nc.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2,2,900); nc.links.new(tc.outputs['Object'],mp.inputs[0]); nw=nc.nodes.new('ShaderNodeTexNoise'); nw.inputs['Scale'].default_value=3; nc.links.new(mp.outputs[0],nw.inputs['Vector']); cr=nc.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=lin('8A6234')+(1,); cr.color_ramp.elements[1].color=lin('E0C08A')+(1,); nc.links.new(nw.outputs[0],cr.inputs[0]); nc.links.new(cr.outputs[0],nc.nodes['Principled BSDF'].inputs['Base Color'])
    nr=M['rueda'].node_tree; pr=nr.nodes['Principled BSDF']; pr.inputs['Subsurface Weight'].default_value=.35; pr.inputs['Subsurface Radius'].default_value=(.02,.016,.01); pr.inputs['Coat Weight'].default_value=.2; n2=nr.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=60; n2.inputs['Detail'].default_value=5; mx=nr.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[1].default_value=lin('EFE7D6')+(1,); cr2=nr.nodes.new('ShaderNodeValToRGB'); cr2.color_ramp.elements[0].position=.35; cr2.color_ramp.elements[0].color=(.35,.32,.28,1); cr2.color_ramp.elements[1].position=.62; nr.links.new(n2.outputs[0],cr2.inputs[0]); mx.inputs[0].default_value=1; nr.links.new(cr2.outputs[0],mx.inputs[2]); nr.links.new(mx.outputs[0],pr.inputs['Base Color'])
    ne=M['eje'].node_tree; pe=ne.nodes['Principled BSDF']; pe.inputs['Anisotropic'].default_value=.6; n3=ne.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=90; m3=ne.nodes.new('ShaderNodeMath'); m3.operation='MULTIPLY_ADD'; ne.links.new(n3.outputs[0],m3.inputs[0]); m3.inputs[1].default_value=.25; m3.inputs[2].default_value=.2; ne.links.new(m3.outputs[0],pe.inputs['Roughness'])
    ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
    nx,ny=56,12; b=bmesh.new(); V=[]; L=largo/2; W=ancho/2; uv=b.loops.layers.uv.new('UVMap')
    for i in range(nx+1):
        x=-L+2*L*i/nx; t=abs(x)/L; w=W*math.sqrt(max(0,1-((abs(x)-(L-W))/W)**2))**.8 if abs(x)>L-W else W; w=max(w,3); k=62*ss(.64,1.,t)**1.35
        for j in range(ny+1):
            y=-w+2*w*j/ny; conc=7*(abs(y)/W)**2; v=b.verts.new(U(x,D0+y,PISO-alto+14-k-conc)); v.index=len(V); V.append((v,(x+L)/(2*L),(y+W)/(2*W)))
    for i in range(nx):
        for j in range(ny):
            q=[V[i*(ny+1)+j],V[i*(ny+1)+j+1],V[(i+1)*(ny+1)+j+1],V[(i+1)*(ny+1)+j]]; f=b.faces.new([a[0] for a in q]); f.smooth=True
            for l,a in zip(f.loops,q): l[uv].uv=(a[1],a[2])
    me=bpy.data.meshes.new('Patineta'); b.normal_update(); b.to_mesh(me); b.free(); o=bpy.data.objects.new('Patineta',me); col.objects.link(o); [me.materials.append(M[k]) for k in('lija','base','canto')]
    s=o.modifiers.new('Grosor','SOLIDIFY'); s.thickness=14/1302; s.offset=-1; s.material_offset=1; s.material_offset_rim=2; s.use_even_offset=True; sb=o.modifiers.new('Suave','SUBSURF'); sb.levels=1; sb.render_levels=2; piezas=[o]
    def cil(n,r,l,c,m_,v=48,bis=0):
        bpy.ops.mesh.primitive_cylinder_add(radius=r/1302,depth=l/1302,vertices=v,location=U(*c),rotation=(math.pi/2,0,0)); e=bpy.context.object; e.name=n; e.data.materials.append(M[m_])
        if bis: bv=e.modifiers.new('b','BEVEL'); bv.width=bis/1302; bv.segments=5
        piezas.append(e); return e
    for sx in(-1,1):      # ejes: base atornillada, percha y eje; cuatro ruedas con cara hundida
        x=sx*(L-205); zr=PISO-34; cil('Eje',8.5,ancho-6,(x,D0,zr),'eje'); cil('Percha',19,112,(x,D0,zr-9),'eje',24,5)
        bpy.ops.mesh.primitive_cube_add(size=1,location=U(x-sx*10,D0,PISO-alto+30)); c=bpy.context.object; c.scale=(76/1302,62/1302,13/1302); c.name='Base del eje'; c.data.materials.append(M['eje']); bv=c.modifiers.new('b','BEVEL'); bv.width=5/1302; bv.segments=3; piezas.append(c)
        for sy in(-1,1):
            r=cil('Rueda',34,42,(x,D0+sy*(W-34),zr),'rueda',56,11); cil('Balero',13,44,(x,D0+sy*(W-34),zr),'eje',24,2)
            for sd in(-1,1):      # tornillos en la lija
                bpy.ops.mesh.primitive_cylinder_add(radius=3.4/1302,depth=3/1302,vertices=12,location=U(x-sx*10+sd*26,D0+sy*20,PISO-alto+13.5-7*(20/W)**2)); t_=bpy.context.object; t_.name='Tornillo'; t_.data.materials.append(M['eje']); piezas.append(t_)
    for q in piezas:
        for c in list(q.users_collection): c.objects.unlink(q)
        col.objects.link(q); q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons))
        if q.name!='Patineta': q.data.polygons.foreach_set('use_smooth',[len(f.vertices)==4 for f in q.data.polygons])      # tapas planas, costado liso
        if A: q.parent=A; q.parent_type='BONE'; q.parent_bone='patineta'; q.matrix_parent_inverse=(A.matrix_world@A.data.bones['patineta'].matrix_local@Matrix.Translation((0,A.data.bones['patineta'].length,0))).inverted(); q.hide_render=True
    return col
if __name__=='__main__':
    import sys,os; bpy.ops.wm.read_factory_settings(use_empty=True); crea(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1])); print('patineta: piezas',len(bpy.data.collections['Patineta'].objects))
