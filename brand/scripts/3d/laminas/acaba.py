"""acaba.py salida.blend [res] : arma las piezas en cuadros, abre UV y hornea color, relieve, rugosidad y sombra de contacto"""
import bpy,sys,os,time,numpy as np,cv2
sys.path.insert(0,'.'); from color import color,rug
t0=time.time(); RES=int(sys.argv[2]) if len(sys.argv)>2 else 2048; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
GR={'Piel':(['cabeza','oreja'],2),'Cuerpo':(['cuerpo'],.5),'Cara':(['ojos','nariz','pestana'],1),'Capucha':(['capucha','cuello','forro'],2),'Ropa':(['sudadera','vuelta','cordon','punta','shorts'],2),'Tenis':(['suela','media','corte','collar','lengua','ojal','correa0','correa1','correa2'],1)}
ESP=('oreja','suela','media','corte','collar','lengua','ojal','correa0','correa1','correa2'); IDS=sum([g[0] for g in GR.values()],[])
U=lambda V:np.stack([V[:,0]/1302,(450-V[:,1])/1302,1-(V[:,2]-40)/1302],1); inv=lambda P:np.stack([P[...,0]*1302,450-P[...,1]*1302,40+(1-P[...,2])*1302],-1)
from scipy.sparse import coo_matrix
def surco(P,N,ids):
    """relieve fino de las costuras del gorro: altura por texel -> inclinacion de la normal en el espacio de la textura"""
    from forma import orilla
    m=ids==IDS.index('capucha'); h=np.zeros(P.shape[:2]); Q=P[m]; X=Q[:,0]; o=orilla(Q); D=Q[:,1]; h[m]=-2.6*np.exp(-(X/2.4)**2)+.9*np.exp(-((np.abs(X)-7)/4.)**2)-1.5*np.exp(-((o-46)/2.6)**2)+.6*np.exp(-((np.abs(o-46)-7)/4.)**2)
    e=cv2.erode(m.astype(np.uint8),np.ones((5,5)))>0; G=[]
    for ax in(1,0):
        dp=np.linalg.norm(np.gradient(P,axis=ax),axis=-1); d=np.gradient(h,axis=ax)/np.maximum(dp,1e-3); G.append(np.where(e&(dp<3),np.clip(d,-1.2,1.2),0))
    n=N*2-1; n[...,0]-=G[0]*n[...,2]; n[...,1]-=G[1]*n[...,2]; n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6); print('surco',int((np.abs(G[0])+np.abs(G[1])>.1).sum()),'texeles'); return (n*.5+.5).astype(N.dtype)
from pule import pule,acomoda
def visera(k,V):
    """la orilla de enfrente del gorro termina roma, no en pico"""
    if k!='capucha': return V
    m=V[:,1].max(); D0=m-58; w=np.exp(-(V[:,0]/170)**4)*np.clip((330-V[:,2])/90,0,1); t=np.maximum(V[:,1]-D0,0); V=V.copy(); V[:,1]-=.42*t*w; V[:,2]+=.0016*t*t*w; print('visera',round(m),V[V[:,1]>m-30][:,2].mean() if (V[:,1]>m-30).any() else ''); return V
def pieza(k):
    q=np.load(f'q_{k}.npz'); F=q['f']; V=visera(k,pule(k,acomoda(k,q['v']),F)); me=bpy.data.meshes.new(k); me.from_pydata(U(V).tolist(),[],[tuple(int(i) for i in f if i>=0) for f in F]); a=me.attributes.new('id','FLOAT','POINT'); a.data.foreach_set('value',np.full(len(V),IDS.index(k),np.float32)); o=bpy.data.objects.new(k,me); sc.collection.objects.link(o)
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return o
def sel(L):
    for o in bpy.data.objects: o.select_set(o in L)
    bpy.context.view_layer.objects.active=L[0]
OB={}
for g,(ps,_) in GR.items():
    fijas=[pieza(k) for k in ps if not(g=='Piel' and k=='oreja')]; sel(fijas); bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=g; OB[g]=o
OB['Oreja']=pieza('oreja'); OB['Oreja'].name='Oreja'; GR['Oreja']=(['oreja'],1)
def espejo(o,n):
    p=o.copy(); p.data=o.data.copy(); p.name=n; sc.collection.objects.link(p); C=np.empty(len(p.data.vertices)*3); p.data.vertices.foreach_get('co',C); C=C.reshape(-1,3); C[:,0]*=-1; p.data.vertices.foreach_set('co',C.ravel()); p.data.flip_normals(); p.data.update(); return p
sombra=[espejo(OB['Oreja'],'OrejaI'),espejo(OB['Tenis'],'TenisI')]
for g,o in OB.items():
    sel([o]); bpy.ops.object.mode_set(mode='EDIT')
    def encimadas(T=2048):      # caras cuyo centro cae dentro de otra cara lejana
        u=o.data.uv_layers.active.data; q=np.empty(len(u)*2); u.foreach_get('uv',q); q=q.reshape(-1,2); idx=[list(p.loop_indices) for p in o.data.polygons]; cen=np.array([list(p.center) for p in o.data.polygons]); mal=np.zeros(len(idx),bool); ce=np.array([q[li].mean(0) for li in idx]); px=np.clip((ce*T).astype(int),0,T-1)
        for sent in (1,-1):
            mk=np.full((T,T),-1,np.int32)
            for k in range(len(idx))[::sent]: cv2.fillConvexPoly(mk,np.int32(q[idx[k]]*T*16),int(k),shift=4)
            v=mk[px[:,1],px[:,0]]; m=(v>=0)&(np.linalg.norm(cen[v]-cen,axis=1)>.012); mal|=m; mal[v[m]]=True
        return mal
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.0,island_margin=.004,area_weight=.3)
    for vez in range(9):
        bpy.ops.object.mode_set(mode='OBJECT'); mal=encimadas(); print(g,'vuelta',vez,'encimes',int(mal.sum()),flush=True)
        if not mal.any(): break
        o.data.polygons.foreach_set('select',mal); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_more(); bpy.ops.uv.smart_project(angle_limit=.6-.05*vez,island_margin=.002,area_weight=0); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin=.003)
    if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
print('uv',round(time.time()-t0),flush=True)
def nodos(o,tipo):
    m=bpy.data.materials.new('t'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; c=N.new('ShaderNodeTexCoord').outputs['Object']
    def ru(esc,det,mp=(1,1,1)): mm=N.new('ShaderNodeMapping'); mm.inputs['Scale'].default_value=mp; L.new(c,mm.inputs[0]); q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=esc; q.inputs['Detail'].default_value=det; L.new(mm.outputs[0],q.inputs['Vector']); return q.outputs[0]
    def op(k,a,b):
        q=N.new('ShaderNodeMath'); q.operation=k
        for i,v in enumerate((a,b)): (setattr(q.inputs[i],'default_value',v) if isinstance(v,(int,float)) else L.new(v,q.inputs[i]))
        return q.outputs[0]
    if tipo in('pos','ruido'):
        e=N.new('ShaderNodeEmission')
        if tipo=='pos': L.new(c,e.inputs[0])
        else:
            q=N.new('ShaderNodeCombineColor'); a=N.new('ShaderNodeAttribute'); a.attribute_name='id'; L.new(ru(420,2),q.inputs[0]); L.new(ru(45,4),q.inputs[1]); L.new(a.outputs['Fac'],q.inputs[2]); L.new(q.outputs[0],e.inputs[0])
        L.new(e.outputs[0],N['Material Output'].inputs[0])
    else:
        L_={'tela':[(ru(520,2),.0011),(ru(230,3),.0010),(ru(40,2),.0022)],'piel':[(ru(520,3),.00032),(ru(900,2),.0002),(ru(24,2),.0007)],'liso':[(ru(500,2),.00025)],'cuero':[(ru(760,3),.00024)]}[tipo]; s=0.
        for a,k in L_: s=op('ADD',op('MULTIPLY',a,k),s)
        b=N.new('ShaderNodeBump'); b.inputs['Distance'].default_value=1.; b.inputs['Strength'].default_value=1.; L.new(s,b.inputs['Height']); L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal'])
    o.data.materials.clear(); o.data.materials.append(m); return m
def hornea(o,tipo,r,s,flo=False):
    im=bpy.data.images.new('h',r,r,float_buffer=flo); im.colorspace_settings.name='Non-Color'; nt=o.data.materials[0].node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; sc.cycles.samples=s; sel([o]); sc.render.bake.margin=10; bpy.ops.object.bake(type=tipo); b=np.empty(r*r*4,np.float32); im.pixels.foreach_get(b); bpy.data.images.remove(im); return b.reshape(r,r,4)
w=bpy.data.worlds.new('b'); sc.world=w; w.light_settings.distance=.13
def imagen(n,a,col):
    r=a.shape[0]; im=bpy.data.images.new(n,r,r); im.colorspace_settings.name='sRGB' if col else 'Non-Color'; b=np.ones((r,r,4),np.float32); b[...,:3]=a; im.pixels.foreach_set(b.ravel()); im.update()
    if not col: im.pack(); return im
    import tempfile; q=os.path.join(tempfile.mkdtemp(),n+'.jpg'); cv2.imwrite(q,(np.clip(b[::-1,:,2::-1],0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); bpy.data.images.remove(im); im=bpy.data.images.load(q); im.name=n; im.colorspace_settings.name='sRGB'; im.pack(); return im      # color en JPEG: la mitad de peso
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-8,1)**(1/2.4)-.055)
tex={'Piel':'piel','Cuerpo':'piel','Oreja':'piel','Cara':'liso','Capucha':'tela','Ropa':'tela','Tenis':'cuero'}; FIN={}; MET={}
def ceja_(g,s):
    """la linea del parpado se quita al medir la sombra de la piel: al parpadear no debe quedar una sombra pintada"""
    if g!='Piel': return
    me=OB['Cara'].data; n=len(me.vertices); i=np.empty(n,np.float32); me.attributes['id'].data.foreach_get('value',i); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); c[np.round(i)==IDS.index('pestana'),2]+=50*s; me.vertices.foreach_set('co',c.ravel()); me.update()
for g,o in OB.items():
    t1=time.time(); r=int(RES*GR[g][1]); nodos(o,'pos'); P=inv(hornea(o,'EMIT',r,1,True)[...,:3]); nodos(o,'ruido'); R=hornea(o,'EMIT',r,1,True); nodos(o,tex[g]); N=hornea(o,'NORMAL',r,4)[...,:3]; ids2=np.round(R[...,2]).astype(int); N[np.isin(ids2,[IDS.index(x) for x in('ojos','punta')])]=(.5,.5,1.); N=surco(P,N,ids2) if g=='Capucha' else N; ceja_(g,1); [setattr(OB[c],'hide_render',g in('Piel','Oreja','Cuerpo')) for c in ('Capucha','Ropa','Tenis')]; sombra[1].hide_render=g in('Piel','Oreja','Cuerpo'); [setattr(x,'hide_render',g=='Capucha') for x in (OB['Oreja'],sombra[0])]; A=hornea(o,'AO',r//2,32)[...,0]; [setattr(x,'hide_render',False) for x in (OB['Capucha'],OB['Ropa'],OB['Tenis'],sombra[1],OB['Oreja'],sombra[0])]; ceja_(g,-1); A=cv2.resize(cv2.GaussianBlur(A,(0,0),3.2*r/4096 if tex[g]=='tela' else 1.1),(r,r)); A=np.clip(A,.38,1) if tex[g]=='tela' else A; A[ids2==IDS.index('ojos')]=1
    ids=np.round(R[...,2]).astype(int).ravel(); C=np.zeros((r*r,3)); Ru=np.full(r*r,.8); Q=P.reshape(-1,3)
    for k in GR[g][0]: m=ids==IDS.index(k); C[m]=color(k,Q[m]) if m.any() else 0; Ru[m]=rug(k)
    C=C.reshape(r,r,3); f=1+(R[...,0]-.5)*(.40 if tex[g]=='tela' else .16)+(R[...,1]-.5)*(.16 if tex[g]!='liso' else 0); f=np.where(np.isin(ids.reshape(r,r),[IDS.index('ojos')]),1,f)
    C=C+((ids.reshape(r,r)==IDS.index('sudadera'))|(ids.reshape(r,r)==IDS.index('vuelta')))[...,None]*(np.clip((R[...,0]-.52)*2.2,0,1)[...,None]*np.array([.030,.045,.085])) if g=='Ropa' else C
    am={'Cara':.35,'Capucha':.46,'Ropa':.55}.get(g,.62); ao=1-am*(1-np.clip(A*1.08,0,1)); C=np.clip(C*f[...,None]*ao[...,None]**(np.array([.96,1.,1.04]) if tex[g]=='tela' else np.array([.85,1.,1.1])),0,1); FIN[g]=(srgb(C),N,Ru.reshape(r,r)); MET[g]=.85*(ids.reshape(r,r)==IDS.index('punta')); print(g,r,round(time.time()-t1),'s',flush=True)
for g,(C,N,Ru) in FIN.items():
    m=bpy.data.materials.new('Weima '+g); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; t=lambda im:(lambda q:(setattr(q,'image',im),q)[1])(nt.nodes.new('ShaderNodeTexImage')); nt.links.new(t(imagen(g+'_color',C,True)).outputs[0],p.inputs['Base Color']); v=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t(imagen(g+'_relieve',N,False)).outputs[0],v.inputs['Color']); nt.links.new(v.outputs[0],p.inputs['Normal'])
    p.inputs['Specular IOR Level'].default_value={'Capucha':.12,'Ropa':.12}.get(g,.4);
    if g in('Capucha','Ropa'): p.inputs['Sheen Weight'].default_value=.22; p.inputs['Sheen Roughness'].default_value=.45; p.inputs['Sheen Tint'].default_value=(1,.97,.93,1) if g=='Capucha' else (.55,.68,1,1)
    u=np.unique(Ru)
    if len(u)>1 and g in('Cara','Tenis','Ropa'):
        q=cv2.resize(Ru.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA); s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t(imagen(g+'_rugosidad',np.stack([0*q+1,q,cv2.resize(MET.get(g,0*Ru).astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)],-1),False)).outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],p.inputs['Roughness']); nt.links.new(s.outputs[2],p.inputs['Metallic']) if g=='Ropa' else None
    else: p.inputs['Roughness'].default_value=float(np.median(Ru))
    OB[g].data.materials.clear(); OB[g].data.materials.append(m)
for s in sombra: bpy.data.objects.remove(s)
espejo(OB['Oreja'],'OrejaI'); OB['Oreja'].name='OrejaD'; espejo(OB['Tenis'],'TenisI'); OB['Tenis'].name='TenisD'

# cada prenda por separado: el cuerpo se queda y la ropa se cambia por coleccion
o=OB['Ropa']; me=o.data; idv=np.empty(len(me.vertices),np.float32); me.attributes['id'].data.foreach_get('value',idv); sh=np.round(idv)==IDS.index('shorts'); me.polygons.foreach_set('select',np.array([sh[p.vertices[0]] for p in me.polygons])); sel([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
[setattr(x,'name','Short') for x in bpy.context.selected_objects if x is not o]; o.name='Sudadera'; OB['Piel'].name='Cabeza'
import bmesh      # sin puntos sueltos: al separar prendas quedaban colgados
for x in bpy.data.objects:
    if x.type=='MESH': b=bmesh.new(); b.from_mesh(x.data); L_=[v for v in b.verts if not v.link_faces]; print(x.name,'sueltos',len(L_)) if L_ else None; bmesh.ops.delete(b,geom=L_,context='VERTS'); b.to_mesh(x.data); b.free()
for n,L in (('Weima',('Cabeza','Cara','OrejaD','OrejaI','Cuerpo')),('Ropa 01',('Capucha','Sudadera','Short','TenisD','TenisI'))):
    c=bpy.data.collections.new(n); sc.collection.children.link(c)
    for k in L: x=bpy.data.objects[k]; [q.objects.unlink(x) for q in list(x.users_collection)]; c.objects.link(x)
for x in bpy.data.objects:
    if x.type=='MESH': q_=x.modifiers.new('Suave','SUBSURF'); q_.levels=0; q_.render_levels=1
import espalda; espalda.crea(); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1])); print('listo',round(time.time()-t0))
