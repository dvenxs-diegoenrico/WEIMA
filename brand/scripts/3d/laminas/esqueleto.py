"""esqueleto.py entrada.blend salida.blend : huesos, pesos y tres animaciones (anima.py) para la version de brazos abiertos"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Quaternion,Euler
sys.path.insert(0,'.'); from forma import COLA
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); sc=bpy.context.scene; O=bpy.data.objects
u=lambda p:Vector((p[0]/1302,(450-p[1])/1302,1-(p[2]-40)/1302))
H=[('raiz',(0,390,1342),(0,470,1342),None),('patineta',(0,400,1342),(0,480,1342),'raiz'),('cadera',(0,392,1010),(0,394,930),'raiz'),('columna',(0,394,930),(0,392,810),'cadera'),('pecho',(0,392,810),(0,395,655),'columna'),('cuello',(0,395,655),(0,400,585),'pecho'),('cabeza',(0,400,585),(0,440,75),'cuello')]
for i in range(4): a,b=[(0,318,1018),(12,270,1028),(34,221,1014),(56,185,968),(70,172,893)][i:i+2]; H.append((f'cola{i+1}',a,b,'cadera' if i==0 else f'cola{i}'))
for l,s in(('I',1),('D',-1)):
    m=lambda p:(p[0]*s,p[1],p[2]); L=[('hombro',(38,385,690),(134,372,690),'pecho'),('brazo',(134,372,690),(240,380,784),'hombro'),('antebrazo',(240,380,784),(346,396,898),'brazo'),('mano',(346,396,898),(384,405,944),'antebrazo')]
    for n,p in(('dedo_a',((380,437,958),(394,450,982),(406,458,1018))),('dedo_b',((399,407,968),(418,408,994),(434,409,1034))),('dedo_c',((408,376,956),(430,366,976),(450,360,1010))),('pulgar',((354,436,918),(348,462,940),(349,478,974)))): L+=[(n+'1',p[0],p[1],'mano'),(n+'2',p[1],p[2],n+'1')]
    L+=[('muslo',(112,390,1010),(112,396,1140),'cadera'),('espinilla',(112,396,1140),(112,385,1262),'muslo'),('pie',(112,385,1262),(136,475,1312),'espinilla'),('punta',(136,475,1312),(150,540,1318),'pie')]
    q=[(150,330,180),(215,330,280),(262,335,400),(300,335,520),(312,338,606)]; L+=[(f'oreja{i+1}',q[i],q[i+1],'cabeza' if i==0 else f'oreja{i}') for i in range(4)]
    zu={n for n,*_ in L}; H+=[(n+'.'+l,m(a),m(b),p+'.'+l if p in zu else p) for n,a,b,p in L]
OJ_={}      # centro de cada ojo, medido en la malla
_o=O['Cara']; _i=np.empty(len(_o.data.vertices),np.float32); _o.data.attributes['id'].data.foreach_get('value',_i); _c=np.empty(len(_i)*3); _o.data.vertices.foreach_get('co',_c); _c=_c.reshape(-1,3); OJOS=np.round(_i)==_i.round().min()
for l,s in(('I',1),('D',-1)): q=_c[OJOS&(_c[:,0]*s>0)]; q=(q.min(0)+q.max(0))/2; c_=(q[0]*1302,450-q[1]*1302,40+(1-q[2])*1302); H.append(('ojo.'+l,c_,(c_[0],c_[1]+70,c_[2]),'cabeza'))
ar=bpy.data.armatures.new('Esqueleto'); A=O.new('Esqueleto',ar); O['Cabeza'].users_collection[0].objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT'); E=ar.edit_bones
for n,a,b,p in H:
    e=E.new(n); e.head=u(a); e.tail=u(b)
    if p: e.parent=E[p]; e.use_connect=(E[p].tail-e.head).length<1e-5
    ej=Vector((0,-1,0)); e.align_roll(ej if abs(e.vector.normalized().dot(ej))<.9 else Vector((0,0,1)))
E['raiz'].use_deform=False; E['patineta'].use_deform=False; bpy.ops.object.mode_set(mode='OBJECT'); ar.display_type='OCTAHEDRAL'; A.show_in_front=True
N=[n for n,*_ in H if n not in('raiz','patineta')]; IX={n:i for i,n in enumerate(N)}; g=lambda *q:[IX[n] for n in N if n.split('.')[0] in q]
def co(o): c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); return np.stack([c[:,0]*1302,450-c[:,1]*1302,40+(1-c[:,2])*1302],1)
def ids(o): i=np.empty(len(o.data.vertices),np.float32); o.data.attributes['id'].data.foreach_get('value',i); return np.round(i).astype(int)
from scipy.sparse import coo_matrix; from scipy.spatial import cKDTree; from scipy.sparse.linalg import splu
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def vec(o):
    e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); n=len(o.data.vertices); M=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); return M
def suave(W,M,k):
    d=np.maximum(np.asarray(M.sum(1)).ravel(),1)[:,None]
    for _ in range(k): W=.5*W+.5*(M@W)/d
    return W
def pon(o,W):
    W=np.where(W<.01,0,W); o4=np.sort(W,1)[:,-4][:,None]; W=np.where(W<o4,0,W); W/=W.sum(1,keepdims=True); o.vertex_groups.clear()
    for j in np.nonzero(W.max(0)>0)[0]:
        v=o.vertex_groups.new(name=N[j])
        q=np.round(W[:,j],3)
        for w in np.unique(q[q>0]): v.add(np.nonzero(q==w)[0].tolist(),float(w),'REPLACE')
    [o.modifiers.remove(x) for x in list(o.modifiers) if x.type=='ARMATURE']; x=o.modifiers.new('Esqueleto','ARMATURE'); x.object=A; o.modifiers.move(len(o.modifiers)-1,0); o.parent=A; return W
# --- cuerpo: calor sobre la superficie, el hueso mas cercano (relativo a su grosor) como fuente
c=O['Cuerpo']; V=co(c); M=vec(c); seg={n:(np.array(a,float),np.array(b,float)) for n,a,b,_ in H}
R=dict(cadera=170,columna=165,pecho=130,cuello=66,cabeza=60,hombro=50,brazo=44,antebrazo=38,mano=40,muslo=57,espinilla=57,pie=46,punta=42,cola1=29,cola2=27,cola3=23,cola4=17)
D=np.full((len(V),len(N)),1e9)
for n in N:
    b=n.split('.')[0]
    if b.startswith('oreja') or b in('cabeza','ojo'): continue
    a,z=seg[n]; t=np.clip(((V-a)@(z-a))/((z-a)@(z-a)),0,1); D[:,IX[n]]=np.linalg.norm(V-a-t[:,None]*(z-a),axis=1)/R.get(b,18)
lado=np.where(V[:,0]>=0,1,-1)
for n in N:
    if n.endswith('.I'): D[lado<0,IX[n]]=1e9
    if n.endswith('.D'): D[lado>0,IX[n]]=1e9
X=np.abs(V[:,0]); Z=V[:,2]; br=((X-134)*.75+(Z-690)*.66>18)&(X>118+np.clip((Z-690)*.4,0,40))&((Z<1010)|(X>300))&(X>150)&(D[:,[i for i in range(len(N)) if N[i].split('.')[0] in('brazo','antebrazo','mano') or N[i][:4] in('dedo','pulg')]].min(1)<1.45)
tor=g('cadera','columna','pecho','cuello','hombro'); bra=[i for i in range(len(N)) if N[i].split('.')[0] in('brazo','antebrazo','mano') or N[i][:4] in('dedo','pulg')]; pie_=g('muslo','espinilla','pie','punta'); col=[i for i in range(len(N)) if N[i].startswith('cola')]
ct=np.array(COLA,float); fi=np.concatenate([a+(z-a)*np.linspace(0,1,20)[:,None] for a,z in zip(ct[1:-1],ct[2:])]); colm=(cKDTree(fi).query(V)[0]<44)&(V[:,1]<314)
def solo(m,q): D[np.ix_(m,[i for i in range(len(N)) if i not in q])]=1e9
solo(br,bra); solo(colm,col); solo(~br&~colm&(Z>1035),pie_); solo(~br&~colm&(Z<=1035),tor)
# torso por altura: columna limpia
t=~br&~colm&(Z<=1035); D[t]=1e9; Zt=Z[t]; q=np.select([Zt<632,Zt<735,Zt<880],[IX['cuello'],IX['pecho'],IX['columna']],IX['cadera']); q=np.where((Zt<735)&(Zt>=632),IX['pecho'],q); D[np.nonzero(t)[0],q]=0
J=D.argmin(1); W=np.eye(len(N))[J]; dedo=np.array([N[j][:4] in('dedo','pulg','mano') for j in J])
Wb=suave(W,M,70); W=np.where((dedo|colm)[:,None],suave(W,M,8),Wb); W=suave(W,M,4); W/=W.sum(1,keepdims=True); WC=pon(c,W); T=cKDTree(V)
# --- cabeza, cara, orejas
for n in('Cabeza','Cara','Parpados'):
    o=O[n]; q=np.zeros((len(o.data.vertices),len(N))); q[:,IX['cabeza']]=1
    if n=='Cara':
        for l,s in(('I',1),('D',-1)): m=OJOS&(_c[:,0]*s>0); q[m]=0; q[m,IX['ojo.'+l]]=1
    pon(o,q)
def oreja(P,l):
    Q=np.zeros((len(P),len(N))); z=P[:,2]; k=[185,285,400,510]; f=[ss(185,250,z),ss(255,330,z),ss(365,440,z),ss(480,550,z)]; Q[:,IX['cabeza']]=1-f[0]
    for i in range(4): Q[:,IX[f'oreja{i+1}.{l}']]=f[i]*(1-(f[i+1] if i<3 else 0))
    return Q
for n in('OrejaD','OrejaI'): P=co(O[n]); pon(O[n],oreja(P,'I' if P[:,0].mean()>0 else 'D'))
# --- gorro: sigue la cabeza y se ancla al pecho en la base
o=O['Capucha']; P=co(o); i=ids(o); ca=i==i.min(); Q=np.zeros((len(P),len(N))); w=np.where(ca,ss(618,520,P[:,2]),0); Q[:,IX['cabeza']]=w; Q[:,IX['pecho']]=1-w; pon(o,suave(Q,vec(o),6))
# --- ropa: hereda del cuerpo de abajo
def hereda(o,cambia,k):
    P=co(o); d,j=T.query(P,k=6); w=1/np.maximum(d,1)**2; Q=(WC[j]*w[...,None]).sum(1)/w.sum(1)[:,None]
    for a,b in cambia:
        for x in range(len(N)):
            if N[x].split('.')[0].startswith(a): y=b+('.'+N[x].split('.')[1] if b in('antebrazo','muslo') else ''); Q[:,IX[y]]+=Q[:,x]; Q[:,x]=0
    return P,suave(Q,vec(o),k)
o=O['Sudadera']; P,Q=hereda(o,[('muslo','cadera'),('cola','cadera'),('mano','antebrazo'),('dedo','antebrazo'),('pulgar','antebrazo')],12); i=ids(o); base=np.bincount(i).argmax(); r=i!=base; Q[r]=0; Q[r,IX['pecho']]=1; pon(o,Q)
P,Q=hereda(O['Short'],[('cola','cadera'),('espinilla','muslo')],60); _s=float(__import__('os').environ.get('SHORT','.4')); Q*=1-_s; Q[:,IX['cadera']]+=_s; pon(O['Short'],Q)      # tela suelta: el paso se reparte y no hace pico
for n in('TenisD','TenisI'):
    P=co(O[n]); l='I' if P[:,0].mean()>0 else 'D'; a,z=(np.array(x,float)[:2] for x in seg['punta.'+l]); e=(z-a)/np.linalg.norm(z-a); w=ss(-22,30,(P[:,:2]-a)@e); Q=np.zeros((len(P),len(N))); Q[:,IX['punta.'+l]]=w; Q[:,IX['pie.'+l]]=1-w; pon(O[n],Q)
# --- poses
B=A.pose.bones; [setattr(b,'rotation_mode','QUATERNION') for b in B]
def gira(n,eje,gr):
    """giro alrededor de un eje del mundo (x lateral, y fondo, z vertical) respecto a la pose base"""
    b=ar.bones[n]; q=Quaternion(Vector(eje),math.radians(gr)); m=b.matrix_local.to_3x3(); B[n].rotation_quaternion=(m.inverted()@q.to_matrix()@m).to_quaternion()@B[n].rotation_quaternion
def limpia():
    for b in B: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)
# --- cara: controles en el esqueleto (Propiedades > Esqueleto); mueven a la vez piel, linea y parpados
GES=[k.name for k in O['Parpados'].data.shape_keys.key_blocks[1:]]
def controles():
    for k in GES:
        A[k]=0.; A.id_properties_ui(k).update(min=0,max=1,soft_min=0,soft_max=1)
        for n in('Cabeza','Cara','Parpados'):
            d=O[n].data.shape_keys.key_blocks[k].driver_add('value').driver; d.type='AVERAGE'; v=d.variables.new(); v.type='SINGLE_PROP'; v.targets[0].id=A; v.targets[0].data_path=f'["{k}"]'
def gesto(**d):
    for k in GES: A[k]=float(min(1,max(0,d.get(k.replace('.','_'),d.get(k.split('.')[0],0)))))
def mira(x,z):
    """x: grados a su izquierda; z: grados hacia abajo"""
    for l in 'ID': gira('ojo.'+l,(0,0,1),x); gira('ojo.'+l,(1,0,0),z)
if __name__=='__main__':
    k=O['Capucha'].data.shape_keys
    if k: k.key_blocks['Espalda'].value=0
    from anima import Ani
    import patineta; patineta.crea(A)
    controles(); an=Ani(A,gira,limpia,gesto,mira); PIES={}
    for n_,f_,t_ in(('Camina',an.camina,an.CIC),('Reposo',an.reposo,144),('Gestos',an.gestos,168),('Barbilla',an.barbilla,60),('Encoge',an.encoge,72),('Ritmo',an.ritmo,48),('Sacude',an.sacude,72),('Patina',an.patina,48)): PIES[n_]=an.graba(n_,f_,t_,GES,fisica='cola' if n_=='Patina' else True)[1]      # en la patineta la cabeza va muy girada: las orejas siguen a la cabeza, la cola si se simula
    for n_,f_ in an.poses().items(): an.graba('Pose '+n_,lambda f,f_=f_:f_(),1,GES,fisica=False)
    np.savez(os.path.abspath(sys.argv[2])+'.pies.npz',**PIES)
    sc.frame_start=0; sc.frame_end=168; sc.render.fps=24; A.animation_data.action=None; limpia(); gesto()
    sin=[o.name for o in O if o.type=='MESH' and not o.parent_bone and any(len(v.groups)==0 for v in o.data.vertices)]; print('huesos',len(H),'mallas sin peso',sin)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]))
