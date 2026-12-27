"""vestir.py esqueleto.blend salida.blend [res] : quita la ropa 01 y le pone otra al mismo cuerpo. Pesos heredados del cuerpo, tela horneada.
Una prenda nueva = una funcion en forma.py, su q_*.npz (quads.py) y una linea en PRENDAS."""
import bpy,sys,os,numpy as np; sys.path.insert(0,'.')
from scipy.sparse import coo_matrix; from scipy.spatial import cKDTree
from pule import pule,acomoda; import craneo
R=int(sys.argv[3]) if len(sys.argv)>3 else 2048
sys.path.insert(0,'..'); from color import PIEL
CONJ=sys.argv[4] if len(sys.argv)>4 else 'ropa02'
PRENDAS={'ropa02':[('playera','Playera',(.86,.80,.70),[('muslo','cadera'),('cola','cadera'),('mano','antebrazo'),('dedo','antebrazo'),('pulgar','antebrazo')],28,.45,.93),
         ('pantalon','Pantalon',(.0062,.0095,.0145),[('cola','cadera'),('punta','pie')],40,.8,.93)],      # color lineal: Crema y Tinta
         'desnudo':[('desnudo','CuerpoDesnudo',tuple(float(x) for x in PIEL),[],3,.22,.55)]}[CONJ]      # cuerpo para verse sin ropa: misma piel, mismos huesos
OCULTA={'ropa02':('Capucha','Sudadera','Short'),'desnudo':('Capucha','Sudadera','Short','TenisI','TenisD','Cuerpo')}[CONJ]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); sc=bpy.context.scene; O=bpy.data.objects; A=O['Esqueleto']
def co(o): c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); return np.stack([c[:,0]*1302,450-c[:,1]*1302,40+(1-c[:,2])*1302],1)
U=lambda V:np.stack([V[:,0]/1302,(450-V[:,1])/1302,1-(V[:,2]-40)/1302],1)
c=O['Cuerpo']; VC=co(c); N=[g.name for g in c.vertex_groups]; N+=[b.name for b in A.data.bones if b.use_deform and b.name not in N]; IX={n:i for i,n in enumerate(N)}; W=np.zeros((len(VC),len(N)))
for v in c.data.vertices:
    for g in v.groups: W[v.index,IX[c.vertex_groups[g.group].name]]=g.weight
T=cKDTree(VC); ropa=bpy.data.collections.new('Ropa 02' if CONJ=='ropa02' else 'Sin ropa'); (sc.collection.children[0] if False else sc.collection).children.link(ropa)
for n in OCULTA: O[n].hide_render=O[n].hide_viewport=True
hecho=[]
for k,nom,col,cambia,ns,esc,rug in PRENDAS:
    q=np.load(f'q_{k}.npz'); F=q['f']; V=pule('x',q['v'],F,4 if CONJ=='ropa02' else 2); me=bpy.data.meshes.new(nom); me.from_pydata(U(V).tolist(),[],[tuple(int(i) for i in f if i>=0) for f in F])
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(nom,me); ropa.objects.link(o)
    d,j=T.query(V,k=6); w=1/np.maximum(d,1)**2; Q=(W[j]*w[...,None]).sum(1)/w.sum(1)[:,None]
    for a,y in cambia:
        for x in range(len(N)):
            if N[x].split('.')[0].startswith(a): z=y+('.'+N[x].split('.')[1] if y in('antebrazo','muslo','espinilla','pie') else ''); Q[:,IX[z]]+=Q[:,x]; Q[:,x]=0
    e=np.array([tuple(x.vertices) for x in me.edges]); M=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(V),)*2).tocsr(); g=np.asarray(M.sum(1)).ravel()[:,None]
    for _ in range(ns): Q=.5*Q+.5*(M@Q)/g
    Q[Q<.01]=0; t=np.sort(Q,1)[:,-4][:,None]; Q[Q<t]=0; Q/=Q.sum(1,keepdims=True)
    for x in np.nonzero(Q.max(0)>0)[0]:
        g_=o.vertex_groups.new(name=N[x]); 
        for i in np.nonzero(Q[:,x])[0]: g_.add([int(i)],float(Q[i,x]),'REPLACE')
    # tela: tejido fino por ruido, horneado a color + relieve
    m=bpy.data.materials.new('Weima '+nom); m.use_nodes=True; nt=m.node_tree; L=nt.links; P=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); al=None
    for s_,a_ in((420/esc,.55),(1500/esc,.45)):
        n_=nt.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value=s_; n_.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],n_.inputs['Vector']); x_=nt.nodes.new('ShaderNodeMath'); x_.operation='MULTIPLY'; x_.inputs[1].default_value=a_; L.new(n_.outputs['Fac'],x_.inputs[0])
        if al is None: al=x_
        else: y_=nt.nodes.new('ShaderNodeMath'); y_.operation='ADD'; L.new(al.outputs[0],y_.inputs[0]); L.new(x_.outputs[0],y_.inputs[1]); al=y_
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0016*esc; bu.inputs['Strength'].default_value=.7; L.new(al.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],P.inputs['Normal']); P.inputs['Base Color'].default_value=(1,1,1,1); P.inputs['Roughness'].default_value=.93; me.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    hecho.append((o,m,col,al,V,rug))
# hornea
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; ar=A.data.pose_position; A.data.pose_position='REST'
for o,m,col,al,V,rug in hecho:
    nt=m.node_tree; L=nt.links; out={}
    for tipo,mu,r in(('NORMAL',4,R),('AO',24,R//2)):
        im=bpy.data.images.new(f'{o.name}_{tipo}',r,r,float_buffer=False); im.colorspace_settings.name='Non-Color'; n=nt.nodes.new('ShaderNodeTexImage'); n.image=im; nt.nodes.active=n; sc.cycles.samples=mu; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type=tipo,margin=12); a=np.empty(r*r*4,np.float32); im.pixels.foreach_get(a); out[tipo]=a.reshape(r,r,4); nt.nodes.remove(n)
    import cv2; ao=cv2.resize(cv2.GaussianBlur(out['AO'][...,0],(0,0),1.5),(R,R)); g=np.random.default_rng(3).normal(0,1,(R,R)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.1); g/=g.std(); C=np.array(col)[None,None]*(.55+.45*np.clip(ao,0,1)[...,None])*(1+(.022 if rug>.8 else .012)*g[...,None]); s=np.where(C<=.0031308,C*12.92,1.055*np.clip(C,0,1)**(1/2.4)-.055)
    ic=bpy.data.images.new(o.name+'_color',R,R); ic.pixels.foreach_set(np.dstack([s,np.ones((R,R))]).astype(np.float32).ravel()); ic.pack(); inn=bpy.data.images.new(o.name+'_relieve',R,R); inn.colorspace_settings.name='Non-Color'; inn.pixels.foreach_set(out['NORMAL'].ravel()); inn.pack()
    nt.nodes.clear(); P=nt.nodes.new('ShaderNodeBsdfPrincipled'); sa=nt.nodes.new('ShaderNodeOutputMaterial'); L.new(P.outputs[0],sa.inputs[0]); t1=nt.nodes.new('ShaderNodeTexImage'); t1.image=ic; L.new(t1.outputs[0],P.inputs['Base Color']); t2=nt.nodes.new('ShaderNodeTexImage'); t2.image=inn; nm=nt.nodes.new('ShaderNodeNormalMap'); L.new(t2.outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],P.inputs['Normal']); P.inputs['Roughness'].default_value=rug; P.inputs['Sheen Weight'].default_value=.12 if rug>.8 else 0
    for i in [i for i in bpy.data.images if i.name.startswith((o.name+'_NORMAL',o.name+'_AO'))]: bpy.data.images.remove(i)
    x=o.modifiers.new('Esqueleto','ARMATURE'); x.object=A; o.parent=A; x=o.modifiers.new('Subdivision','SUBSURF'); x.levels=0; x.render_levels=1
A.data.pose_position=ar
# cabeza sin gorro: control SinGorro
qc=np.load('q_cabeza.npz'); B=craneo.ancho(qc['v'])
for n in('Cabeza','OrejaI','OrejaD'):
    o=O[n]; P0=co(o); kq='cabeza' if n=='Cabeza' else 'oreja'; q=np.load(f'q_{kq}.npz'); s=1 if n=='Cabeza' or P0[:,0].mean()>0 else -1; v0=pule(kq,acomoda(kq,q['v']),q['f'])*[s,1,1]; v1=pule(kq,craneo.cabeza(q['v'],B,q['f']) if kq=='cabeza' else craneo.oreja(q['v']),q['f'])*[s,1,1]
    d,j=cKDTree(v0).query(P0); print('SinGorro',n,'empata a',round(float(d.max()),3)); nue=P0+(v1-v0)[j]
    if not o.data.shape_keys: o.shape_key_add(name='Basis',from_mix=False)
    k=o.shape_key_add(name='SinGorro',from_mix=False); k.data.foreach_set('co',U(nue).astype(np.float32).ravel()); k.value=1
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]),compress=True); print('listo')
