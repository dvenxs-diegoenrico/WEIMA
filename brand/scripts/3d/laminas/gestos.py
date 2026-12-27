"""gestos.py a.blend b.blend : parpados que cierran, y deslizadores de cara (shape keys) en Cabeza, Cara y Parpados. Se corre antes de esqueleto.py"""
import bpy,sys,os,numpy as np
sys.path.insert(0,'.'); from forma import calza,descalza,desajusta,ss,OJ,boca
K=[f'{n}.{l}' for n in('Parpadeo','Abre','Enojo','Pena','Sonrisa') for l in 'ID']+['Puchero','Resopla']
LIN=lambda X:300+30*(1-np.clip((X-114)/68,-1,1)**2)      # linea del ojo cerrado
BAJO=lambda X:298+60*np.sqrt(np.clip(1-((X-114)/59)**2,0,1))      # orilla de abajo de la abertura
def globo(X,Z,o): return OJ[1]+np.sqrt(np.maximum((OJ[3]+o)**2-((X-OJ[0])*.95)**2-((Z-OJ[2])*1.15)**2,60.))
U=lambda V:np.stack([V[:,0]/1302,(450-V[:,1])/1302,1-(V[:,2]-40)/1302],1)
def co(o): c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); return np.stack([c[:,0]*1302,450-c[:,1]*1302,40+(1-c[:,2])*1302],1)
def ceja(X,Z):
    """cuanto mueve cada deslizador de ceja a la piel de arriba del ojo (dz; Z crece hacia abajo)"""
    alto=ss(205,284,Z)*ss(345,300,Z); w=ss(20,62,X)*ss(215,165,X); arco=np.sqrt(np.clip(1-((X-114)/70)**2,0,1))
    return dict(Abre=-15*arco*ss(205,284,Z)*ss(330,300,Z),Enojo=(24*ss(135,45,X)-6*ss(110,185,X))*alto*w,Pena=(-13*ss(135,45,X)+9*ss(110,185,X))*alto*w)
def llaves(o,D):
    if not o.data.shape_keys: o.shape_key_add(name='Basis',from_mix=False)
    B=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',B); B=B.reshape(-1,3)
    for k in K:
        d=D.get(k); d=np.zeros_like(B) if d is None else d; s=o.shape_key_add(name=k,from_mix=False); s.data.foreach_set('co',(B+d*np.array([1,-1,-1])/1302).astype(np.float32).ravel()); s.value=0; s.slider_min=0; s.slider_max=1.
def lados(V,dz):
    r={}
    for n,z in dz.items():
        for l,q in(('I',V[:,0]>0),('D',V[:,0]<0)): d=np.zeros((len(V),3)); d[q,2]=z[q]; r[f'{n}.{l}']=d
    return r
def parpados():
    """dos conchas por ojo, cerradas, 2 u de grueso: la de arriba baja y la de abajo sube hasta la linea"""
    nx,ny=33,13; x=np.linspace(51,175,nx); t=np.linspace(0,1,ny); V0,V1,VA,F=[],[],[],[]
    for s in(1,-1):
        for cual in('arriba','abajo'):
            X=np.repeat(x[:,None],ny,1); T=np.repeat(t[None],nx,0); L=LIN(X); B=BAJO(X)
            if cual=='arriba': Z0=272+T*(289-272); Z1=278+T*(L+2.5-278); o0,o1=11.,3.6
            else: Z0=B+5+(1-T)*22; Z1=np.maximum(B,L)+22-T*(np.maximum(B,L)+22-np.minimum(B+5,L-1.5)); o0,o1=5.2,5.0
            b=len(np.concatenate(V0)) if V0 else 0
            for Z,o,W in((Z0,o0,V0),(Z1,o1,V1)):
                for g in(0,-2.):
                    P=np.stack([X,globo(X,Z,o+g),Z],-1).reshape(-1,3); P=calza('ojos',P); P[:,0]*=s; W.append(P)
            n=nx*ny; q=lambda i,j,c:b+c*n+i*ny+j; f=[]
            for i in range(nx-1):
                for j in range(ny-1): f+=[(q(i,j,0),q(i+1,j,0),q(i+1,j+1,0),q(i,j+1,0)),(q(i,j,1),q(i,j+1,1),q(i+1,j+1,1),q(i+1,j,1))]
                f+=[(q(i,0,0),q(i,0,1),q(i+1,0,1),q(i+1,0,0)),(q(i,ny-1,0),q(i+1,ny-1,0),q(i+1,ny-1,1),q(i,ny-1,1))]
            for j in range(ny-1): f+=[(q(0,j,0),q(0,j+1,0),q(0,j+1,1),q(0,j,1)),(q(nx-1,j,0),q(nx-1,j,1),q(nx-1,j+1,1),q(nx-1,j+1,0))]
            F+=f; VA.append(np.full(2*n,cual=='arriba'))
    return np.concatenate(V0),np.concatenate(V1),np.concatenate(VA),F
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); O=bpy.data.objects
    # --- piel
    o=O['Cabeza']; V=co(o); S=descalza('cabeza',V); X,Dd,Z=np.abs(S[:,0]),S[:,1],S[:,2]; fr=ss(500,560,Dd)*ss(760,690,Dd); D=lados(V,{n:z*fr for n,z in ceja(X,Z).items()})
    for l,q in(('I',V[:,0]>0),('D',V[:,0]<0)):      # al parpadear la piel acompana un poco
        d=np.zeros((len(V),3)); w=ss(225,290,Z)*ss(312,300,Z)*ss(35,80,X)*ss(200,160,X)*fr; d[:,2]=np.where(q,2.5*w,0); w2=np.exp(-((Z-372)/22)**2)*np.exp(-((X-114)/52)**2)*fr; d[:,2]-=np.where(q,4*w2,0); D[f'Parpadeo.{l}']=d
    bz,a=boca(S[:,0],Dd); cor=ss(28,92,a)*ss(150,108,a)*np.exp(-((Z-bz)/34)**2)*ss(480,560,Dd)
    # direccion 'hacia arriba' resbalando sobre la piel, para que la comisura no se meta bajo el cachete
    nm=np.empty(len(V)*3); o.data.vertices.foreach_get('normal',nm); nm=nm.reshape(-1,3)*[1,-1,-1]; ed_=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',ed_); ed_=ed_.reshape(-1,2)
    for _ in range(25): t=nm.copy(); np.add.at(t,ed_[:,0],nm[ed_[:,1]]); np.add.at(t,ed_[:,1],nm[ed_[:,0]]); nm=t/np.linalg.norm(t,axis=1,keepdims=True)
    sub=np.array([0,0,-1.])-(-nm[:,2:3])*nm; sub/=np.maximum(np.linalg.norm(sub,axis=1,keepdims=True),.55)
    for l,q in(('I',S[:,0]),('D',-S[:,0])):
        k=cor*ss(-4,22,q); m=np.exp(-((a-112)/26)**2)*np.exp(-((Z-478)/30)**2)*ss(0,30,q)*ss(480,550,Dd); D[f'Sonrisa.{l}']=(24*k+5*m)[:,None]*sub+(3.5*m+1.5*k)[:,None]*nm
    cen=np.exp(-(X/42)**2)*ss(660,720,Dd)*ss(462,485,Z); D['Puchero']=np.stack([0*k,5*cen,15*cor-7*cen],1)
    bel=np.exp(-((X-70)/42)**2)*np.exp(-((Dd-705)/55)**2)*np.exp(-((Z-478)/38)**2); D['Resopla']=np.stack([np.sign(S[:,0])*24*bel,10*bel,-2*bel],1)
    llaves(o,D)
    # --- linea negra del parpado
    o=O['Cara']; V=co(o); i=np.empty(len(V),np.float32); o.data.attributes['id'].data.foreach_get('value',i); pe=np.round(i)==5; P=V[pe]; X=np.abs(P[:,0]); C=calza('ojos',np.stack([X,globo(X,np.full(len(X),291.),24),np.full(len(X),291.)],1))
    cz=np.interp(X,*(lambda b,z:(b,z))(np.linspace(46,188,25),np.array([P[np.abs(X-c)<9][:,2].mean() for c in np.linspace(46,188,25)]))); cd=np.interp(X,np.linspace(46,188,25),np.array([P[np.abs(X-c)<9][:,1].mean() for c in np.linspace(46,188,25)]))
    Xc=60+(X-46)/142*108; fin=calza('ojos',np.stack([Xc,globo(Xc,LIN(Xc),3.5),LIN(Xc)],1)); D={}; G=lados(V,{n:np.where(pe,z,0) for n,z in zip(('Abre','Enojo','Pena'),[np.zeros(len(V))]*3)})
    cj=ceja(X,np.full(len(X),296.))
    for n in cj:
        for l,q in(('I',1),('D',-1)): d=np.zeros((len(V),3)); d[pe,2]=cj[n]*(np.sign(P[:,0])==q); D[f'{n}.{l}']=d
    for l,q in(('I',1),('D',-1)):
        d=np.zeros((len(V),3)); m=np.sign(P[:,0])==q; e=np.zeros((len(P),3)); e[:,0]=np.sign(P[:,0])*(Xc-X); e[:,1]=fin[:,1]-cd; e[:,2]=fin[:,2]-cz+(P[:,2]-cz)*-.35; d[pe]=e*m[:,None]; D[f'Parpadeo.{l}']=d
    llaves(o,D)
    # --- parpados
    A0,A1,ar,F=parpados(); me=bpy.data.meshes.new('Parpados'); me.from_pydata(U(A0).tolist(),[],F); p=O.new('Parpados',me); O['Cabeza'].users_collection[0].objects.link(p)
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); print('parpados abiertas',sum(e.is_boundary for e in b.edges),len(b.faces)); b.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    X=np.abs(A0[:,0]); cj=ceja(X,np.full(len(X),296.)); D=lados(A0,{n:np.where(ar,z,0) for n,z in cj.items()})
    for l,q in(('I',A0[:,0]>0),('D',A0[:,0]<0)): D[f'Parpadeo.{l}']=(A1-A0)*q[:,None]
    llaves(p,D)
    # color: el de la piel junto al ojo
    cz_=O['Cabeza']; img=next(n.image for n in cz_.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and 'color' in n.image.name); w,h=img.size; px=np.empty(w*h*4,np.float32); img.pixels.foreach_get(px); px=px.reshape(h,w,4)
    cerca=(np.abs(np.abs(S[:,0])-114)<45)&(np.abs(Z-262)<18)&(Dd>560); uv=cz_.data.uv_layers.active.data; c=[]
    for l in cz_.data.loops:
        if cerca[l.vertex_index]: u=uv[l.index].uv; c.append(px[min(int(u.y*h),h-1),min(int(u.x*w),w-1),:3])
    c=np.median(np.array(c),0); c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); m=bpy.data.materials.new('Weima Parpado'); m.use_nodes=True; n=m.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value=(*c,1); n.inputs['Roughness'].default_value=.55; n.inputs['Specular IOR Level'].default_value=.4; me.materials.append(m); q_=p.modifiers.new('Suave','SUBSURF'); q_.levels=0; q_.render_levels=1; print('color',c.round(3))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]))
